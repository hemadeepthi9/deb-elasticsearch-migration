from rest_framework.views import APIView
from rest_framework import status
from backend.apps.deb_user.services.blocked_email_service import DebBlockedEmailService
from backend.helper.response import SuccessResponse, ErrorResponse
from backend.helper.custom_permission import ApiKeyPermission
class DebBlockedEmailController(APIView):
    """
    Controller to add or remove blocked emails.
    Only admin users can access.
    """
    permission_classes = (ApiKeyPermission,)

    def post(self, request,version):
        """
        Add a new blocked email
        """
        email = request.data.get("email")
        

        if not email:
            return ErrorResponse({"message": "Email is required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            blocked_email = DebBlockedEmailService.add_email(email)
            return SuccessResponse(
                {"message": f"Email {blocked_email.email} added to blocked list."},
                status=status.HTTP_201_CREATED,
            )
        except Exception as e:
            return ErrorResponse({"message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def delete(self, request,version):
        """
        Delete a blocked email
        """
        email = request.data.get("email")

        if not email:
            return ErrorResponse({"message": "Email is required"}, status=status.HTTP_400_BAD_REQUEST)

        deleted_count = DebBlockedEmailService.delete_email(email)

        if deleted_count == 0:
            return ErrorResponse({"message": "Email not found in blocked list"}, status=status.HTTP_404_NOT_FOUND)

        return SuccessResponse(
            {"message": f"Email {email} removed from blocked list."},
            status=status.HTTP_200_OK,
        )
