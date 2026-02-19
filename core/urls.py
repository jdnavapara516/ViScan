from django.urls import path
from .views import (
    detect_violation, user_dashboard, user_login, user_register,
    logout_view, view_violation, add_vehicle, admin_dashboard,
    admin_add_vehicle, admin_edit_vehicle, admin_delete_vehicle,
    add_money, pay_violation
)

urlpatterns = [
    
    path("detect/", detect_violation, name='detect_violation'),
    path("login/", user_login, name='login'),
    path("register/", user_register, name='register'),
    path("logout/", logout_view, name='logout'),
    path("user_dashboard/", user_dashboard, name="user_dashboard"),
    path("pay_violation/<int:violation_id>/", pay_violation, name="pay_violation"),
    path("admin_dashboard/", admin_dashboard, name='admin_dashboard'),
    # Admin vehicle management (staff only)
    path('vehicle/add/', admin_add_vehicle, name='admin_add_vehicle'),
    path('vehicle/<int:vehicle_id>/edit/', admin_edit_vehicle, name='admin_edit_vehicle'),
    path('vehicle/<int:vehicle_id>/delete/', admin_delete_vehicle, name='admin_delete_vehicle'),
    path('add_vehicle/', add_vehicle, name='add_vehicle'),
    path('add_money/', add_money, name='add_money'),
    # alias for earlier templates that may use 'dashboard'
    path('dashboard/', user_dashboard, name='dashboard'),
    path("view_violation/<int:violation_id>/", view_violation, name='view_violation'),

]
