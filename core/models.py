from django.db import models

# Create your models here.
from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    # Optional fields
    email = models.EmailField(blank=True, null=True)
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    profession = models.CharField(max_length=100, blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    wife = models.CharField(max_length=100, blank=True, null=True)
    kids = models.PositiveIntegerField(blank=True, null=True)

    def __str__(self):
        return self.username

from django.utils import timezone

# Income model
class Income(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    source = models.CharField(max_length=100)
    date = models.DateField(default=timezone.now)

    def __str__(self):
        return f"{self.source}: {self.amount}"

# Expense Group (e.g., Food, Transport)
class ExpenseGroup(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    order = models.PositiveIntegerField(default=0)
    is_deleted = models.BooleanField(default=False)

    class Meta:
        ordering = ['order']
        
    def __str__(self):
        return self.name

# Label (e.g., Groceries under Food)
class ExpenseLabel(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    group = models.ForeignKey(ExpenseGroup, on_delete=models.CASCADE, related_name='labels')
    name = models.CharField(max_length=100)
    expected_monthly = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    order = models.PositiveIntegerField(default=0)
    is_deleted = models.BooleanField(default=False)

    class Meta:
        ordering = ['order']
        
    def __str__(self):
        return f"{self.group.name} → {self.name}"
    
class Expense(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    label = models.ForeignKey(ExpenseLabel, on_delete=models.CASCADE, related_name='expenses')
    date = models.DateField(default=timezone.now)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.CharField(max_length=200, blank=True)
    def __str__(self):
        return f"{self.label.name} → {self.amount} on {self.date}"

class UserProfile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE)
    expected_income = models.FloatField(default=0)
    date = models.DateField(default=timezone.now)

    # def __str__(self):
    #     return f"{self.label.name}: {self.amount}"
        
# # models.py

# class ExpenseLabel(models.Model):
#     group = models.ForeignKey(ExpenseGroup, on_delete=models.CASCADE, related_name='labels')
#     name = models.CharField(max_length=100)
#     expected_monthly_expense = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
