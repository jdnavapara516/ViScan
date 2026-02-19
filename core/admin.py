from django.contrib import admin
from .models import  Vehicle, Violation,UserProfile

# Register your models here.

admin.site.register(Vehicle)
admin.site.register(Violation) 
admin.site.register(UserProfile)