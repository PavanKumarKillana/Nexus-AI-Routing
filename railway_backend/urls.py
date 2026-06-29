from django.contrib import admin
from django.urls import path
from api.views import search_routes, home_page

urlpatterns = [
    path('admin/', admin.site.urls),
    path('search/', search_routes),
    path('', home_page), # Maps the root URL to the UI!
]
