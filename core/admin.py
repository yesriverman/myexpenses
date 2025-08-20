from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import CustomUser, Income, ExpenseGroup, ExpenseLabel, Expense

admin.site.register(CustomUser)
admin.site.register(Income)
admin.site.register(ExpenseGroup)
admin.site.register(ExpenseLabel)
admin.site.register(Expense)
