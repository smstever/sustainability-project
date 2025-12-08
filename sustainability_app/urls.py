"""
URL configuration for sustainability_app project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include
from home.views import home, suspended, suspend_user, reinstate_user

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home, name='home'),
    path('profiles/', include('profiles.urls')),
    path('accounts/', include('django.contrib.auth.urls')),  # login/logout
    path('login/', include('login.urls')),
    path('activities/', include('activities.urls')),
    path("onboarding/", include("onboarding.urls")),
    path('suspended/', suspended, name='suspended'),
    path('admin-actions/suspend/<str:username>/', suspend_user, name='suspend_user'),
    path('admin-actions/reinstate/<str:username>/', reinstate_user, name='reinstate_user'),
    path("messages/", include("messaging.urls")),
    path("posts/", include("posts.urls")),
    path("admin_dash/", include("admin_dash.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)