from django.db import models
from django.contrib.auth.models import AbstractUser
from decimal import Decimal, ROUND_HALF_UP
from django.db.models import Sum

# Create your models here.

def money(value):
    return Decimal(value).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)


class User(AbstractUser):
    email = models.EmailField(unique=True)
    profile_image = models.ImageField(upload_to="users/", blank=True, null=True)

    REQUIRED_FIELDS = ['email']
    

    def __str__(self):
        return self.username
    
class Participant(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    group = models.ForeignKey("Group", on_delete=models.CASCADE, related_name="participantships")
    is_admin = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username} in {self.group.id}"

class Group(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    participants = models.ManyToManyField(User, through=Participant)

    def balances(self):

        bal = {u: Decimal('0.00') for u in self.participants.all()}

        for expense in self.expenses.all().select_related('payer'):
            total = money(expense.amount)
            payer = expense.payer

            bal[payer] += total

            for share in expense.shares.all().select_related('user'):
                owed = money(share.amount)
                bal[share.user] -= owed

        bal = {u: money(v) for u, v in bal.items()}

        for p in self.payments.all():
            if p.from_user not in bal:
                bal[p.from_user] = money(0)
            if p.to_user not in bal:
                bal[p.to_user] = money(0)
            bal[p.from_user] = money(bal[p.from_user] + money(p.amount))
            bal[p.to_user] = money(bal[p.to_user] - money(p.amount))

        return bal

    def settlement(self):
        balances = self.balances()

        creditors = []
        debtors = []
        for user, amt in balances.items():
            if amt > 0:
                creditors.append([user, amt])  # using lists to mutate amounts
            elif amt < 0:
                debtors.append([user, -amt])  # store positive debt amount

        creditors.sort(key=lambda x: x[1], reverse=True)
        debtors.sort(key=lambda x: x[1], reverse=True)

        settlements = []
        i = j = 0
        while i < len(debtors) and j < len(creditors):
            debtor_user, debt_amt = debtors[i]
            creditor_user, cred_amt = creditors[j]
            pay = min(debt_amt, cred_amt)
            pay = money(pay)

            if pay > 0:
                settlements.append((debtor_user, creditor_user, pay))
                debtors[i][1] = money(debtors[i][1] - pay)
                creditors[j][1] = money(creditors[j][1] - pay)

            if debtors[i][1] == 0:
                i += 1
            if creditors[j][1] == 0:
                j += 1

        return settlements


    def __str__(self):
        return self.name
    
class Expense(models.Model):
    payer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='expenses')
    title = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='expenses')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title or 'Expense'}: {self.amount} by {self.payer}"

    def add_equal_shares(self):
        participants = list(self.group.participants.all())
        if not participants:
            return

        per_person = (money(self.amount) / len(participants)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        total_assigned = per_person * len(participants)
        remainder = money(self.amount) - total_assigned

        self.shares.all().delete()

        for user in participants:
            share_amt = per_person
            if remainder > 0 and user == self.payer:
                share_amt = money(share_amt + remainder)
            ExpenseShare.objects.create(expense=self, user=user, amount=share_amt)

    def total_shares(self):
        s = self.shares.aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
        return money(s)


class ExpenseShare(models.Model):
    expense = models.ForeignKey(Expense, related_name='shares', on_delete=models.CASCADE)
    user = models.ForeignKey(User, related_name='expense_shares', on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        unique_together = ('expense', 'user')

    def __str__(self):
        return f"{self.user} owes {self.amount} for {self.expense}"


class Payment(models.Model):
    group = models.ForeignKey(Group, related_name='payments', on_delete=models.CASCADE)
    from_user = models.ForeignKey(User, related_name='payments_sent', on_delete=models.CASCADE)
    to_user = models.ForeignKey(User, related_name='payments_received', on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.from_user} → {self.to_user}: {self.amount}"