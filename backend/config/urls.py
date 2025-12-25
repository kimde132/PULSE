"""
URL configuration for config project.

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

from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    # New modules structure
    path('api/assets/', include('modules.assets.http.urls')),  # assets (stocks)
    path('api/holdings/', include('modules.holdings.http.urls')),  # holdings (portfolio)
    path('api/media/', include('modules.media.http.urls')),  # media (news + youtube)
    path('api/sentiment/', include('modules.sentiment.http.urls')),  # sentiment (market temperature)
    path('api/report/', include('modules.interventions.http.urls')),  # interventions (report)
    # Authentication (dj_rest_auth)
    path('api/accounts/', include('dj_rest_auth.urls')),
    path('api/accounts/signup/', include('dj_rest_auth.registration.urls')),
    # Legacy portfolio endpoint removed: api.portfolio.urls not found
    # Use /api/report/ instead (modules.interventions.http.urls)
]
