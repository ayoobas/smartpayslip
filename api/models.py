from django.db import models
# POSITION_CHOICES = [
#         ('Manager', 'Manager'),
#         ('Developer', 'Developer'),
#         ('Accountant', 'Accountant'),
#         ('HR', 'HR'),
#         ('Staff', 'Staff'),
#     ]

# Create your models here.
    
class SalaryRates(models.Model):
    position = models.CharField(max_length=50, blank=True, null=True)
    salary = models.DecimalField(max_digits=10, decimal_places=2)
    tax = models.DecimalField(max_digits=10,decimal_places=2)
    pension = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        verbose_name = "SalaryRates"
        verbose_name_plural = "SalaryRates"  # Prevents Django from adding "s"

    def __str__(self):
        return f"{self.position}"
    
class Staff(models.Model):
    fname = models.CharField(max_length=100)
    lname =  models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    position = models.ForeignKey(SalaryRates,on_delete=models.CASCADE, blank=True, null=True)
    staff_picture = models.ImageField(upload_to='staff_pictures/', blank=True, null=True)
    address = models.CharField(max_length=100, blank=True, null=True)
    hiredate = models.DateField()
    class Meta:
        verbose_name = "Staff"
        verbose_name_plural = "Staff"  # Prevents Django from adding "s"
    
    def __str__(self):
        return f"{self.id}"

    # position/ SalaryRates
    # staff/staffid
    
class Staffpay(models.Model):
    staff = models.ForeignKey(Staff,on_delete=models.CASCADE)
    salary_rate =  models.ForeignKey(SalaryRates,on_delete=models.CASCADE, null = True)   
    net_salary = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    pension_amount = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    payday = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if self.salary_rate:
            salary = self.salary_rate.salary
            tax_percentage = self.salary_rate.tax
            pension_percentage = self.salary_rate.pension

            # Calculate deduction amounts
            self.tax_amount = (tax_percentage / 100) * salary
            self.pension_amount = (pension_percentage / 100) * salary

            # Calculate net salary
            self.net_salary = (salary - self.tax_amount - self.pension_amount)
        
        # CRITICAL: This line actually saves the data to the database
        super(Staffpay, self).save(*args, **kwargs)

    class Meta:
        verbose_name = "Staffpay"
        verbose_name_plural = "Staffpay"  # Prevents Django from adding "s"
        unique_together = ('staff', 'payday')
    
    def __str__(self):
        return f"{self.staff}"




# class Payslip(models.Model):
    
#     position =  models.ForeignKey(SalaryRates,on_delete=models.CASCADE, null = True)   
#     salary = models.DecimalField(max_digits=10, decimal_places=2)
    
#     created_at = models.DateTimeField(auto_now_add=True)

#     def __str__(self):
#         return f"{self.fname}"