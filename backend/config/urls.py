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

from rainfall.views import (
    home_page,
    rainfall_page,
    gpm_page,
    prediction_page,
    flood_page,
    alerts_page,
    about_page,
)

urlpatterns = [

    path('admin/', admin.site.urls),

    # Home
    path('', home_page, name='home'),

    # Separate Pages
    path('rainfall/', rainfall_page, name='rainfall'),
    path('gpm/', gpm_page, name='gpm'),
    path('prediction/', prediction_page, name='prediction'),
    path('flood/', flood_page, name='flood'),
    path('alerts/', alerts_page, name='alerts'),
    path('about/', about_page, name='about'),

    # APIs
    path('api/accounts/', include('accounts.urls')),
    path('api/rainfall/', include('rainfall.urls')),
    path('api/flood/', include('flood.urls')),
    path('api/alerts/', include('alerts.urls')),

]

