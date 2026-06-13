from django.urls import path
from .import views
 
urlpatterns = [
     path("", views.home, name = "home"),
    path("staff/", views.stafflist, name = 'stafflist'),
    path("addstaff/", views.addstaff, name = 'addstaff'),
 ]
