from django.conf import settings
from django.urls import include, path

from .urls import urlpatterns as urls

urlpatterns = []

# Institutions URLS
urlpatterns += urls


# Add Debug Toolbar URLs conditionally based on the environment variable
if settings.DEBUG:
    if settings.DEBUG_TOOLBAR:
        import debug_toolbar
        urlpatterns = [
            path('__debug__/', include(debug_toolbar.urls)),
        ] + urlpatterns
