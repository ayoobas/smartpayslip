from django.shortcuts import render, redirect,get_object_or_404

import requests
from django.urls import path
from django.contrib import messages
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from .forms import StaffForm
from api.models import Staff, Staffpay, SalaryRates
from num2words import num2words  # Import the converter tool


def home(request):
    return render(request, "index.html")

def payslip(request, pk):
    pay = get_object_or_404(Staffpay, id=pk)
    staffinfo = pay.staff 

    # 1. Convert the net_salary decimal/float into standard English words
    # Example: 3690.00 -> "three thousand, six hundred and ninety"
    salary_in_words = num2words(pay.net_salary, lang='en')
    
    # 2. Format the text nicely (Capitalize first letters and append Currency suffix)
    # Result: "Three Thousand, Six Hundred and Ninety Dollars Only"
    formatted_words = f"{salary_in_words.title()} Pounds"

    context = {
        'staffinfo': staffinfo,
        'pay': pay,
        'salary_in_words': formatted_words  # <--- Pass this string to your HTML
    }

    return render(request, "payslip.html", context)


# Staff list
def stafflist(request):
    url = 'http://127.0.0.1:8000/Staff/' 
    
    try:
        response = requests.get(url)
        print('response', response)
        staff_list = response.json() # This is your full list from the API
    except requests.exceptions.RequestException:
        staff_list = []

    # --- Pagination Logic ---
    # Show 4 books per page
    paginator = Paginator(staff_list, 4) 
    
    # Get the page number from the URL (e.g., ?page=2)
    page_number = request.GET.get('page')
    
    try:
        page_obj = paginator.get_page(page_number)
    except PageNotAnInteger:
        # If page is not an integer, deliver first page.
        page_obj = paginator.page(1)
    except EmptyPage:
        # If page is out of range, deliver last page of results.
        page_obj = paginator.page(paginator.num_pages)

    return render(request, 'staff.html', {'page_obj': page_obj})

# get staffpay
#The api version
# def viewstaffpay(request):
#     url = 'http://127.0.0.1:8000/Staffpay/' 
    
#     try:
#         response = requests.get(url)
#         # Ensure we got a successful status code before parsing JSON
#         if response.status_code == 200:
#             staffpay_list = response.json()
#         else:
#             staffpay_list = []
#     except requests.exceptions.RequestException:
#         staffpay_list = []

#     # Show 4 payroll records per page
#     paginator = Paginator(staffpay_list, 4) 
    
#     # Get page number from request (defaults to page 1)
#     page_number = request.GET.get('page', 1)
    
#     # get_page safely handles non-integers and out-of-range numbers automatically!
#     page_obj = paginator.get_page(page_number)
#     return render(request, 'staffpay.html', {'page_obj': page_obj})

#viewstaffpay

def viewstaffpay(request):
   
    staffpay = Staffpay.objects.all().order_by('payday', 'staff__fname')
    
  

    # Show 4 payroll records per page
    paginator = Paginator(staffpay, 4) 
    
    # Get page number from request (defaults to page 1)
    page_number = request.GET.get('page', 1)
    
    # get_page safely handles non-integers and out-of-range numbers automatically!
    page_obj = paginator.get_page(page_number)
    return render(request, 'staffpay.html', {'page_obj': page_obj})

# addnew staff

def addstaff(request):
    if request.method == 'POST':
        # 1. Initialize the form first so it can be used for validation
        form = StaffForm(request.POST, request.FILES)
        
        if form.is_valid():
            url = 'http://127.0.0.1:8000/Staff/' 
            
            # 2. Extract clean data from the form
            payload = {
                "fname": form.cleaned_data.get("fname"),
                "lname": form.cleaned_data.get("lname"),
                "email": form.cleaned_data.get("email"),
                "position": form.cleaned_data.get("position"),
                "address": form.cleaned_data.get("address"),
                "hiredate": str(form.cleaned_data.get("hiredate")),
            }
            
            print('Payload', payload)
            # 3. Handle the image file correctly using the files parameter
            files = {}
            if 'staff_picture' in request.FILES:
                files = {'staff_picture': request.FILES['staff_picture']}
            
            # 4. Correctly set up the Token Authorization Header
            headers = {
                'Authorization': 'Token 2a6eede85d54e7bb0705cf62d79d8be2f9217454'
            }
            
            try:
                # Send text data, binary files, and auth headers all together
                response = requests.post(url, data=payload, files=files, headers=headers)
                
                # Check if the API successfully created the staff record (201 Created)
                if response.status_code == 201:
                    messages.success(request, "Staff added successfully!")
                    return redirect('stafflist')
                else:
                    print('message', '{response.text}')
                    messages.error(request, f"Failed to add staff: {response.text}")
            
            except requests.exceptions.ConnectionError:
                messages.error(request, "Could not connect to the API server.")
    else:
        form = StaffForm()

    return render(request, 'addstaff.html', {'form': form})


# To generate bulk payroll

def generatepayroll(request):
    if request.method == 'POST':
        selected_payday = request.POST.get('payday')
        
        if not selected_payday:
            messages.error(request, "Please select a valid payment execution date.")
            return redirect('payroll-dashboard') # Change to your actual namespace layout route
            
        # 1. Fetch all staff members
        all_staff = Staff.objects.all()
        
        if not all_staff.exists():
            messages.warning(request, "No registered staff records found to calculate.")
            return redirect('payroll-dashboard')

        payroll_records_to_create = []
        skipped_count = 0

        # 2. Iterate through every staff member and build the model state
        for member in all_staff:
            try:
                matching_rate_profile = SalaryRates.objects.get(position=member.position)
                ('print matching_rate_profile', matching_rate_profile)
            except SalaryRates.DoesNotExist:
                continue

            
            # Create an unsaved instance of Staffpay
            new_pay_record = Staffpay(
                staff=member,
                salary_rate=matching_rate_profile,
                payday=selected_payday
            )
            
            # 3. Manually trigger the deduction math logic written in your save() method
            salary = new_pay_record.salary_rate.salary
            tax_pct = new_pay_record.salary_rate.tax
            pension_pct = new_pay_record.salary_rate.pension

            new_pay_record.tax_amount = (tax_pct / 100) * salary
            new_pay_record.pension_amount = (pension_pct / 100) * salary
            new_pay_record.net_salary = (salary - new_pay_record.tax_amount - new_pay_record.pension_amount)

            # Append to our batch compilation list
            payroll_records_to_create.append(new_pay_record)

        # 4. Perform a high-speed database Bulk Create execution operation
        if payroll_records_to_create:
            Staffpay.objects.bulk_create(payroll_records_to_create)
            
            success_msg = f"Successfully generated payslips for {len(payroll_records_to_create)} staff members."
            if skipped_count > 0:
                success_msg += f" (Skipped {skipped_count} members missing an assigned Salary Rate Tier)."
                
            messages.success(request, success_msg)
        else:
            messages.error(request, "No payroll stubs were generated. Verify staff members have rate tiers assigned.")

        return redirect('viewstaffpay') # Redirect back to your main list routing template

    return render(request, 'generate_payroll.html', locals())
