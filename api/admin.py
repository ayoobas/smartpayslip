from django.contrib import admin
from import_export.admin import ImportExportModelAdmin

from .models import SalaryRates, Staff, Staffpay

@admin.register(Staff)
class StaffModelAdmin(ImportExportModelAdmin):
    list_display = ('id', 'fname','lname','position','email', 'address','hiredate')

@admin.register(Staffpay)
class StaffPayModelAdmin(ImportExportModelAdmin):
    list_display = ('id', 'staff','salary_rate','net_salary', 
                    'pension_amount', 'tax_amount', 'payday')


@admin.register(SalaryRates)
class SalaryRatesModelAdmin(ImportExportModelAdmin):
    list_display = ('id', 'position', 'salary', 'tax','pension')
