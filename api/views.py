from django.shortcuts import render
from django.shortcuts import render
import logging
from rest_framework import generics,permissions,authentication ,status
from rest_framework.authentication import TokenAuthentication, SessionAuthentication
from .models import SalaryRates, Staff, Staffpay
from .serializers import StaffPayslipSerializer, SalaryRateSerializer, StaffSerializer
from django.contrib.auth.models import User 
#TO create single end point
from rest_framework.decorators import api_view  # new
from rest_framework.response import Response  # new
from rest_framework.reverse import reverse  # new

#for create post request
class StaffpayList(generics.ListCreateAPIView):
    queryset = Staffpay.objects.all()
    serializer_class = StaffPayslipSerializer

class Stafflist(generics.ListCreateAPIView):
    queryset = Staff.objects.all()
    serializer_class = StaffSerializer
   #This is to allow only authroized users to update data
   # authentication_classes = [authentication.BasicAuthentication, authentication.SessionAuthentication]

class SalaryRatelist(generics.ListCreateAPIView):
    queryset = SalaryRates.objects.all()
    serializer_class = SalaryRateSerializer

#for Update, delete , edit
class StaffpayDetails(generics.RetrieveUpdateDestroyAPIView):
    queryset = Staffpay.objects.all()
    serializer_class = StaffPayslipSerializer
  
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = (permissions.IsAuthenticatedOrReadOnly,)

class StaffDetails(generics.RetrieveUpdateDestroyAPIView):
    queryset = Staff.objects.all()
    serializer_class = StaffSerializer
     #This is to allow only authroized users to update data
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = (permissions.IsAuthenticatedOrReadOnly,)


class SalaryRateDetails(generics.RetrieveUpdateDestroyAPIView):
    queryset = SalaryRates.objects.all()
    serializer_class = SalaryRateSerializer
     #This is to allow only authroized users to update data
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = (permissions.IsAuthenticatedOrReadOnly,)





    


#For single access point
@api_view(["GET"])  # new
def api_root(request, format=None):
    return Response(
        {
            "Staffpaylist": reverse("Staffpay", request=request, format=format),
            "Stafflist": reverse("Staff", request=request, format=format),
            "SalaryRatelist": reverse("SalaryRate", request=request, format=format),
        }
    )
