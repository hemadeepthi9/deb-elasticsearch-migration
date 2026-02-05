from rest_framework.views import APIView
from rest_framework.response import Response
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
# from backend.apps.deb_user.tasks.email_tasks import send_email_task
from backend.helper.custom_permission import ApiKeyPermission
from backend.apps.deb_user.tasks.email_thread_tasks import send_email_task



class SignupOTPRequestController(APIView):
    permission_classes = (ApiKeyPermission,)
    def post(self, request,version):
        
        email = request.data.get("email")
        full_name = request.data.get("full_name")
        organization = request.data.get("organization")
        device_type = request.data.get("device_type")
        source_url= request.data.get("source_url")
       
        try:
            validate_email(email)
            validate_name(full_name)
            validate_organization(organization)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        
        account_service = AccountService(email)
        if account_service.exists():
            return Response(
                {"error": "Account already exists"},
                status=status.HTTP_400_BAD_REQUEST
            )

        redis_service = EmailOTPRedisService(email)
        success, result = redis_service.set_otp()


        auth_service = EmailAuthService(email)

        auth_service.signup(
            full_name=full_name,
            organization=organization,
            verification_status=None,
            device_type=device_type,
            source_url=source_url
        )

       
        

        if not success:
            return Response(
                {"error": f"Please request OTP after {result} seconds"},
                status=status.HTTP_429_TOO_MANY_REQUESTS
            )
        
        email_data = prepare_otp_email(email, result)
        # send_email_task.delay(email_data)
        send_email_task(email_data)
        
        return Response(
            {"message": "OTP sent successfully for signup"},
            status=status.HTTP_200_OK
        )


class LoginOTPRequestController(APIView):
    permission_classes = (ApiKeyPermission,)

    def post(self, request,version):
        email = request.data.get("email")

        # try:
        #     validate_email(email)
        # except Exception as e:
        #     return Response(
        #         {"error": str(e)},
        #         status=status.HTTP_400_BAD_REQUEST
        #     )

        
        account_service = AccountService(email)
        if not account_service.exists():
            return Response(
                {"error": "Account does not exist"},
                status=status.HTTP_400_BAD_REQUEST
            )

        
        redis_service = EmailOTPRedisService(email)
        success, result = redis_service.set_otp()

        if not success:
            return Response(
                {"error": f"Please request OTP after {result} seconds"},
                status=status.HTTP_429_TOO_MANY_REQUESTS
            )

        email_data = prepare_otp_email(email, result)
        # send_email_task.delay(email_data)
        send_email_task(email_data)
        return Response(
            {"message": "OTP sent successfully for login"},
            status=status.HTTP_200_OK
        )



class EmailSignupController(APIView):
    
    permission_classes = (ApiKeyPermission,)
    def post(self, request,version):
        email = request.data.get("email")
        otp = request.data.get("otp")
        subscribe = request.data.get("subscribe", False)

        
        try:
            validate_email(email)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        
        otp_service = OTPService(email)
        if not otp_service.verify(otp):
            return Response(
                {"error": "Invalid or expired OTP"},
                status=status.HTTP_400_BAD_REQUEST
            )

        
        auth_service = EmailAuthService(email)
        user_email,full_name = auth_service.update_verification_status(2) 

        
        subscription_service = SubscriptionService(user_email)

        if subscribe:
         subscription_service.subscribe(full_name)
         message = "Sign Up successful and subscribed"
        else:
         message = "Sign Up successful"
        
        response = Response(
         {"message": message},
         status=status.HTTP_200_OK
         )
        
        return response



class EmailLoginController(APIView):
    permission_classes = (ApiKeyPermission,)
    def post(self, request,version):
        email = request.data.get("email")
        otp = request.data.get("otp")
        # subscribe = request.data.get("subscribe", False)
        
        
        otp_service = OTPService(email)
        if not otp_service.verify(otp):
            return Response(
                {"error": "Invalid or expired OTP"},
                status=status.HTTP_400_BAD_REQUEST
            )

        
        auth_service = EmailAuthService(email)
        access, refresh, user_organization,full_name = auth_service.login()

        is_subscribed = SubscriptionService(email).is_subscribed()
        # if subscribe:
   
        #  SubscriptionService(user_id).subscribe()
        #  message = "Login successful and subscribed"
        # else:
        #   message = "Login successful"
        
        
        response = Response(
            {
                "message": "Login successful",
                "is_subscribed": is_subscribed,
                "user_email" : email,
                 "user_full_name" : full_name,
                 "user_organization" :user_organization
            },
            status=status.HTTP_200_OK
        )
        
        response.set_cookie(
            key="access",
            value=access,
            max_age=15552000,
            httponly=True,
            secure=True,
            samesite="Lax"
        )
        response.set_cookie(
            key="refresh",
            value=refresh,
            max_age=15552000,
            httponly=True,
            secure=True,
            samesite="Lax"
        )

        return response





