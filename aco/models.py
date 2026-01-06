from django.contrib.auth.models import User
from django.db import models
from decimal import Decimal


class Registration(models.Model):
    password = models.CharField(max_length = 200, null = True)
    user_role = models.CharField(max_length = 200, null = True)
    user = models.OneToOneField(User,on_delete = models.CASCADE, null = True)


class Branches(models.Model):
    branch_name = models.CharField(max_length = 200, null = True)
    place = models.CharField(max_length=200, null=True)
    branch_address = models.TextField(max_length = 600, null = True)
    pin_number = models.CharField(max_length=200, null=True)
    phone = models.CharField(max_length=200, null=True)
    logo = models.FileField(null=True)
    gstin = models.CharField(max_length=200, null=True)
    cin = models.CharField(max_length=200, null=True)


class Staff_branch(models.Model):
    staff = models.ForeignKey(Registration, on_delete=models.CASCADE, null=True, related_name='staff_to_registration')
    staff_brch = models.ForeignKey(Branches, on_delete=models.CASCADE, null=True, related_name='staff_to_branch')


class Account_type(models.Model):
    account_type = models.CharField(max_length=20, null = True)


class Account(models.Model):
    name = models.CharField(max_length=100, null = True)
    balance = models.DecimalField(max_digits=15, decimal_places=2, default=0, null = True)
    acount_type = models.ForeignKey(Account_type, on_delete=models.CASCADE, null=True, related_name='account_to_ac_type')
    acount_brch = models.ForeignKey(Branches, on_delete=models.CASCADE, null=True, related_name='account_to_branch')

    def __str__(self):
        return f"{self.name} ({self.acount_type})"


class Transaction(models.Model):
    date = models.DateField(auto_now_add=True)
    description = models.CharField(max_length=255, null=True, blank=True)
    amount = models.DecimalField(max_digits=15, decimal_places=2, null=True)
    account = models.ForeignKey(Account, on_delete=models.CASCADE, null=True, related_name="transactions")
    transaction_type = models.CharField(
        max_length=10,
        choices=[('debit', 'Debit (Money In)'), ('credit', 'Credit (Money Out)')],
        null=True
    )

    def __str__(self):
        return f"{self.date} | {self.description or 'Transaction'}"

    # ✅ Remove balance auto-adjust here
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)


