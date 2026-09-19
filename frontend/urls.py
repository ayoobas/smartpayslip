from django.urls import path
from .import views
 
urlpatterns = [
     path("", views.home, name = "home"),
    path("staff/", views.stafflist, name = 'stafflist'),
     path("staff/<int:pk>/", views.editstaff, name = 'editstaff'),
    path("staff/deletestaff/<int:pk>/", views.deletestaff, name='deletestaff'),
     
    path("addstaff/", views.addstaff, name = 'addstaff'),
     path("payroll/", views.generatepayroll, name = "payroll"),
     path("viewstaffpay/", views.viewstaffpay, name = "viewstaffpay"),
       path('payadvice/<int:pk>/', views.payslip, name = "payadvice"),
       path("addsalaryrate/", views.addsalaryrate, name = 'addsalaryrate'),
        path("salaryrate/", views.salaryrate, name = 'salaryrate'),

 ]


