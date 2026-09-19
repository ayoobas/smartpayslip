from django.shortcuts import render, redirect,get_object_or_404

import requests
from django.urls import path
from django.contrib import messages
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from .forms import StaffForm,SalaryrateForm
from api.models import Staff, Staffpay, SalaryRates
from num2words import num2words  # Import the converter tool
from io import BytesIO
from django.template.loader import get_template
from xhtml2pdf import pisa
from django.core.mail import EmailMessage
from django.conf import settings
from datetime import datetime
from django.views.decorators.http import require_POST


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
        print('response', response.content)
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

def salaryrate(request):
    url = 'http://127.0.0.1:8000/SalaryRate/' 
    
    try:
        response = requests.get(url)
        print('response', response.content)
        salaryrate_list = response.json() # This is your full list from the API
    except requests.exceptions.RequestException:
        salaryrate_list = []

    # --- Pagination Logic ---
    # Show 4 books per page
    paginator = Paginator(salaryrate_list, 4) 
    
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

    return render(request, 'salaryrate.html', {'page_obj': page_obj})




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
            position_id = form.cleaned_data.get("position").id if form.cleaned_data.get("position") else None
            # 2. Extract clean data from the form
            payload = {
                "fname": form.cleaned_data.get("fname"),
                "lname": form.cleaned_data.get("lname"),
                "email": form.cleaned_data.get("email"),
                "position": position_id,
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
                'Authorization': 'Token 06ed2f2288215fbb535b00f2b5745d4ef487db6f'
            }
            
            try:
                # Send text data, binary files, and auth headers all together
                response = requests.post(url, data=payload, files=files, headers=headers)
                
                # Check if the API successfully created the staff record (201 Created)
                if response.status_code == 201:
                    messages.success(request, "Staff added successfully!")
                    return redirect('stafflist')
                else:
                   
                   
                    messages.error(request, f"Failed to add staff: {response.text}")
            
            except requests.exceptions.ConnectionError:
                messages.error(request, "Could not connect to the API server.")
    else:
        form = StaffForm()

    return render(request, 'addstaff.html', {'form': form})

def editstaff(request, pk):
    url = f'http://127.0.0.1:8000/Staff/{pk}/'
    print("pk", pk)
    headers = {
        'Authorization': 'Token 06ed2f2288215fbb535b00f2b5745d4ef487db6f'
    }

    if request.method == 'POST':
        # 1. Initialize the form with submitted data
        form = StaffForm(request.POST, request.FILES)
        
        # 2. CRITICAL: Strip the unique validator from the email field.
        # This tells the form: "Don't check the local database for duplicates."
        form.fields['email'].validators = []
        
    
        # 2. THE FIX: Kill the model-level database unique checks completely
        form.validate_unique = lambda: None

        if form.is_valid():
            position_obj = form.cleaned_data.get("position")
    # Safely extract the ID integer from the object, or default to the raw value
            position_id = position_obj.id if hasattr(position_obj, 'id') else position_obj
         
            payload = {
                "fname": form.cleaned_data.get("fname"),
                "lname": form.cleaned_data.get("lname"),
                "email": form.cleaned_data.get("email"),
                "position": position_id,
                "address": form.cleaned_data.get("address"),
                "hiredate": str(form.cleaned_data.get("hiredate")),
            }
            
            files = {}
            if 'staff_picture' in request.FILES:
                files = {'staff_picture': request.FILES['staff_picture']}
            
            try:
                # 3. Send the PATCH request to your API
                response = requests.patch(url, data=payload, files=files, headers=headers)
                
                if response.status_code == 200:
                    messages.success(request, "Staff details updated successfully!")
                    return redirect('stafflist')
                else:
                    messages.error(request, f"Failed to update staff: {response.text}")
            
            except requests.exceptions.ConnectionError:
                messages.error(request, "Could not connect to the API server.")
    
    else:
        # GET Request: Fetch the existing employee data from the API
        try:
            response = requests.get(url, headers=headers)
            if response.status_code == 200:
                existing_data = response.json()
                
                # Format the date string so the HTML date picker can read it
                if 'hiredate' in existing_data and existing_data['hiredate']:
                    try:
                        parsed_date = datetime.strptime(existing_data['hiredate'], "%d %B %Y")
                        existing_data['hiredate'] = parsed_date.strftime("%Y-%m-%d")
                    except ValueError:
                        pass
                
                # Pre-populate the form using the API response data
                form = StaffForm(initial=existing_data)
            else:
                messages.error(request, "Could not retrieve employee details from the API.")
                return redirect('stafflist')
                
        except requests.exceptions.ConnectionError:
            messages.error(request, "API server offline.")
            form = StaffForm()

    return render(request, 'editstaff.html', {'form': form})


@require_POST
def deletestaff(request, pk):
    """
    Issues an HTTP DELETE request to the API backend to remove 
    a staff member profile.
    """
    url = f'http://127.0.0.1:8000/Staff/{pk}/'
    headers = {
        'Authorization': 'Token 2a6eede85d54e7bb0705cf62d79d8be2f9217454'
    }

    try:
        # Send the DELETE request to your DRF API
        response = requests.delete(url, headers=headers)
        
        # DRF typically returns a 204 No Content status code on successful deletion
        if response.status_code == 204:
            messages.success(request, "Staff member profile successfully deleted.")
        elif response.status_code == 200:
            messages.success(request, "Staff member profile successfully deleted.")
        elif response.status_code == 404:
            messages.error(request, "Deletion failed: Staff member record could not be found.")
        else:
            messages.error(request, f"Failed to delete staff member: {response.text}")
            
    except requests.exceptions.ConnectionError:
        messages.error(request, "Could not connect to the API server to perform deletion.")

    # Redirect back to your primary staff listing board layout page
    return redirect('stafflist')


def render_to_pdf(template_src, context_dict):
    template = get_template(template_src)
    html = template.render(context_dict)
    result = BytesIO()
    # Encoding ensures Naira ₦ symbol displays accurately without throwing errors
    pdf = pisa.pisaDocument(BytesIO(html.encode("UTF-8")), result)
    if not pdf.err:
        return result.getvalue()
    return None

def send_individual_payslip_email(pay_record):
    total_deduction = pay_record.tax_amount + pay_record.pension_amount
    gross_salary = total_deduction + pay_record.net_salary

    """
    Accepts a populated Staffpay record instance, builds the context mapping, 
    generates its unique PDF layout, and sends the attachment.
    """
    # Build context data matching your HTML template variable names exactly
    context = {
       'staffinfo': pay_record.staff,
        'pay': pay_record,
        # Pass the calculated numeric values directly to the template
        'total_deduction': total_deduction,
        'gross_salary': gross_salary,
        'salary_in_words': "Amount in Words Here"
    }
    
    # Render PDF passing down the context dictionary safely
    pdf_content = render_to_pdf('payslip.html', context)

    if pdf_content:
        subject = f"Monthly Payadvice - OBAZ Farm"
        message = (
            f"Dear {pay_record.staff.fname},\n\n"
            f"Please find your pay advice attached for the execution period ending {pay_record.payday}.\n\n"
            f"Best regards,\nObaz Payroll Team"
        )
        recipient = pay_record.staff.email

        email = EmailMessage(
            subject,
            message,
            settings.EMAIL_HOST_USER,
            [recipient]
        )
        
        email.attach(f'Payadvice_{pay_record.payday}.pdf', pdf_content, 'application/pdf')
        email.send()

def generatepayroll(request):
    if request.method == 'POST':
        selected_payday = request.POST.get('payday')
        
        if not selected_payday:
            messages.warning(request, "Please select a valid payment execution date.")
            return redirect('payroll') 
        
        if Staffpay.objects.filter(payday=selected_payday).exists():
            messages.warning(request, f"Payroll has already been processed for {selected_payday}!")
            return redirect('payroll')
            
        all_staff = Staff.objects.all()
        
        if not all_staff.exists():
            messages.warning(request, "No registered staff records found to calculate.")
            return redirect('payroll-dashboard')

        payroll_records_to_create = []
        skipped_count = 0

        # Calculate values for each member
        for member in all_staff:
            try:
                matching_rate_profile = SalaryRates.objects.get(position=member.position)
            except SalaryRates.DoesNotExist:
                skipped_count += 1
                continue

            new_pay_record = Staffpay(
                staff=member,
                salary_rate=matching_rate_profile,
                payday=selected_payday
            )
            
            # Run deductions calculations
            salary = new_pay_record.salary_rate.salary
            tax_pct = new_pay_record.salary_rate.tax
            pension_pct = new_pay_record.salary_rate.pension

            new_pay_record.tax_amount = (tax_pct / 100) * salary
            new_pay_record.pension_amount = (pension_pct / 100) * salary
            new_pay_record.net_salary = (salary - new_pay_record.tax_amount - new_pay_record.pension_amount)

            payroll_records_to_create.append(new_pay_record)

        # Bulk write objects to the database for performance optimization
        if payroll_records_to_create:
            Staffpay.objects.bulk_create(payroll_records_to_create)
            
            # Fire separate emails containing unique data records in sequence loop
            for record in payroll_records_to_create:
                try:
                    send_individual_payslip_email(record)
                except Exception as email_err:
                    print(f"Failed to transmit email statement out to {record.staff.email}: {email_err}")
            
            success_msg = f"Successfully generated payslips and dispatched statements for {len(payroll_records_to_create)} staff members."
            if skipped_count > 0:
                success_msg += f" (Skipped {skipped_count} members missing an assigned Salary Rate Tier)."
            
            messages.success(request, success_msg)
        else:
            messages.error(request, "No payroll stubs were generated. Verify staff members have rate tiers assigned.")

        return redirect('viewstaffpay') 

    return render(request, 'generate_payroll.html', locals())

#Add salary rates

def addsalaryrate(request):
    if request.method == 'POST':
        # 1. Initialize the form first so it can be used for validation
        form = SalaryrateForm(request.POST)
        
        if form.is_valid():
            url = 'http://127.0.0.1:8000/SalaryRate/' 
           
            # 2. Extract clean data from the form
            payload = {
                "position": form.cleaned_data.get("position"),
                "salary": form.cleaned_data.get("salary"),
                "tax": form.cleaned_data.get("tax"),
               
                "pension": form.cleaned_data.get("pension"),
                
            }
            
            print('Payload', payload)
            
            # 4. Correctly set up the Token Authorization Header
            headers = {
                'Authorization': 'Token 06ed2f2288215fbb535b00f2b5745d4ef487db6f'
            }
            
            try:
                # Send text data, binary files, and auth headers all together
                response = requests.post(url, data=payload, headers=headers)
                
                # Check if the API successfully created the staff record (201 Created)
                if response.status_code == 201:
                    messages.success(request, "Salary Rate added successfully!")
                    return redirect('salaryrate')
                else:
                   
                   
                    messages.error(request, f"Failed to add Salary rate: {response.text}")
            
            except requests.exceptions.ConnectionError:
                messages.error(request, "Could not connect to the API server.")
    else:
        form = SalaryrateForm()

    return render(request, 'addsalaryrates.html', {'form': form})

