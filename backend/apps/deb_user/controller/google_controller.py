from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from google.oauth2 import id_token
from google.auth.transport import requests
from django.conf import settings
from backend.apps.deb_user.services.google_auth_service import GoogleAuthService
from backend.apps.deb_user.services.subscription_service import SubscriptionService
from backend.apps.deb_user.services.account_service import AccountService
from backend.helper.custom_permission import ApiKeyPermission
from backend.apps.deb_user.validators.email_validator import validate_email
from backend.apps.deb_user.validators.name_validator import validate_name
from backend.apps.deb_user.validators.organization_name_validator import validate_organization

GOOGLE_CLIENT_ID = settings.GOOGLE_CLIENT_ID

class Google_Signup_login_Controller(APIView):
    permission_classes = (ApiKeyPermission,)
    def post(self, request,version):
        token = request.data.get("token")
        subscribe = request.data.get("subscribe", False)
        organization = request.data.get("organization")
        full_name = request.data.get("full_name")
        device_type = request.data.get("device_type")
        source_url= request.data.get("source_url")
       

        if not token:
         return Response({"error": "Google token required"}, status=status.HTTP_400_BAD_REQUEST)
        if not organization:
         return Response({"error": "Organization required"}, status=status.HTTP_400_BAD_REQUEST)
        if not full_name:
         return Response({"error": "User full name required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            
            validate_name(full_name)
            validate_organization(organization)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


        try:
            idinfo = id_token.verify_oauth2_token(token, requests.Request(), GOOGLE_CLIENT_ID,clock_skew_in_seconds=10,)
            if not idinfo.get("email_verified"):
                return Response({"error": "Email not verified by Google"}, status=status.HTTP_400_BAD_REQUEST)

            email = idinfo["email"]
            
            
        except Exception as e:
            return Response({"error": f"Invalid Google token: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

        
        # account_service = AccountService(email)
        # if account_service.exists():
        #     return Response(
        #         {"error": "Account already exists"},
        #         status=status.HTTP_400_BAD_REQUEST
        #     )

        
        service = GoogleAuthService(email, organization)
        try:
            access, refresh = service.signup(full_name=full_name,device_type=device_type, source_url=source_url)
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


        subscription_service = SubscriptionService(email)
         
        
        if subscribe:
         subscription_service.subscribe(full_name)
         message = "Sign Up successful and subscribed"
         subscribe= True
        else:
         message = "Sign Up successful"
        
        response = Response(
         {"message": message,
          "email": email,
          "user_full_name": full_name,
          "organization":organization,
          "Suscribe": subscribe
          },
         status=status.HTTP_200_OK
         )
        response.set_cookie("access", access, max_age=15552000, httponly=True, secure=True, samesite="Lax")
        response.set_cookie("refresh", refresh, max_age=15552000, httponly=True, secure=True, samesite="Lax")
        return response



class GoogleLoginController(APIView):
    permission_classes = (ApiKeyPermission,)

    def post(self, request, version):
        token = request.data.get("token")
        
        
        if not token:
            
            return Response(
                {"error": "Google token required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        
        try:
            
            idinfo = id_token.verify_oauth2_token(
            token,
            requests.Request(),
            GOOGLE_CLIENT_ID,
            clock_skew_in_seconds=10,  
            )

            
            if not idinfo.get("email_verified"):
                return Response(
                    {"error": "Email not verified by Google"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            email = idinfo.get("email")
            
        except Exception:
            return Response(
                {"error": "Invalid Google token"},
                status=status.HTTP_400_BAD_REQUEST
            )

        
        account_service = AccountService(email)

        if not account_service.exists():
            
            return Response(
                {
                    "new_user": True,
                    "message": "Account does not exist. Please provide organization and complete signup.",
                    "user_email": email,
                    
                },
                status=status.HTTP_200_OK
            )

        
        service = GoogleAuthService(email)

        try:
            access, refresh, user_organization, full_name = service.login()
        except ValueError as e:
            return Response(
                {"error": str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )

        is_subscribed = SubscriptionService(email).is_subscribed()

        response = Response(
            {
                "new_user": False,
                "message": "Login successful",
                "is_subscribed": is_subscribed,
                "user_email": email,
                "user_full_name": full_name,
                "user_organization": user_organization,
            },
            status=status.HTTP_200_OK
        )

        response.set_cookie(
            "access",
            access,
            max_age=15552000,
            httponly=True,
            secure=True,
            samesite="Lax"
        )
        response.set_cookie(
            "refresh",
            refresh,
            max_age=15552000,
            httponly=True,
            secure=True,
            samesite="Lax"
        )

        return response
