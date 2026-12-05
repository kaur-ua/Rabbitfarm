"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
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
from django.contrib import admin
from django.urls import path, include
from django.views.i18n import set_language
from rabbits.views import home, landing, start, about
from accounts.views import signup
from django.conf import settings
from django.conf.urls.static import static
from .views import maintenance


urlpatterns = [
    path("", start, name="start"),
    path("start/", start, name="start"),
    path("about/", about, name="about"),
    path('landing/', landing, name='landing'),
    path('home/', home, name='home'),
    path('accounts/signup/', signup, name='signup'),
    path('accounts/', include('django.contrib.auth.urls')),
    path('i18n/setlang/', set_language, name='set_language'),
    path('admin/', admin.site.urls),
    path("feedback/", include("feedback.urls")),
    path('farms/', include('farms.urls')),
    path("rabbits/", include("rabbits.urls")),
    path('events/', include('events.urls')),
    path("partners/", include("partners.urls")),
       
]
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)