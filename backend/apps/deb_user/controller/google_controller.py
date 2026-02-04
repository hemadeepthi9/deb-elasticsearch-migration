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


GOOGLE_CLIENT_ID = settings.GOOGLE_CLIENT_ID

class GoogleSignupController(APIView):
    permission_classes = (ApiKeyPermission,)
    def post(self, request,version):
        token = request.data.get("token")
        subscribe = request.data.get("subscribe", False)
        organization = request.data.get("organization")

        

        if not token:
            return Response({"error": "Google token required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            idinfo = id_token.verify_oauth2_token(token, requests.Request(), GOOGLE_CLIENT_ID)
            if not idinfo.get("email_verified"):
                return Response({"error": "Email not verified by Google"}, status=status.HTTP_400_BAD_REQUEST)

            email = idinfo["email"]
            full_name = idinfo.get("name")
            
        except Exception as e:
            return Response({"error": f"Invalid Google token: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

        
        account_service = AccountService(email)
        if account_service.exists():
            return Response(
                {"error": "Account already exists"},
                status=status.HTTP_400_BAD_REQUEST
            )

        
        service = GoogleAuthService(email, organization)
        try:
            access, refresh = service.signup(full_name=full_name)
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


        subscription_service = SubscriptionService(email)

        if subscribe:
         subscription_service.subscribe(full_name)
         message = "Sign Up successful and subscribed"
        else:
         message = "Sign Up successful"
        
        response = Response(
         {"message": message},
         status=status.HTTP_200_OK
         )
        response.set_cookie("access", access, max_age=15552000, httponly=True, secure=True, samesite="Lax")
        response.set_cookie("refresh", refresh, max_age=15552000, httponly=True, secure=True, samesite="Lax")
        return response



class GoogleLoginController(APIView):
    permission_classes = (ApiKeyPermission,)
    def post(self, request,version):
        token = request.data.get("token")
        # subscribe = request.data.get("subscribe", False)

        if not token:
            return Response({"error": "Google token required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            idinfo = id_token.verify_oauth2_token(token, requests.Request(), GOOGLE_CLIENT_ID)
            if not idinfo.get("email_verified"):
                return Response({"error": "Email not verified by Google"}, status=status.HTTP_400_BAD_REQUEST)

            email = idinfo["email"]

        except Exception as e:
            return Response({"error": f"Invalid Google token: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

        
        account_service = AccountService(email)
        if not account_service.exists():
            return Response(
                {"error": "Account does not exist"},
                status=status.HTTP_400_BAD_REQUEST
            )

        
        service = GoogleAuthService(email)
        try:
            access, refresh ,user_organization ,user_name= service.login()
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        
 
        is_subscribed = SubscriptionService(email).is_subscribed()
        
        # if subscribe:
   
        #  SubscriptionService(user_id).subscribe()
        #  message = "Login successful and subscribed"
        # else:
        #   message = "Login successful"
        
        
        # response = Response(
        #  {"message": message},
        #  status=status.HTTP_200_OK
        #  )
        response = Response(
            {
                "message": "Login successful",
                "is_subscribed": is_subscribed,
                "user_email" : email,
                "user_name" : user_name,
                "user_organization" : user_organization
            },
            status=status.HTTP_200_OK
        )
        response.set_cookie("access", access, max_age=15552000, httponly=True, secure=True, samesite="Lax")
        response.set_cookie("refresh", refresh, max_age=15552000, httponly=True, secure=True, samesite="Lax")
        return response
