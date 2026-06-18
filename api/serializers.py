from rest_framework import serializers
from .models import SalaryRates, Staff, Staffpay

class StaffPayslipSerializer(serializers.ModelSerializer):
    payday = serializers.DateField(format="%d %B %Y")
    class Meta:
        model = Staffpay
        fields = ['id', 'staff','salary_rate','net_salary', 
                    'pension_amount', 'tax_amount', 'payday']
        
class SalaryRateSerializer(serializers.ModelSerializer):
    class Meta:
        model = SalaryRates
        fields = ['id', 'position', 'salary', 'tax','pension']
        
class StaffSerializer(serializers.ModelSerializer):
    hiredate = serializers.DateField(format="%d %B %Y")
    class Meta:
        model = Staff
        fields = ['id', 'fname','lname','email','position', 'staff_picture', 'address','hiredate']
