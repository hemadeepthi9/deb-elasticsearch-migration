from rest_framework.views import APIView
from rest_framework import status


from backend.apps.deb_user.services.otp_redis_service import EmailOTPRedisService
from backend.apps.deb_user.services.email_auth_service import EmailAuthService
from backend.apps.deb_user.validators.email_validator import validate_email
from backend.apps.deb_user.validators.name_validator import validate_name
from backend.apps.deb_user.validators.organization_name_validator import validate_organization
from backend.apps.deb_user.services.subscription_service import SubscriptionService
from backend.apps.deb_user.services.otp_service import OTPService
from backend.apps.deb_user.services.account_service import AccountService
from backend.apps.deb_user.utils.otp_email_helper import prepare_otp_email
from backend.helper.custom_permission import ApiKeyPermission
from backend.apps.deb_user.tasks.email_thread_tasks import send_email_task
from backend.helper.response import SuccessResponse, ErrorResponse
from backend.apps.deb_user.utils.prepare_deb_subscription_email import prepare_deb_subscription_email
from backend.apps.deb_user.services.email_validate_service import EmailValidationService



class SignupOTPRequestController(APIView):
    permission_classes = (ApiKeyPermission,)
    def post(self, request, version):
        email = request.data.get("email")
        full_name = request.data.get("full_name")
        organization = request.data.get("organization")
        device_type = request.data.get("device_type")
        source_url = request.data.get("source_url")

        email = email.strip().lower()

        try:
            validate_email(email)
            validate_name(full_name)
            validate_organization(organization)
        except Exception as e:
            return ErrorResponse(str(e), status=status.HTTP_400_BAD_REQUEST)

        account_service = AccountService(email)
        signup_state = account_service.signupexists()

        
        if signup_state is not False:
            is_verified, auth_status = signup_state

            if is_verified:
                return SuccessResponse(
                    {
                        "status": "error",
                        "message": "Account already exists"
                    },
                    status=status.HTTP_200_OK
                )

            
            user_already_created = True
        else:
           
            user_already_created = False

        redis_service = EmailOTPRedisService(email)
        success, result = redis_service.set_otp()

        if not success:
            return ErrorResponse(
                f"Please request OTP after {result} seconds",
                status=status.HTTP_429_TOO_MANY_REQUESTS
            )

       
        if not user_already_created:
            auth_service = EmailAuthService(email)
            auth_service.signup(
                full_name=full_name,
                organization=organization,
                verification_status=None,
                device_type=device_type,
                source_url=source_url
            )

        email_data = prepare_otp_email(
        email=email,
        otp=result,
        template_context={
        "user_name": full_name,
        "subject": "Your Sign Up Verification Code for The Daily Education Brief"
      }
)

        send_email_task(email_data)

        return SuccessResponse(
            {
                "status": "success",
                "message": "OTP sent successfully for signup",
                "otp" : result
            },
            status=status.HTTP_200_OK
        )

        

class LoginOTPRequestController(APIView):
    permission_classes = (ApiKeyPermission,)

    def post(self, request, version):
        email = request.data.get("email")
        
        email = email.strip().lower()

        if EmailValidationService.is_blocked_email(email):
            return ErrorResponse(
                {"message": "Invalid email. Not allowed."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        account_service = AccountService(email)

        exists, full_name = account_service.exists()

        if not exists:
         return SuccessResponse(
        {
            "status": "error",
            "message": "Account does not exist"
        },
        status=status.HTTP_200_OK
    )


        redis_service = EmailOTPRedisService(email)
        success, result = redis_service.set_otp()

        if not success:
            return ErrorResponse(
                f"Please request OTP after {result} seconds",
                status=status.HTTP_429_TOO_MANY_REQUESTS
            )

        email_data = prepare_otp_email(
    email=email,
    otp=result,
    template_context={
        "user_name": full_name,
        "subject": "Your Sign In Verification Code for The Daily Education Brief"
    }
)



        send_email_task(email_data)

        return SuccessResponse(
            {
                "status": "success",
                "message": "OTP sent successfully for login",
                "otp" : result
            },
            status=status.HTTP_200_OK
        )


class EmailSignupController(APIView):
    permission_classes = (ApiKeyPermission,)

    def post(self, request, version):
        email = request.data.get("email")
        otp = request.data.get("otp")
        subscribe = request.data.get("subscribe", False)
         
        email = email.strip().lower()

        try:
            validate_email(email)
        except Exception as e:
            return ErrorResponse(str(e), status=status.HTTP_400_BAD_REQUEST)

        otp_service = OTPService(email)
        if not otp_service.verify(otp):
            return ErrorResponse(
                "Invalid or expired OTP",
                status=status.HTTP_400_BAD_REQUEST
            )

        auth_service = EmailAuthService(email)
        user_email, full_name,organization,access,access_expiry = auth_service.update_verification_status(2)

        subscription_service = SubscriptionService(user_email)

        if subscribe:
            subscription_service.subscribe(full_name)
            email_data = prepare_deb_subscription_email(
                    email=email,
                    template_context={
                        "subscriber_name": full_name,
                    }
                )
            send_email_task(email_data)
            message = "Sign Up successful and subscribed"
        else:
            message = "Sign Up successful"

        response = SuccessResponse(
            {
                "status": "success",
                "message": message,
                "email" : user_email,
                "user_full_name": full_name,
                "user_organization" : organization,
                "subscribe": bool(subscribe),
                "access_expiry":access_expiry,
                "acess_token" :access


            },
            status=status.HTTP_200_OK
        )
    
        response.set_cookie(
            key="access",
            value=access,
            max_age=15552000,
            httponly=True,
            secure=True,
            samesite="None",
        )
        return response

class EmailLoginController(APIView):
    permission_classes = (ApiKeyPermission,)

    def post(self, request, version):
        email = request.data.get("email")
        otp = request.data.get("otp")

        email = email.strip().lower()

        otp_service = OTPService(email)
        if not otp_service.verify(otp):
            return ErrorResponse(
                "Invalid or expired OTP",
                status=status.HTTP_400_BAD_REQUEST
            )

        auth_service = EmailAuthService(email)
        access, access_expiry,user_organization, full_name = auth_service.login()

        is_subscribed = SubscriptionService(email).is_subscribed()

        response = SuccessResponse(
            {
                "status": "success",
                "message": "Login successful",
                "is_subscribed": is_subscribed,
                "user_email": email,
                "user_full_name": full_name,
                "user_organization": user_organization,
                "access_expiry":access_expiry,
                "acess_token" :access
            },
            status=status.HTTP_200_OK
        )

        response.set_cookie(
     key="access",
     value=access,
     max_age=15552000,
     httponly=True,
     secure=True,
     samesite="None",
    )
        return response
