from django.db import models
from django.contrib.auth.models import User
from decimal import Decimal


class Vehicle(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="vehicles")
    plate_number = models.CharField(max_length=20, unique=True)

    def __str__(self):
        return f"{self.plate_number}"


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    upi_id = models.CharField(max_length=100, blank=True, null=True)
    wallet_balance = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    is_staff = models.BooleanField(default=False)
    mobile_number = models.CharField(max_length=15, blank=True, null=True)

    def wallet_rupees(self):
        # kept for compatibility with templates — returns rupees as Decimal
        return self.wallet_balance

    def __str__(self):
        return f"{self.user.username} - Balance: ₹{self.wallet_rupees()}"


class Violation(models.Model):
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE)
    image = models.CharField(max_length=300)
    # Store violation amount in rupees
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, default='pending')
    created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Violation {self.id} - {self.status}"