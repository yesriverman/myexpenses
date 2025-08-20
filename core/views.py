from django.shortcuts import get_object_or_404, render, redirect
from django.contrib.auth import login, authenticate, logout
from .forms import CustomUserCreationForm, ExpenseGroupForm, ExpenseLabelForm
from django.contrib.auth.forms import AuthenticationForm
from .utils import create_default_categories
from .forms import IncomeForm, ExpenseForm
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from datetime import date
from .models import CustomUser, ExpenseGroup, Income, Expense, ExpenseLabel, UserProfile
from django.utils import timezone
from django.db.models import Prefetch
from core.models import ExpenseLabel
from calendar import monthrange
import calendar
from .forms import ProfileForm
from datetime import date
from datetime import datetime
from collections import defaultdict
from django.utils.timezone import now
from datetime import date
from django.core.cache import cache
import random
from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password


def register_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            create_default_categories(user)
            login(request, user)  # Log in after registration

            return redirect('setup_all_groups_view')
            # return redirect('dashboard')  # We'll create this later
    else:
        form = CustomUserCreationForm()
    return render(request, 'register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def income_list(request):
    incomes = Income.objects.filter(user=request.user).order_by('-date')
    return render(request, 'income_list.html', {'incomes': incomes})

@login_required
def add_income(request):
    if request.method == 'POST':
        form = IncomeForm(request.POST)
        if form.is_valid():
            income = form.save(commit=False)
            income.user = request.user
            income.save()
            return redirect('income_list')  # We'll build this soon
    else:
        form = IncomeForm()
    return render(request, 'add_income.html', {'form': form})

@login_required
def income_edit(request, income_id):
    income = get_object_or_404(Income, id=income_id, user=request.user)
    form = IncomeForm(request.POST or None, instance=income)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('income_list')
    return render(request, 'income_edit.html', {'form': form})

@login_required
def income_delete(request, income_id):
    income = get_object_or_404(Income, id=income_id, user=request.user)
    if request.method == 'POST':
        income.delete()
        return redirect('income_list')
    return render(request, 'income_confirm_delete.html', {'income': income})

@login_required
def group_list(request):
    groups = ExpenseGroup.objects.filter(user=request.user, is_deleted=False)
    return render(request, 'group_list.html', {'groups': groups})

@login_required
def group_create(request):
    form = ExpenseGroupForm(request.POST or None)
    if form.is_valid():
        group = form.save(commit=False)
        group.user = request.user
        group.save()
        return redirect('setup_all_groups_view')
    return render(request, 'group_form.html', {'form': form})

@login_required
def group_edit(request, group_id):
    group = get_object_or_404(ExpenseGroup, pk=group_id, user=request.user)
    form = ExpenseGroupForm(request.POST or None, instance=group)
    if form.is_valid():
        form.save()
        return redirect('group_list')
    return render(request, 'group_form.html', {'form': form})

@login_required
def group_delete(request, group_id):
    group = get_object_or_404(ExpenseGroup, pk=group_id, user=request.user)
    group.is_deleted = True
    group.save()
    return redirect('group_list')
    # if request.method == 'POST':
    #     group.delete()
    #     return redirect('setup_all_groups_view')
    # return render(request, 'group_confirm_delete.html', {'group': group})

@login_required
def label_list(request):
    groups = ExpenseGroup.objects.filter(user=request.user).prefetch_related(
        Prefetch('labels', queryset=ExpenseLabel.objects.filter(is_deleted=False).order_by('order'))
    )
    return render(request, 'label_list.html', {'groups': groups})

@login_required
def profile_view(request):
    user = request.user
    return render(request, 'profile.html', {'user': user})

@login_required
def edit_profile_view(request):
    user = request.user
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = ProfileForm(instance=user)
    return render(request, 'edit_profile.html', {'form': form})

@login_required
def label_create(request):
    form = ExpenseLabelForm(request.POST or None)
    form.fields['group'].queryset = ExpenseGroup.objects.filter(user=request.user, is_deleted=False)
    if form.is_valid():
        label = form.save(commit=False)
        label.user = request.user
        label.save()
        return redirect('setup_all_groups_view')
    return render(request, 'label_form.html', {'form': form})

@login_required
def label_edit(request, label_id):
    label = get_object_or_404(ExpenseLabel, pk=label_id, user=request.user)
    form = ExpenseLabelForm(request.POST or None, instance=label)
    form.fields['group'].queryset = ExpenseGroup.objects.filter(user=request.user, is_deleted=False)
    if form.is_valid():
        form.save()
        return redirect('label_list')
    return render(request, 'label_form.html', {'form': form})

@login_required
def label_delete(request, label_id):
    label = get_object_or_404(ExpenseLabel, pk=label_id, user=request.user)
    label.is_deleted = True
    label.save()
    return redirect('label_list')
    
    # if request.method == 'POST':
    #     label.delete()
    #     return redirect('setup_all_groups_view')
    # return render(request, 'label_confirm_delete.html', {'label': label})

@login_required
def expense_list(request):
    expenses = Expense.objects.filter(user=request.user, ).select_related('label', 'label__group')
    return render(request, 'expense_list.html', {'expenses': expenses})

@login_required
def expense_create(request):
    form = ExpenseForm(request.POST or None, user=request.user)
    if form.is_valid():
        expense = form.save(commit=False)
        expense.user = request.user
        expense.save()
        return redirect('expense_list')
    return render(request, 'expense_form.html', {'form': form})

@login_required
def expense_edit(request, expense_id):
    expense = get_object_or_404(Expense, pk=expense_id, user=request.user)
    form = ExpenseForm(request.POST or None, instance=expense, user=request.user)
    if form.is_valid():
        form.save()
        return redirect('expense_list')
    return render(request, 'expense_form.html', {'form': form})

@login_required
def expense_delete(request, expense_id):
    expense = get_object_or_404(Expense, pk=expense_id, user=request.user)
    if request.method == 'POST':
        expense.delete()
        return redirect('expense_list')
    return render(request, 'expense_confirm_delete.html', {'expense': expense})

@login_required
def dashboard(request):
    today = date.today()
    current_month = today.month
    current_year = today.year

    # Filter user's data for current month
    incomes = Income.objects.filter(user=request.user, date__month=current_month, date__year=current_year)
    expenses = Expense.objects.filter(user=request.user, date__month=current_month, date__year=current_year)

    # Totals
    total_income = incomes.aggregate(Sum('amount'))['amount__sum'] or 0
    total_expense = expenses.aggregate(Sum('amount'))['amount__sum'] or 0

    # Budget comparison per label
    label_data = []
    labels = ExpenseLabel.objects.filter(group__user=request.user, is_deleted=False)
    for label in labels:
        label_expenses = expenses.filter(label=label)
        total_label_expense = label_expenses.aggregate(Sum('amount'))['amount__sum'] or 0
        label_data.append({
            'label': label.name,
            'expected': label.expected_monthly,
            'actual': total_label_expense,
            'difference': label.expected_monthly - total_label_expense
        })

    context = {
        'total_income': total_income,
        'total_expense': total_expense,
        'label_data': label_data,
    }
    return render(request, 'dashboard.html', context)

@login_required
def labels_by_group(request, group_id):
    group = ExpenseGroup.objects.get(id=group_id, user=request.user)
    labels = ExpenseLabel.objects.filter(group=group, user=request.user, is_deleted=False)
    return render(request, 'labels_by_group.html', {
        'group': group,
        'labels': labels
    })

@login_required
def setup_all_groups_view(request):
    user = request.user
    profile, _ = UserProfile.objects.get_or_create(user=user)

    groups = ExpenseGroup.objects.filter(user=user, is_deleted=False).prefetch_related('labels')

    annual_total = 0
    monthly_share = 0
    group_data = []
    total_monthly_expense = 0

    if request.method == 'POST':
        # Update income
        income = request.POST.get('expected_income')
        
        if income:
            try:
                profile.expected_income = float(income)
                
                profile.save()
            except ValueError:
                pass

        # Update group names and label values
        for group in groups:
            group_name_key = f'group_name_{group.id}'
            new_group_name = request.POST.get(group_name_key)
            if new_group_name:
                group.name = new_group_name
                group.save()

            for label in group.labels.all():
                label_name_key = f'label_name_{label.id}'
                expense_key = f'label_expense_{label.id}'
                new_label_name = request.POST.get(label_name_key)
                new_expense = request.POST.get(expense_key)

                if new_label_name:
                    label.name = new_label_name
                if new_expense:
                    try:
                        label.expected_monthly = float(new_expense)
                    except ValueError:
                        pass
                label.save()

        # Recalculate annual total and update annual_savings
        annual_group = ExpenseGroup.objects.filter(user=user, name='Annual Expenses').first()
        monthly_group = ExpenseGroup.objects.filter(user=user, name='Monthly Expenses').first()

        if annual_group and monthly_group:
            annual_total = sum(label.expected_monthly for label in annual_group.labels.all())
            monthly_share = round(annual_total / 12, 2)
        
        # if group.name != "Annual Expenses":
        #     total_monthly_expense += group_total
            

            try:
                annual_savings_label = monthly_group.labels.get(name='annual_savings')
                annual_savings_label.expected_monthly = monthly_share
                annual_savings_label.save()
            except ExpenseLabel.DoesNotExist:
                ExpenseLabel.objects.create(
                    name='annual_savings',
                    expected_monthly=monthly_share,
                    group=monthly_group,
                    user=user
                )

        return redirect('setup_all_groups_view')  # Refresh after POST

    # GET request — calculate totals for display
    annual_group = ExpenseGroup.objects.filter(user=user, name='Annual Expenses').first()
    if annual_group:
        annual_total = sum(label.expected_monthly for label in annual_group.labels.all())
        monthly_share = round(annual_total / 12, 2)

    # Build group data for template
    for group in groups:
        labels = group.labels.all()
        group_total = sum(label.expected_monthly for label in labels)
        group_data.append({
            'group': group,
            'labels': labels,
            'group_total': group_total,
        })
    total_monthly_expense = 0

    for group in groups:
        if group.name != "Annual Expenses":
            group_total = sum(label.expected_monthly for label in group.labels.all())
            total_monthly_expense += group_total
            
    annual_income = round(profile.expected_income * 12, 2)
    
    net_monthly = int(profile.expected_income) - int(total_monthly_expense)
    
    
    return render(request, 'setup_all_groups.html', {
        'groups': groups,
        'group_data': group_data,
        'expected_income': profile.expected_income,
        'annual_total': annual_total,
        'monthly_share': monthly_share,
        'annual_income': annual_income,
        'total_monthly_expense': total_monthly_expense,
        'net_monthly' : net_monthly,
    })

@login_required
def expense_list_view(request):
    user = request.user
    groups = ExpenseGroup.objects.filter(user=user, is_deleted=False).prefetch_related('labels')
    today = date.today().isoformat()  # 'YYYY-MM-DD' format for HTML input
    
    if request.method == 'POST':
        for group in groups:
            for label in group.labels.all():
                field_name = f'expense_{label.id}'
                value = request.POST.get(field_name)
                
                amount_field = f'expense_{label.id}'
                date_field = f'date_{label.id}'

                amount = request.POST.get(amount_field)
                expense_date = request.POST.get(date_field)
                if value:
                    Expense.objects.create(
                        label=label,
                        amount=float(value),
                        date=expense_date or date.today(),
                        user=user
                    )
        return redirect('expense_list')

    return render(request, 'expense_list_view.html', {
        'groups': groups,
        'today': today,
    })

@login_required
def expense_add_view(request):
    user = request.user
    groups = ExpenseGroup.objects.filter(user=user, is_deleted=False).prefetch_related('labels')
    selected_group_id = request.GET.get('group')
    selected_group = None
    labels = []

    if selected_group_id:
        selected_group = ExpenseGroup.objects.filter(id=selected_group_id, user=user, is_deleted=False).first()
        if selected_group:
            labels = selected_group.labels.all()

    if request.method == 'POST':
        for label in labels:
            field_name = f'expense_{label.id}'
            value = request.POST.get(field_name)
            if value:
                Expense.objects.create(
                    label=label,
                    amount=float(value),
                    date=timezone.now().date(),
                    user=user
                )
        return redirect('expense_list')

    return render(request, 'expense_add_list.html', {
        'groups': groups,
        'selected_group': selected_group,
        'labels': labels,
    })

def move_group_up(request, pk):
    group = get_object_or_404(ExpenseGroup, pk=pk, user=request.user)
    above = ExpenseGroup.objects.filter(user=request.user, order__lt=group.order).order_by('-order').first()
    if above:
        group.order, above.order = above.order, group.order
        group.save()
        above.save()
    return redirect('group_list')

def move_group_down(request, pk):
    group = get_object_or_404(ExpenseGroup, pk=pk, user=request.user)
    below = ExpenseGroup.objects.filter(user=request.user, order__gt=group.order).order_by('order').first()
    if below:
        group.order, below.order = below.order, group.order
        group.save()
        below.save()
    return redirect('group_list')

def move_label_up(request, pk):
    label = get_object_or_404(ExpenseLabel, pk=pk, group__user=request.user)
    above = ExpenseLabel.objects.filter(
        group=label.group,
        order__lt=label.order
    ).order_by('-order').first()

    if above:
        label.order, above.order = above.order, label.order
        label.save()
        above.save()

    return redirect('label_list')

def move_label_down(request, pk):
    label = get_object_or_404(ExpenseLabel, pk=pk, group__user=request.user)
    below = ExpenseLabel.objects.filter(
        group=label.group,
        order__gt=label.order
    ).order_by('order').first()

    if below:
        label.order, below.order = below.order, label.order
        label.save()
        below.save()

    return redirect('label_list')

User = get_user_model()
def request_otp_view(request):
    phone = request.POST.get('phone_number')
    users = User.objects.filter(phone_number=phone)

    if not users.exists():
        return render(request, 'otp/request.html', {'error': 'Phone number not found'})
    elif users.count() > 1:
        return render(request, 'otp/request.html', {
            'error': 'Multiple accounts share this phone number. Please contact support.'
        })
    else:
        user = users.first()
        otp = str(random.randint(100000, 999999))
        cache.set(f"otp_{phone}", otp, timeout=300)
        print(f"OTP for {phone}: {otp}")
        return render(request, 'otp/verify.html', {'phone': phone})

def verify_otp_view(request):
    if request.method != 'POST':
        return render(request, 'otp/verify.html', {'error': 'Invalid request method'})

    print("OTP verification view triggered")

    phone = request.POST.get('phone_number')
    entered_otp = request.POST.get('otp')
    cached_otp = cache.get(f"otp_{phone}")

    if cached_otp is None:
        return render(request, 'otp/verify.html', {
            'phone': phone,
            'error': 'OTP expired. Please request a new one.'
        })

    if entered_otp != cached_otp:
        return render(request, 'otp/verify.html', {
            'phone': phone,
            'error': 'Incorrect OTP. Please try again.'
        })

    users = User.objects.filter(phone_number=phone)
    if users.count() == 1:
        user = users.first()
        return redirect('reset_password', user_id=user.id)
    else:
        return render(request, 'otp/verify.html', {
            'phone': phone,
            'error': 'Unexpected error. Please contact support.'
        })

def reset_password_view(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if request.method == 'POST':
        new_password = request.POST.get('new_password')
        confirm_password = request.POST.get('confirm_password')
        if new_password != confirm_password:
            return render(request, 'otp/reset_password.html', {
                'error': 'Passwords do not match.',
                'user_id': user_id,
                'username': user.username
            })
        user.password = make_password(new_password)
        user.save()
        return redirect('login')

    return render(request, 'otp/reset_password.html', {
        'user_id': user_id,
        'username': user.username
    })

def home(request):
    user = request.user
    today = date.today()
    # Get start and end dates from GET params or default to current month
    start_str = request.GET.get('start_date')
    end_str = request.GET.get('end_date')

    if start_str and end_str:
        start_date = date.fromisoformat(start_str)
        end_date = date.fromisoformat(end_str)
    else:
        start_date = today.replace(day=1)
        end_date = today

    # Filter expenses and incomes
    expenses = Expense.objects.filter(user=user, date__range=(start_date, end_date))
    incomes = Income.objects.filter(user=user, date__range=(start_date, end_date))

    total_expense = expenses.aggregate(Sum('amount'))['amount__sum'] or 0
    total_income = incomes.aggregate(Sum('amount'))['amount__sum'] or 0
    balance = total_income - total_expense

    total = expenses.aggregate(Sum('amount'))['amount__sum'] or 0
    # Group expenses by label
    grouped_expenses = defaultdict(lambda: {'items': [], 'total': 0})
    for expense in expenses:
        label_name = expense.label.name if expense.label else "(No label)"
        grouped_expenses[label_name]['items'].append(expense)
        grouped_expenses[label_name]['total'] += expense.amount

    context = {
        'start_date': start_date.isoformat(),
        'end_date': end_date.isoformat(),
        'total_expense': total_expense,
        'total_income': total_income,
        'balance': balance,
        'grouped_expenses': dict(grouped_expenses),
        
        'expenses': expenses,
        'total': total,

    }
    
    
    
    
# views.py

# def reorder_groups(request):
#     user = request.user
#     groups = list(ExpenseGroup.objects.filter(user=user).order_by('order'))

#     if request.method == 'POST':
#         group_id = int(request.POST.get('move_up') or request.POST.get('move_down'))
#         index = next((i for i, g in enumerate(groups) if g.id == group_id), None)

#         if index is not None:
#             if 'move_up' in request.POST and index > 0:
#                 groups[index].order, groups[index - 1].order = groups[index - 1].order, groups[index].order
#             elif 'move_down' in request.POST and index < len(groups) - 1:
#                 groups[index].order, groups[index + 1].order = groups[index + 1].order, groups[index].order

#             for g in groups:
#                 g.save()

#     return redirect('reorder_groups')

# core/views.py
    # today = timezone.now()
    # year = int(request.GET.get('year', today.year))
    # month = int(request.GET.get('month', today.month))
    # months = [(i, calendar.month_name[i]) for i in range(1, 13)]
    # # years = list(range(2023, datetime.now().year + 2))  # e.g. 2023–2026
    # current_year = datetime.now().year
    # years = list(range(2023, current_year + 1))  # e.g. 2023–2026
    
    # start_date = timezone.datetime(year, month, 1)
    # end_date = timezone.datetime(year, month, monthrange(year, month)[1], 23, 59, 59)

    # today = now().date()
    # current_month = today.month
    # current_year = today.year

    # # Filter incomes and expenses for current month
    # monthly_incomes = Income.objects.filter(date__year=current_year, date__month=current_month, user=request.user)
    # monthly_expenses = Expense.objects.filter(date__year=current_year, date__month=current_month, user=request.user)

    # total_income = monthly_incomes.aggregate(Sum('amount'))['amount__sum'] or 0
    # total_expense = monthly_expenses.aggregate(Sum('amount'))['amount__sum'] or 0
    # balance = total_income - total_expense

    
    # expenses = Expense.objects.filter(
    #     user=request.user,
    #     date__range=(start_date, end_date),
    #     label__is_deleted=False  # optional: exclude deleted labels
    # )

    # total = expenses.aggregate(Sum('amount'))['amount__sum'] or 0
    
    # grouped_expenses = defaultdict(lambda: {'items': [], 'total': 0})

    # for expense in expenses:
    #     label_name = expense.label.name if expense.label else "(No label)"
    #     grouped_expenses[label_name]['items'].append(expense)
    #     grouped_expenses[label_name]['total'] += expense.amount
    # # grouped_expenses = defaultdict(list)
    # # for expense in expenses:
    # #     grouped_expenses[expense.label.name].append(expense)
    # #     sum(item.amount for item in items)
    # context = {
    #     'expenses': expenses,
    #     'total': total,
    #     'selected_month': month,
    #     'months' : months,
    #     'selected_year': year,
    #     'years': years,
    #     'grouped_expenses': dict(grouped_expenses),
    #     'total_income': total_income,
    #     'total_expense': total_expense,
    #     'balance': balance,
    # }
    return render(request, 'home.html', context)


@login_required
def welcome_view(request):
    if request.method == 'POST':
        monthly_income = request.POST.get('monthly_income')
        request.session['monthly_income'] = float(monthly_income)
        return redirect('annual_expense_setup')
    return render(request, 'welcome.html')

@login_required
def annual_expense_setup(request):
    annual_labels = ExpenseLabel.objects.filter(user=request.user, group__name='Annual Expenses')
    if request.method == 'POST':
        for label in annual_labels:
            key = f'label_{label.id}'
            value = request.POST.get(key)
            if value:
                label.expected_monthly = float(value)
                label.save()
        return redirect('monthly_expense_setup')
    return render(request, 'onboarding/annual_expense_setup.html', {'labels': annual_labels})

@login_required
def monthly_expense_setup(request):
    monthly_income = request.session.get('monthly_income', 0)
    annual_labels = ExpenseLabel.objects.filter(user=request.user, group__name='Annual Expenses')
    monthly_labels = ExpenseLabel.objects.filter(user=request.user, group__name='Monthly Expenses')

    # Calculate total annual expense and monthly share
    total_annual = sum(label.expected_monthly for label in annual_labels)
    monthly_share = round(total_annual / 12, 2)

    # Update 'annual_savings' label
    try:
        annual_savings_label = monthly_labels.get(name='annual_savings')
        annual_savings_label.expected_monthly = monthly_share
        annual_savings_label.save()
    except ExpenseLabel.DoesNotExist:
        pass

    if request.method == 'POST':
        for label in monthly_labels:
            key = f'label_{label.id}'
            value = request.POST.get(key)
            if value:
                label.expected_monthly = float(value)
                label.save()
        return redirect('setup_all_groups_view')

    return render(request, 'onboarding/monthly_expense_setup.html', {
        'monthly_income': monthly_income,
        'monthly_share': monthly_share,
        'monthly_labels': monthly_labels,
        'total_annual': total_annual
    })




# @login_required
# def label_list(request):
#     labels = ExpenseLabel.objects.filter(user=request.user, is_deleted=False).select_related('group')
#     return render(request, 'label_list.html', {'labels': labels})

# def request_otp_view(request):
#     phone = request.POST.get('phone_number')
#     try:
#         users = User.objects.filter(phone_number=phone)
#         if not users.exists():
#             return render(request, 'otp/request.html', {'error': 'Phone number not found'})

#         elif users.count() > 1:
#             return render(request, 'otp/request.html', {
#                 'error': 'Multiple accounts share this phone number. Please contact support.'
#             })
            
#     except User.DoesNotExist:
#         return render(request, 'otp/request.html', {'error': 'Phone number not found'})

#     otp = str(random.randint(100000, 999999))
#     cache.set(f"otp_{phone}", otp, timeout=300)  # Store for 5 minutes
#     # Simulate sending SMS (for now, just print it)
#     print(f"OTP for {phone}: {otp}")
#     return render(request, 'otp/verify.html', {'phone': phone})
# def verify_otp_view(request):
#     phone = request.POST.get('phone_number')
#     entered_otp = request.POST.get('otp')
#     cached_otp = cache.get(f"otp_{phone}")

#     if cached_otp is None:
#         return render(request, 'otp/verify.html', {
#             'phone': phone,
#             'error': 'OTP expired. Please request a new one.'
#         })

#     if entered_otp != cached_otp:
#         return render(request, 'otp/verify.html', {
#             'phone': phone,
#             'error': 'Incorrect OTP. Please try again.'
#         })

#     # OTP is correct — now fetch the user
#     users = User.objects.filter(phone_number=phone)
#     if users.count() == 1:
#         user = users.first()
#         # You can log the user in, or redirect to password reset
#         return redirect('reset_password', user_id=user.id)
#     else:
#         return render(request, 'otp/verify.html', {
#             'phone': phone,
#             'error': 'Unexpected error. Please contact support.'
#         })

# from django.shortcuts import redirect
# def verify_otp_view(request):
#     phone = request.POST.get('phone_number')
#     entered_otp = request.POST.get('otp')

#     cached_otp = cache.get(f"otp_{phone}")

#     if cached_otp == entered_otp:
#         cache.delete(f"otp_{phone}")  # Clean up
#         request.session['verified_phone'] = phone
#         return redirect('change_password')
#         # # OTP is valid — proceed to password reset or login
#         # return render(request, 'otp/success.html')
#     else:
#         return render(request, 'otp/verify.html', {
#             'phone': phone,
#             'error': 'Invalid or expired OTP'
#         })
        
# @login_required
# def expense_list_view(request):
#     user = request.user
#     groups = ExpenseGroup.objects.filter(user=user).prefetch_related('labels')
#     selected_group_id = request.GET.get('group')
#     selected_group = None
#     labels = []

#     if selected_group_id:
#         selected_group = ExpenseGroup.objects.filter(id=selected_group_id, user=user).first()
#         if selected_group:
#             labels = selected_group.labels.all()

#     if request.method == 'POST':
#         for label in labels:
#             field_name = f'expense_{label.id}'
#             value = request.POST.get(field_name)
#             if value:
#                 Expense.objects.create(
#                     label=label,
#                     amount=float(value),
#                     date=timezone.now().date(),
#                     user=user
#                 )
#         return redirect('expense_list_view')

#     return render(request, 'expense_list.html', {
#         'groups': groups,
#         'selected_group': selected_group,
#         'labels': labels,
#     })




# @login_required
# def setup_all_groups_view(request):
#     user = request.user
#     profile, _ = UserProfile.objects.get_or_create(user=user)

#     # Fetch all groups and labels
#     groups = ExpenseGroup.objects.filter(user=user).prefetch_related('labels')
#     group_data = {group.id: group.labels.all() for group in groups}

#     # Initialize totals
#     annual_total = 0
#     monthly_share = 0

#     if request.method == 'POST':
#         # Update expected income
#         expected_income = request.POST.get('expected_income')
#         if expected_income:
#             profile.expected_income = float(expected_income)
#             profile.save()

#         # Update label values
#         for group in groups:
#             for label in group.labels.all():
#                 field_name = f'label_expense_{label.id}'
#                 value = request.POST.get(field_name)
#                 if value:
#                     label.expected_monthly = float(value)
#                     label.save()

#         # Recalculate annual total and update annual_savings
#         annual_group = ExpenseGroup.objects.filter(user=user, name='Annual Expenses').first()
#         monthly_group = ExpenseGroup.objects.filter(user=user, name='Monthly Expenses').first()

#         if annual_group and monthly_group:
#             annual_total = sum(label.expected_monthly for label in annual_group.labels.all())
#             monthly_share = round(annual_total / 12, 2)

#             try:
#                 annual_savings_label = monthly_group.labels.get(name='annual_savings')
#                 annual_savings_label.expected_monthly = monthly_share
#                 annual_savings_label.save()
#             except ExpenseLabel.DoesNotExist:
#                 ExpenseLabel.objects.create(
#                     name='annual_savings',
#                     expected_monthly=monthly_share,
#                     group=monthly_group,
#                     user=user
#                 )

#         # Refresh page after POST
#         return redirect('setup_all_groups_view')

#     # GET request — calculate totals for display
#     annual_group = ExpenseGroup.objects.filter(user=user, name='Annual Expenses').first()
#     if annual_group:
#         annual_total = sum(label.expected_monthly for label in annual_group.labels.all())
#         monthly_share = round(annual_total / 12, 2)

#     return render(request, 'setup_all_groups.html', {
#         'groups': groups,
#         'group_data': group_data,
#         'expected_income': profile.expected_income,
#         'annual_total': annual_total,
#         'monthly_share': monthly_share,
#     })


# @login_required
# def setup_all_groups_view(request):
#     user = request.user
#     profile, _ = UserProfile.objects.get_or_create(user=user)

#     # Fetch all groups and labels
#     groups = ExpenseGroup.objects.filter(user=user).prefetch_related('labels')
#     group_data = {group.id: group.labels.all() for group in groups}

#     annual_total = 0
#     monthly_share = 0

#     if request.method == 'POST':
#         # Update expected income
#         expected_income = request.POST.get('expected_income')
#         if expected_income:
#             profile.expected_income = float(expected_income)
#             profile.save()

#         # Update label values
#         for group in groups:
#             for label in group.labels.all():
#                 field_name = f'label_expense_{label.id}'
#                 value = request.POST.get(field_name)
#                 if value:
#                     label.expected_monthly = float(value)
#                     label.save()

#         # Recalculate annual total
#         annual_group = ExpenseGroup.objects.filter(user=user, name='Annual Expenses').first()
#         monthly_group = ExpenseGroup.objects.filter(user=user, name='Monthly Expenses').first()

#         if annual_group and monthly_group:
#             annual_total = sum(label.expected_monthly for label in annual_group.labels.all())
#             monthly_share = round(annual_total / 12, 2)

#             try:
#                 annual_savings_label = monthly_group.labels.get(name='annual_savings')
#                 annual_savings_label.expected_monthly = monthly_share
#                 annual_savings_label.save()
#             except ExpenseLabel.DoesNotExist:
#                 ExpenseLabel.objects.create(
#                     name='annual_savings',
#                     expected_monthly=monthly_share,
#                     group=monthly_group,
#                     user=user
#                 )

#         return redirect('setup_all_groups_view')  # Refresh after POST

#     # If GET, calculate annual_total for display
#     annual_group = ExpenseGroup.objects.filter(user=user, name='Annual Expenses').first()
#     if annual_group:
#         annual_total = sum(label.expected_monthly for label in annual_group.labels.all())
#         monthly_share = round(annual_total / 12, 2)

#     return render(request, 'setup_all_groups.html', {
#         'groups': groups,
#         'group_data': group_data,
#         'expected_income': profile.expected_income,
#         'annual_total': annual_total,
#         'monthly_share': monthly_share,
#     })


# @login_required
# def setup_all_groups_view(request):
#     user = request.user
#     profile, _ = UserProfile.objects.get_or_create(user=user)
#     groups = ExpenseGroup.objects.filter(user=user).prefetch_related('labels')

#     if request.method == 'POST':
#         # Update income
#         income = request.POST.get('expected_income')
#         if income:
#             try:
#                 profile.expected_income = float(income)
#                 profile.save()
#             except ValueError:
#                 pass

#         # Update groups and labels
#         for group in groups:
#             group_name_key = f'group_name_{group.id}'
#             new_group_name = request.POST.get(group_name_key)
#             if new_group_name:
#                 group.name = new_group_name
#                 group.save()

#             for label in group.labels.all():
#                 label_name_key = f'label_name_{label.id}'
#                 expense_key = f'label_expense_{label.id}'
#                 new_label_name = request.POST.get(label_name_key)
#                 new_expense = request.POST.get(expense_key)
#                 if new_label_name:
#                     label.name = new_label_name
#                 if new_expense:
#                     try:
#                         label.expected_monthly = float(new_expense)
#                     except ValueError:
#                         pass
#                 label.save()

#         return redirect('setup_all_groups_view')

#     # Calculate totals
#     annual_income = round(profile.expected_income * 12, 2)
#     group_data = []
#     for group in groups:
#         labels = group.labels.all()
#         group_total = sum(label.expected_monthly for label in labels)
#         group_data.append({
#             'group': group,
#             'labels': labels,
#             'group_total': group_total,
#         })

#     return render(request, 'setup_all_groups.html', {
#         'groups': groups,
#         'group_data': group_data,
#         'expected_income': profile.expected_income,
#         'annual_income': annual_income,
#     })



# @login_required
# def setup_all_groups_view(request):
#     user = request.user
#     profile, _ = UserProfile.objects.get_or_create(user=user)
#     groups = ExpenseGroup.objects.filter(user=user).prefetch_related('labels')

#     if request.method == 'POST':
#         # ✅ Update income
#         income = request.POST.get('expected_income')
#         if income:
#             try:
#                 profile.expected_income = float(income)
#                 profile.save()
#             except ValueError:
#                 pass  # optionally handle invalid input

#         # ✅ Update groups and labels
#         for group in groups:
#             group_name_key = f'group_name_{group.id}'
#             new_group_name = request.POST.get(group_name_key)
#             if new_group_name:
#                 group.name = new_group_name
#                 group.save()

#             for label in group.labels.all():
#                 label_name_key = f'label_name_{label.id}'
#                 expense_key = f'label_expense_{label.id}'
#                 new_label_name = request.POST.get(label_name_key)
#                 new_expense = request.POST.get(expense_key)
#                 if new_label_name:
#                     label.name = new_label_name
#                 if new_expense:
#                     try:
#                         label.expected_monthly = float(new_expense)
#                     except ValueError:
#                         pass
#                 label.save()

#         return redirect('setup_all_groups_view')

#     return render(request, 'setup_all_groups.html', {
#         'groups': groups,
#         'expected_income': profile.expected_income,
#     })


# @login_required
# def setup_all_groups_view(request):
#     user = request.user
#     monthly_income = request.session.get('monthly_income', 0)
#     total_annual = request.session.get('total_annual', 0)
#     monthly_share = request.session.get('monthly_share', 0)

#     groups = ExpenseGroup.objects.filter(user=user).prefetch_related('labels')
#     group_data = []
#     total_monthly_expense = 0
#     annual_group_total = 0

#     for group in groups:
#         labels = group.labels.all()
#         group_total = sum(label.expected_monthly for label in labels)

#         if group.name == 'Annual Expenses':
#             annual_group_total = group_total
#         else:
#             total_monthly_expense += group_total

#         group_data.append({
#             'group': group,
#             'labels': labels,
#             'group_total': group_total,
#             'is_annual': group.name == 'Annual Expenses',
#         })

#     combined_total = total_monthly_expense + monthly_share
#     balance_ok = combined_total <= monthly_income

#     context = {
#         'group_data': group_data,
#         'monthly_income': monthly_income,
#         'total_annual': total_annual,
#         'monthly_share': monthly_share,
#         'total_monthly_expense': total_monthly_expense,
#         'annual_group_total': annual_group_total,
#         'combined_total': combined_total,
#         'balance_ok': balance_ok,
#     }
#     return render(request, 'setup_all_groups.html', context)


# @login_required
# def setup_all_groups_view(request):
#     user = request.user
#     monthly_income = request.session.get('monthly_income', 0)
#     total_annual = request.session.get('total_annual', 0)
#     monthly_share = request.session.get('monthly_share', 0)

#     groups = ExpenseGroup.objects.filter(user=user).prefetch_related('labels')
#     group_data = []
#     total_monthly_expense = 0

#     for group in groups:
#         labels = group.labels.all()
#         group_total = sum(label.expected_monthly for label in labels)
#         total_monthly_expense += group_total

#         group_data.append({
#             'group': group,
#             'labels': labels,
#             'group_total': group_total,
#         })

#     balance_ok = total_monthly_expense <= monthly_income

#     context = {
#         'group_data': group_data,
#         'monthly_income': monthly_income,
#         'total_annual': total_annual,
#         'monthly_share': monthly_share,
#         'total_monthly_expense': total_monthly_expense,
#         'balance_ok': balance_ok,
#     }
#     return render(request, 'setup_all_groups.html', context)

# @login_required
# def setup_all_groups_view(request):
#     user = request.user
    
#     groups = ExpenseGroup.objects.filter(user=user).prefetch_related('labels')

#     if request.method == 'POST':
#         for group in groups:
#             group_name_key = f'group_name_{group.id}'
#             new_group_name = request.POST.get(group_name_key)
#             if new_group_name:
#                 group.name = new_group_name
#                 group.save()

#             for label in group.labels.all():
#                 label_name_key = f'label_name_{label.id}'
#                 expense_key = f'label_expense_{label.id}'

#                 new_label_name = request.POST.get(label_name_key)
#                 new_expense = request.POST.get(expense_key)

#                 if new_label_name:
#                     label.name = new_label_name
#                 if new_expense:
#                     try:
#                         label.expected_monthly = float(new_expense)
#                     except ValueError:
#                         pass  # optionally handle invalid input
#                 label.save()

#         return redirect('dashboard')  # or show a success message

#     return render(request, 'setup_all_groups.html', {'groups': groups})

# @login_required
# def income_list(request):
#     if request.method == 'POST':
#         name = request.POST.get('name')
#         if name:
#             Income.objects.create(name=name, user=request.user)
#             return redirect('income_list')
#     incomes = Income.objects.filter(user=request.user)
#     return render(request, 'income_list.html', {'incomes': incomes})

# @login_required
# def group_list(request):
#     if request.method == 'POST':
#         name = request.POST.get('name')
#         if name:
#             ExpenseGroup.objects.create(name=name, user=request.user)
#             return redirect('group_list')
#     groups = ExpenseGroup.objects.filter(user=request.user)
#     return render(request, 'group_list.html', {'groups': groups})

# @login_required
# def add_group(request):
#     if request.method == 'POST':
#         form = ExpenseGroupForm(request.POST)
#         if form.is_valid():
#             group = form.save(commit=False)
#             group.user = request.user
#             group.save()
#             return redirect('group_list')
#     else:
#         form = ExpenseGroupForm()
#     return render(request, 'add_group.html', {'form': form})




# @login_required
# def label_list(request):
#     if request.method == 'POST':
#         name = request.POST.get('name')
#         if name:
#             ExpenseLabel.objects.create(name=name, user=request.user)
#             return redirect('label_list')
#     labels = ExpenseGroup.objects.filter(user=request.user)
#     return render(request, 'label_list.html', {'labels': labels})

# @login_required
# def add_label(request):
#     user_groups = ExpenseGroup.objects.filter(user=request.user)
#     if request.method == 'POST':
#         form = ExpenseLabelForm(request.POST)
#         form.fields['group'].queryset = user_groups
#         if form.is_valid():
#             label = form.save(commit=False)
#             label.user = request.user
#             label.save()
#             return redirect('label_list')
#     else:
#         form = ExpenseLabelForm()
#         form.fields['group'].queryset = user_groups
#     return render(request, 'add_label.html', {'form': form})

# @login_required
# def expense_list(request):
#     if request.method == 'POST':
#         name = request.POST.get('name')
#         if name:
#             Expense.objects.create(name=name, user=request.user)
#             return redirect('expense_list')
#     expenses = Expense.objects.filter(user=request.user)
#     return render(request, 'expense_list.html', {'expenses': expenses})

# @login_required
# def add_expense(request):
#     if request.method == 'POST':
#         form = ExpenseForm(request.POST)
#         if form.is_valid():
#             expense = form.save(commit=False)
#             expense.user = request.user
#             expense.save()
#             return redirect('expense_list')
#     else:
#         form = ExpenseForm()
#     return render(request, 'add_expense.html', {'form': form})

# @login_required
# def group_list(request):
#     groups = ExpenseGroup.objects.filter(user=request.user)
#     return render(request, 'group_list.html', {'groups': groups})
# from django.shortcuts import render, redirect, get_object_or_404
# from .models import ExpenseGroup, ExpenseLabel
# from .forms import LabelExpenseFormSet

# def setup_expense_step(request, group_id):
#     group = get_object_or_404(ExpenseGroup, id=group_id, user=request.user)
#     labels = ExpenseLabel.objects.filter(group=group, user=request.user)
#     formset = LabelExpenseFormSet(queryset=labels)

#     if request.method == 'POST':
#         formset = LabelExpenseFormSet(request.POST, queryset=labels)
#         if formset.is_valid():
#             formset.save()
#             # Redirect to next group or dashboard
#             next_group = ExpenseGroup.objects.filter(user=request.user, id__gt=group.id).order_by('id').first()
#             if next_group:
#                 return redirect('setup_expense_step', group_id=next_group.id)
#             else:
#                 return redirect('dashboard')

#     return render(request, 'setup_expense_step.html', {
#         'group': group,
#         'formset': formset
#     })
