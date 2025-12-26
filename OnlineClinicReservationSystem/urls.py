from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),

    # App routes
    path('', include('appointments.urls')),

    # Add Django auth routes: /accounts/login/, /accounts/logout/, etc.
    # path('accounts/', include('django.contrib.auth.urls')),

    # If you have custom account app, keep it:
    path('account/', include('account.urls')),  # only if this exists
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)