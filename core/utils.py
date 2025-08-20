from .models import ExpenseGroup, ExpenseLabel

def create_default_categories(user):
    # Define your default structure
    defaults =     {

'Annual Expenses': [('Buying a Phone', 2000), ('Buying a Laptop', 6000), ('Vacation', 5000), ('Home Renovation', 7000), ('Car Insurance', 4000),  ('Medical Expenses', 4000),],
        
'Monthly Expenses': [('Rent', 3000), ('Pocket Money', 1000), ('Loan', 1500), ('School Fees', 2000), ('Clothes', 1500), ('Savings', 2000), ("Children's Savings", 1000), ('Honoring Parents', 500), ('Telephone', 300), ('Electricity', 200), ('Water', 100), ('Internet', 300), ('Savings', 2000)],

'librairie':[('Books', 300),  ('Notebooks', 150), ('Pens', 50)],

'Daily Expenses':[('Transportation', 200) , ('Bread', 150),  ('Gasoline', 500),('Vegetables', 500), ('Fruits', 300), ('Meat', 600), ('Fish', 500), ('Chicken', 700),  ('Charity', 200), ('Dinner Out', 300), ('Lunch Out', 200)],

'Groceries': [('Flour', 500), ('Rice', 400), ('Pasta', 300), ('Sugar', 200), ('Salt', 100), ('Oil', 300), ('Spices', 200)],

'Emergency': [('Emergency Fund', 5000), ('Unexpected Repairs', 2000), ('Medical Emergencies', 3000), ('Car Repairs', 1500), ('Home Repairs', 2500)],

}
    for group_name, labels in defaults.items():
        group = ExpenseGroup.objects.create(name=group_name, user=user)
        for label_name, expected in labels:
            ExpenseLabel.objects.create(
                name=label_name,
                expected_monthly=expected,
                group=group,
                user=user
            )


