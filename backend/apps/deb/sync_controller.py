"""
Sync API Controller

Live Sync endpoint for DEB content validation and cache/CDN invalidation.
"""

import logging

from rest_framework import status
from rest_framework.views import APIView


from backend.helper.custom_permission import ApiKeyPermission
from backend.helper.response import SuccessResponse, ErrorResponse

logger = logging.getLogger("django")


class DebLiveSyncAPI(APIView):
    """
    API to validate DEB data integrity and trigger cache/CDN sync.

    POST /api/<version>/deb/live-sync

    Requires:
        - x-api-key header
        - JWT Bearer token for a user listed in DEB_MANAGER_EMAILS

    Success: { "result": true, "data": { "message": "Sync Successful...", ... } }
    Failure: { "status": "error", "message": "Sync Failed...", "errors": [...] }
    """

    permission_classes = (ApiKeyPermission,)

    def post(self, request, version):
        from backend.apps.deb.services.sync_service import SyncService

        # TODO after Domain

        user_email = request.data.get("email", "")

        if not user_email:
            return ErrorResponse(
                "Sync Failed. Missing user email in request body.",
                status=status.HTTP_400_BAD_REQUEST,
            )

        service = SyncService()

        # 1. Pre-sync validation
        is_valid, errors = service.validate_deb_data()

        if not is_valid:
            logger.warning(
                f"[LiveSync] Validation failed by {user_email}: {errors}"
            )
            logger.warning(
                f"[LiveSync] Validation failed: {errors}"
                )
            return ErrorResponse(
                f"Sync Failed. Validation errors: {'; '.join(errors)}",
                status=status.HTTP_400_BAD_REQUEST,
            )

        # 2. Execute sync
        result = service.execute_sync(user_email=user_email)

        if result["status"] == "Success":
            return SuccessResponse(result, status=status.HTTP_200_OK)
        else:
            return ErrorResponse(
                result.get("message", "Sync Failed. Please try again."),
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
