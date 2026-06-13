from django import forms
from api.models import Staff

class StaffForm(forms.ModelForm):
    
    class Meta:
        model = Staff
        # Include all the fields you want to show in the form
        fields = ['fname', 'lname', 'email', 'position', 'staff_picture', 'address','hiredate']
        
        # Labels customize the text displayed next to the input fields
        labels = {
            'fname': 'First Name',
            'lname': 'Last Name',
            'email': 'Email Address',
            'position':'position',
            'staff_picture': 'Staff Profile Picture',
            'address': 'Home Address',
           
            'hiredate':'Hire Date',
        }
        
        # Widgets allow you to add CSS classes and HTML attributes for styling (e.g., Bootstrap)
        widgets = {
            'fname': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter first name'}),
            'lname': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter last name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Enter email address'}),
           'position': forms.Select(attrs={'class': 'form-select'}),
            'staff_picture': forms.FileInput(attrs={'class': 'form-control-file'}),
            'address': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter home address'}),
            'hiredate':forms.DateInput(attrs={'class': 'form-control', 'type':'date'}),
        }