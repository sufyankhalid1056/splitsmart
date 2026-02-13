from django.contrib import admin
from .models import User, Group, Participant, Expense, ExpenseShare, Payment

# Register your models here.
admin.site.register(User)
admin.site.register(Group)
admin.site.register(Participant)
admin.site.register(Expense)
admin.site.register(ExpenseShare)
admin.site.register(Payment)