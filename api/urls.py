from django.urls import path
from rest_framework.urlpatterns import format_suffix_patterns
from api import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("Staffpay/", views.StaffpayList.as_view() ,name="Staffpay"),
    path("Staff/", views.Stafflist.as_view() ,name="Staff"),
    path("SalaryRate/", views.SalaryRatelist.as_view() ,name="SalaryRate"),
    path("Staffpay/<int:pk>/", views.StaffpayDetails.as_view()),
    path("Staff/<int:pk>/", views.StaffDetails.as_view()),
    path("SalaryRate/<int:pk>/", views.SalaryRateDetails.as_view()),
     


    #To create on single end point
    path("", views.api_root),
]
urlpatterns = format_suffix_patterns(urlpatterns)