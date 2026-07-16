from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from .models import CustomUser


from materials.models import SupplierRating, MaterialReview

def landing_page(request):

    supplier_feedbacks = SupplierRating.objects.select_related(
        'customer',
        'supplier'
    ).order_by('-created_at')[:6]

    material_reviews = MaterialReview.objects.select_related(
        'customer',
        'material'
    ).order_by('-created_at')[:6]

    return render(
        request,
        'landing.html',
        {

            'supplier_feedbacks':supplier_feedbacks,

            'material_reviews':material_reviews

        }
    )

def register_customer(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        username = request.POST.get('username')
        password = request.POST.get('password')
        address = request.POST.get('address')
        phone = request.POST.get('phone')

        user = CustomUser.objects.create_user(
            username=username,
            password=password,
            user_type='customer',
            name=name,
            address=address,
            phone=phone
        )
        return redirect('login')

    return render(request, 'register_customer.html')


def register_supplier(request):
    if request.method == 'POST':
        user = CustomUser.objects.create_user(
            username=request.POST.get('username'),
            password=request.POST.get('password'),
            user_type='supplier',
            company_name=request.POST.get('company_name'),
            address=request.POST.get('address'),
            phone=request.POST.get('phone'),
            location=request.POST.get('location'),
            email=request.POST.get('email'),
            is_approved=False   # 🔥 important
        )

        return render(request, 'pending.html')

    return render(request, 'register_supplier.html')


def login_view(request):
    if request.method == 'POST':
        user = authenticate(
            request,
            username=request.POST.get('username'),
            password=request.POST.get('password')
        )

        if user:
            # 🔥 CHECK APPROVAL
            if user.user_type == 'supplier' and not user.is_approved:
                return render(request, 'login.html', {
                    'error': 'Your account is not approved yet'
                })

            login(request, user)

            if user.is_superuser:
                return redirect('admin_home')
            elif user.user_type == 'customer':
                return redirect('customer_home')
            elif user.user_type == 'supplier':
                return redirect('supplier_home')

    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


from django.contrib.auth.decorators import login_required

# CUSTOMER DASHBOARD
@login_required
def customer_home(request):
    if request.user.user_type != 'customer':
        return redirect('login')
    return render(request, 'customer_home.html')


# SUPPLIER DASHBOARD
@login_required
def supplier_home(request):
    if request.user.user_type != 'supplier':
        return redirect('login')
    return render(request, 'supplier_home.html')


# ADMIN DASHBOARD
from materials.models import Material, Order
from django.contrib.auth import get_user_model

User = get_user_model()

@login_required
def admin_home(request):
    if not request.user.is_superuser:
        return redirect('login')

    total_users = User.objects.count()
    total_suppliers = User.objects.filter(user_type='supplier').count()
    total_materials = Material.objects.count()
    total_orders = Order.objects.count()

    # Order status counts
    pending = Order.objects.filter(status="Pending").count()
    accepted = Order.objects.filter(status="Accepted").count()
    rejected = Order.objects.filter(status="Rejected").count()

    return render(request, 'admin_home.html', {
        'total_users': total_users,
        'total_suppliers': total_suppliers,
        'total_materials': total_materials,
        'total_orders': total_orders,
        'pending': pending,
        'accepted': accepted,
        'rejected': rejected
    })

# from django.contrib.auth.decorators import login_required
# from .models import CustomUser

@login_required
def supplier_approvals(request):
    if not request.user.is_superuser:
        return redirect('login')

    suppliers = CustomUser.objects.filter(user_type='supplier', is_approved=False)
    return render(request, 'supplier_approvals.html', {'suppliers': suppliers})


@login_required
def approve_supplier(request, id):
    if not request.user.is_superuser:
        return redirect('login')

    user = CustomUser.objects.get(id=id)
    user.is_approved = True
    user.save()
    return redirect('supplier_approvals')


@login_required
def reject_supplier(request, id):
    if not request.user.is_superuser:
        return redirect('login')

    user = CustomUser.objects.get(id=id)
    user.delete()
    return redirect('supplier_approvals')

import random
from django.contrib import messages
from .models import CustomUser

def forgot_password(request):

    if request.method == "POST":

        username = request.POST.get("username")

        try:
            user = CustomUser.objects.get(username=username)

            otp = random.randint(100000, 999999)

            # Store in session
            request.session['reset_otp'] = str(otp)
            request.session['reset_user'] = user.id

            print("\n")
            print("================================")
            print(f"OTP FOR {username} : {otp}")
            print("================================")
            print("\n")

            return redirect('verify_otp')

        except CustomUser.DoesNotExist:

            messages.error(request, "Username not found")

    return render(request, "forgot_password.html")

def verify_otp(request):

    if request.method == "POST":

        entered_otp = request.POST.get("otp")
        actual_otp = request.session.get("reset_otp")

        if entered_otp == actual_otp:

            return redirect('reset_password')

        else:
            return render(request, "verify_otp.html", {
                "error": "Invalid OTP"
            })

    return render(request, "verify_otp.html")


def reset_password(request):

    if request.method == "POST":

        password = request.POST.get("password")

        user_id = request.session.get("reset_user")

        user = CustomUser.objects.get(id=user_id)

        user.set_password(password)
        user.save()

        request.session.flush()

        return redirect('login')

    return render(request, "reset_password.html")