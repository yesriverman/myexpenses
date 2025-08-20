# core/forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser

class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ['username', 'password1', 'password2', 'email', 'phone_number', 'profession', 'city', 'wife', 'kids']
    
from django import forms
from .models import Income, Expense

class IncomeForm(forms.ModelForm):
    class Meta:
        model = Income
        fields = ['amount', 'source', 'date']
        
from .models import ExpenseGroup, ExpenseLabel

class ExpenseGroupForm(forms.ModelForm):
    class Meta:
        model = ExpenseGroup
        fields = ['name']

class ExpenseLabelForm(forms.ModelForm):
    class Meta:
        model = ExpenseLabel
        fields = ['group', 'name', 'expected_monthly']


# class ExpenseForm(forms.ModelForm):
#     class Meta:
#         model = Expense
#         fields = ['label', 'amount', 'description', 'date']

# # core/forms.py

class ExpenseForm(forms.ModelForm):
    group = forms.ModelChoiceField(queryset=ExpenseGroup.objects.none(), required=True)
    
    class Meta:
        model = Expense
        fields = ['group', 'label', 'amount', 'date', 'description']

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user')
        super().__init__(*args, **kwargs)
        self.fields['group'].queryset = ExpenseGroup.objects.filter(user=user, is_deleted=False)
        self.fields['label'].queryset = ExpenseLabel.objects.none()

        if 'group' in self.data:
            try:
                group_id = int(self.data.get('group'))
                self.fields['label'].queryset = ExpenseLabel.objects.filter(group_id=group_id, user=user, is_deleted=False)
            except (ValueError, TypeError):
                pass
        elif self.instance.pk:
            self.fields['label'].queryset = ExpenseLabel.objects.filter(group=self.instance.label.group, user=user, is_deleted=False)
            self.fields['group'].initial = self.instance.label.group



# from django import forms
# from .models import ExpenseLabel

# class LabelExpenseForm(forms.ModelForm):
#     class Meta:
#         model = ExpenseLabel
#         fields = ['expected_monthly']

# LabelExpenseFormSet = forms.modelformset_factory(
#     ExpenseLabel,
#     form=LabelExpenseForm,
#     extra=0
# )


from django import forms
from .models import CustomUser  # or your user model

class ProfileForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'phone_number', 'profession', 'city', 'wife', 'kids']
        
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone_number' : forms.TextInput(attrs={'class': 'form-control'}),
            'profession' : forms.TextInput(attrs={'class': 'form-control'}),
            'city' : forms.TextInput(attrs={'class': 'form-control'}),
            'wife' : forms.TextInput(attrs={'class': 'form-control'}),
            'kids' :forms.NumberInput(attrs={'class': 'form-control'}),
        }
        
