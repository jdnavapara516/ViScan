from urllib import response
from django.http import JsonResponse
from django.shortcuts import render
from .anpr import extract_plate
from .models import Vehicle, Violation, UserProfile
from decimal import Decimal
from brts.settings import TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_PHONE
from .utils.sms import send_violation_sms



def home(request):
    return render(request, "core/home.html")






def detect_violation(request):
    if request.method == "GET":
        return render(request, "core/detect.html")

    # Allow either a direct file upload (POST) or a test/demo image path via ?img=...
    temp_rel_path = None
    
    if request.method == "POST" and "image" in request.FILES:
        image_file = request.FILES["image"]
        # Save image to temp folder in base directory
        import os
        import uuid
        from django.conf import settings
        
        # Ensure temp directory exists
        temp_dir = os.path.join(settings.MEDIA_ROOT)
        os.makedirs(temp_dir, exist_ok=True)
        
        # Save with unique filename to avoid conflicts
        filename = f"{uuid.uuid4().hex}_{image_file.name}"
        full_path = os.path.join(temp_dir, filename)
        
        # Write file to disk
        with open(full_path, 'wb') as f:
            for chunk in image_file.chunks():
                f.write(chunk)
        
        # Store relative path for database and display
        temp_rel_path = f"/media/{filename}"
        
        try:
            print("Processing uploaded image for ANPR:", full_path)
            plate_raw = extract_plate(full_path)
            print("Detected plate:", plate_raw)
        except Exception as e:
            print(f"ANPR error: {e}")
            return JsonResponse({"error": "Failed to process image"}, status=400)
    else:
        # fallback: allow ?img=/path/to/image for demo/testing (keeps older behavior)
        image_path = request.GET.get("img")
        if not image_path:
            return JsonResponse({"error": "Image file is required"}, status=400)
        try:
            plate_raw = extract_plate(image_path)
            print("Detected plate:", plate_raw)

           
            temp_rel_path = image_path
        except Exception as e:
            print(f"ANPR error: {e}")
            return JsonResponse({"error": "Failed to process image"}, status=400)

    if not plate_raw:
        return JsonResponse({"error": "Plate not found"}, status=400)

    # Normalize plate strings (remove spaces/dashes and uppercase) to match stored values
    def normalize_plate(p: str) -> str:
        return (p or "").upper().replace(" ", "").replace("-", "").strip()

    plate_norm = normalize_plate(plate_raw)

    # Try to find a matching vehicle by comparing normalized plate numbers
    matching_vehicle = None
    for v in Vehicle.objects.all():
        if normalize_plate(v.plate_number) == plate_norm:
            matching_vehicle = v
            break

    if not matching_vehicle:
        print("plate : ",plate_raw)
        return JsonResponse({"error": f"Vehicle not registered {plate_raw}"}, status=404)

    vehicle = matching_vehicle

    # Default violation amount in rupees (500.00 INR)
    amount = Decimal('500.00')

    # Create violation record
    violation = Violation.objects.create(
        vehicle=vehicle,
        image=temp_rel_path,
        amount=amount
    )

    # send_violation_sms(
    #     user_phone="9510571212" ,
    #     plate_number=plate_raw,
    #     amount=500,  
    # )


    # Try to deduct from owner's wallet automatically, safely
    try:
        # vehicle.user may not exist in some invalid records — guard for that
        if vehicle.user:
            from django.db import transaction

            profile, _ = UserProfile.objects.get_or_create(user=vehicle.user)

            # Only deduct if balance is sufficient
            profile.wallet_balance = profile.wallet_balance or Decimal('0.00')
            if profile.wallet_balance >= amount:
                with transaction.atomic():
                    profile.wallet_balance = profile.wallet_balance - amount
                    profile.save()
                    violation.status = "paid"
                    violation.save()
                return JsonResponse({"message": "Violation recorded and wallet debited", "plate": plate_raw})
            else:
                # insufficient funds — leave violation pending
                return JsonResponse({"message": "Violation recorded — insufficient wallet balance, payment pending", "plate": plate_raw}, status=200)

    except Exception as exc:
        # Don't crash — return a friendly JSON error and keep the violation recorded
        return JsonResponse({"error": "Error processing wallet update", "details": str(exc)}, status=500)

    return JsonResponse({"message": "Violation recorded", "plate": plate_raw})



#login view
from django.contrib.auth import authenticate, login
from django.shortcuts import redirect

def user_login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is None:
            return render(request, "core/login.html", {"error": "Invalid credentials"})

        # User authenticated → now check staff/admin
        user_profile = UserProfile.objects.get(user=user)

        if user_profile.is_staff:    # Admin user
            login(request, user)
            return redirect("admin_dashboard")   # use URL name

        # Normal user
        login(request, user)
        return redirect("user_dashboard")

    return render(request, "core/login.html")


#register view
from django.contrib.auth.models import User
from django.contrib.auth import login
from django.contrib.auth.models import User
from django.contrib.auth import login
from core.models import Vehicle, UserProfile    # adjust path if models are in another app

def user_register(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        email = request.POST.get("email")
        upi_id = request.POST.get("upi_id")
        mobile_number = request.POST.get("mobile_number")


        
        if User.objects.filter(username=username).exists():
            return render(request, "core/register.html", {"error": "Username already exists"})

       
        user = User.objects.create_user(username=username, password=password, email=email)

        UserProfile.objects.create(user=user, upi_id=upi_id, mobile_number=mobile_number, wallet_balance=0)

        login(request, user)

        return redirect("user_dashboard")  # Redirect to dashboard after registration

    return render(request, "core/register.html")



from django.contrib.auth import logout

def logout_view(request):
    logout(request)
    return redirect('login')







from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils import timezone

from .models import Vehicle, UserProfile,Violation
from django.contrib.auth.models import User

@login_required
def user_dashboard(request):
    user = request.user

    profile, _ = UserProfile.objects.get_or_create(user=user)

    vehicles = Vehicle.objects.filter(user=user).order_by('plate_number')

    violations = Violation.objects.filter(vehicle__user=user).order_by('-created')[:50]

    wallet_balance_rupees = profile.wallet_balance or Decimal('0.00')

    context = {
        'user_obj': user,
        'profile': profile,
        'vehicles': vehicles,
        'violations': violations,
        'wallet_balance_rupees': wallet_balance_rupees,
        'now': timezone.now(),
    }
    return render(request, 'core/user_dashboard.html', context)


def view_violation(request, violation_id):
    violation = get_object_or_404(Violation, id=violation_id)
    return render(request, "core/view_violation.html", {"violation": violation})

def pay_violation(request, violation_id):
    user = request.user
    violation = get_object_or_404(Violation, id=violation_id, vehicle__user=user)

    if violation.status == "paid":
        messages.info(request, "This violation has already been paid.")
        return redirect("user_dashboard")

    profile, _ = UserProfile.objects.get_or_create(user=user)

    if profile.wallet_balance is None or profile.wallet_balance < violation.amount:
        messages.error(request, "Insufficient wallet balance to pay this violation.")
        return redirect("user_dashboard")

    profile.wallet_balance -= violation.amount
    profile.save()

    violation.status = "paid"
    violation.save()

    messages.success(request, "Violation paid successfully.")
    return redirect("user_dashboard")

def add_vehicle(request):
    if request.method == "POST":
        plate_number = request.POST.get("plate_number")
        user = request.user

        if Vehicle.objects.filter(plate_number=plate_number).exists():
            return render(request, "core/add_vehicle.html", {"error": "Vehicle already registered"})

        Vehicle.objects.create(user=user, plate_number=plate_number)

        return redirect("user_dashboard")  # Redirect to dashboard after adding vehicle

    return render(request, "core/add_vehicle.html")


@login_required
def admin_add_vehicle(request):
    if not request.user.is_staff:
        messages.error(request, "Access denied — admin area for staff only.")
        return redirect('login')

    if request.method == 'POST':
        plate_number = request.POST.get('plate_number')
        owner_id = request.POST.get('owner_id')

        if not plate_number:
            return render(request, 'core/vehicle_form.html', {'error': 'Plate number is required', 'users': User.objects.all()})

        if Vehicle.objects.filter(plate_number=plate_number).exists():
            return render(request, 'core/vehicle_form.html', {'error': 'Plate already exists', 'users': User.objects.all()})

        owner = None
        if owner_id:
            owner = get_object_or_404(User, id=owner_id)

        Vehicle.objects.create(user=owner, plate_number=plate_number)
        messages.success(request, 'Vehicle created')
        return redirect('admin_dashboard')

    return render(request, 'core/vehicle_form.html', {'users': User.objects.all()})


@login_required
def admin_edit_vehicle(request, vehicle_id):
    if not request.user.is_staff:
        messages.error(request, "Access denied — admin area for staff only.")
        return redirect('login')

    vehicle = get_object_or_404(Vehicle, id=vehicle_id)

    if request.method == 'POST':
        plate_number = request.POST.get('plate_number')
        owner_id = request.POST.get('owner_id')

        if not plate_number:
            return render(request, 'core/vehicle_form.html', {'error': 'Plate number is required', 'vehicle': vehicle, 'users': User.objects.all()})

        if Vehicle.objects.filter(plate_number=plate_number).exclude(id=vehicle.id).exists():
            return render(request, 'core/vehicle_form.html', {'error': 'Plate already exists', 'vehicle': vehicle, 'users': User.objects.all()})

        vehicle.plate_number = plate_number
        if owner_id:
            vehicle.user = get_object_or_404(User, id=owner_id)

        vehicle.save()
        messages.success(request, 'Vehicle updated')
        return redirect('admin_dashboard')

    return render(request, 'core/vehicle_form.html', {'vehicle': vehicle, 'users': User.objects.all()})


@login_required
def admin_delete_vehicle(request, vehicle_id):
    if not request.user.is_staff:
        messages.error(request, "Access denied — admin area for staff only.")
        return redirect('login')

    vehicle = get_object_or_404(Vehicle, id=vehicle_id)

    if request.method == 'POST':
        vehicle.delete()
        messages.success(request, 'Vehicle deleted')
        return redirect('admin_dashboard')

    # Build a safe, display-friendly summary to show in the template
    owner_label = vehicle.user.username if vehicle.user else 'Unassigned'
    summary = f"Plate: {vehicle.plate_number} — Owner: {owner_label}"

    return render(request, 'core/confirm_delete.html', {'obj': vehicle, 'type': 'Vehicle', 'summary': summary})


@login_required
def admin_dashboard(request):
    # restrict access to staff users only
    if not request.user.is_staff:
        messages.error(request, "Access denied — admin area for staff only.")
        return redirect('login')

    users = User.objects.all().order_by('-date_joined')
    vehicles = Vehicle.objects.all().order_by('plate_number')
    profiles = UserProfile.objects.select_related('user').all().order_by('-id')
    violations = Violation.objects.select_related('vehicle').all().order_by('-created')[:500]

    context = {
        'users': users,
        'vehicles': vehicles,
        'profiles': profiles,
        'violations': violations,
    }

    return render(request, 'core/admin_dashboard.html', context)




















@login_required
def add_money(request):
    if request.method == "POST":
        # amount is submitted in rupees
        amount_rupees = request.POST.get("amount")
        try:
            amt = Decimal(str(amount_rupees))
        except Exception:
            return render(request, "core/add_money.html", {"error": "Invalid amount"})

        user = request.user
        profile = UserProfile.objects.get(user=user)

        profile.wallet_balance = (profile.wallet_balance or Decimal('0.00')) + amt
        profile.save()
        return redirect("user_dashboard")

    return render(request, "core/add_money.html")


@login_required
def payment_verify(request):
   pass