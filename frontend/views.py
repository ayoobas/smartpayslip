from django.shortcuts import render, redirect
import requests
from django.urls import path
from django.contrib import messages
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from .forms import StaffForm


def home(request):
    return render(request, "index.html")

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

