from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import Sum, Count, Q
from django.utils import timezone
from django.http import JsonResponse, HttpResponse
from django.template.loader import render_to_string
from datetime import datetime, timedelta
from django.core.paginator import Paginator
import csv
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch

from .models import *
from .forms import *

# ==================== HOME PAGE ====================

def home(request):
    """Home page - accessible to everyone"""
    context = {
        'user_authenticated': request.user.is_authenticated
    }
    return render(request, 'stitch_style/index.html', context)


# ==================== CUSTOMER AUTHENTICATION ====================

def customer_login(request):
    """Customer login view"""
    if request.user.is_authenticated:
        try:
            if Customer.objects.filter(user=request.user).exists():
                return redirect('customer_dashboard')
            elif Tailor.objects.filter(user=request.user).exists():
                return redirect('tailor_dashboard')
            else:
                logout(request)
        except:
            logout(request)
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            try:
                customer = Customer.objects.get(user=user)
                login(request, user)
                messages.success(request, f'Welcome back, {customer.name}!')
                return redirect('customer_dashboard')
            except Customer.DoesNotExist:
                messages.error(request, 'This account is not registered as a customer.')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'stitch_style/auth/customer_login.html')


def customer_register(request):
    """Customer registration view"""
    if request.method == 'POST':
        form = CustomerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            customer = Customer.objects.create(
                user=user,
                name=form.cleaned_data['name'],
                phone=form.cleaned_data['phone'],
                email=form.cleaned_data['email'],
                address=form.cleaned_data['address'],
                gender=form.cleaned_data['gender']
            )
            messages.success(request, 'Registration successful! Please login.')
            return redirect('customer_login')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = CustomerRegistrationForm()
    
    return render(request, 'stitch_style/auth/customer_register.html', {'form': form})


@login_required
def customer_dashboard(request):
    """Customer dashboard"""
    try:
        customer = Customer.objects.get(user=request.user)
    except Customer.DoesNotExist:
        messages.error(request, 'Customer profile not found.')
        logout(request)
        return redirect('customer_login')
    
    orders = Order.objects.filter(customer=customer).order_by('-created_at')
    measurements = Measurement.objects.filter(customer=customer).order_by('-date_taken')
    notifications = Notification.objects.filter(customer=customer).order_by('-created_at')[:5]
    
    # Calculate statistics
    total_orders = orders.count()
    pending_orders = orders.filter(status='PENDING').count()
    completed_orders = orders.filter(status='DELIVERED').count()
    
    # Add status colors for orders
    for order in orders:
        if order.status == 'PENDING':
            order.status_color = 'warning'
        elif order.status == 'DELIVERED':
            order.status_color = 'success'
        elif order.status == 'CANCELLED':
            order.status_color = 'danger'
        else:
            order.status_color = 'info'
    
    # Get active orders (not delivered or cancelled)
    active_orders = orders.exclude(status__in=['DELIVERED', 'CANCELLED'])[:3]
    
    # Get last measurement date
    last_measurement = measurements.first()
    last_measurement_date = last_measurement.date_taken.strftime('%d %b %Y') if last_measurement else None
    
    context = {
        'customer': customer,
        'orders': orders,
        'measurements': measurements,
        'notifications': notifications,
        'order_count': total_orders,
        'pending_orders': pending_orders,
        'completed_orders': completed_orders,
        'recent_orders': orders[:5],
        'last_measurement_date': last_measurement_date,
        'active_orders': active_orders,
        'processing_count': orders.filter(status__in=['MEASUREMENT', 'CUTTING', 'STITCHING', 'QUALITY']).count(),
        'delivered_count': orders.filter(status='DELIVERED').count(),
    }
    
    return render(request, 'stitch_style/customer/dashboard.html', context)


@login_required
def customer_orders(request):
    """View customer's orders"""
    try:
        customer = Customer.objects.get(user=request.user)
    except Customer.DoesNotExist:
        messages.error(request, 'Customer profile not found.')
        return redirect('customer_login')
    
    orders = Order.objects.filter(customer=customer).order_by('-created_at')
    
    # Add status colors
    for order in orders:
        if order.status == 'PENDING':
            order.status_color = 'warning'
        elif order.status == 'DELIVERED':
            order.status_color = 'success'
        elif order.status == 'CANCELLED':
            order.status_color = 'danger'
        else:
            order.status_color = 'info'
    
    context = {
        'orders': orders,
        'pending_count': orders.filter(status='PENDING').count(),
        'processing_count': orders.filter(status__in=['MEASUREMENT', 'CUTTING', 'STITCHING', 'QUALITY']).count(),
        'completed_count': orders.filter(status='COMPLETED').count(),
        'delivered_count': orders.filter(status='DELIVERED').count(),
    }
    return render(request, 'stitch_style/customer/orders.html', context)


@login_required
def customer_order_detail(request, pk):
    """View single order details"""
    try:
        customer = Customer.objects.get(user=request.user)
    except Customer.DoesNotExist:
        messages.error(request, 'Customer profile not found.')
        return redirect('customer_login')
    
    order = get_object_or_404(Order, pk=pk, customer=customer)
    payments = order.payments.all()
    
    # Add status color
    if order.status == 'PENDING':
        order.status_color = 'warning'
    elif order.status == 'DELIVERED':
        order.status_color = 'success'
    elif order.status == 'CANCELLED':
        order.status_color = 'danger'
    else:
        order.status_color = 'info'
    
    context = {
        'order': order,
        'payments': payments,
    }
    return render(request, 'stitch_style/customer/order_detail.html', context)


@login_required
def customer_view_measurements(request):
    """Customer view their measurements (view only)"""
    try:
        customer = Customer.objects.get(user=request.user)
    except Customer.DoesNotExist:
        messages.error(request, 'Customer profile not found.')
        return redirect('customer_login')
    
    measurements = Measurement.objects.filter(customer=customer).order_by('-date_taken')
    context = {'measurements': measurements}
    return render(request, 'stitch_style/customer/view_measurements.html', context)


@login_required
def customer_view_measurement_detail(request, pk):
    """Customer view single measurement details"""
    try:
        customer = Customer.objects.get(user=request.user)
    except Customer.DoesNotExist:
        messages.error(request, 'Customer profile not found.')
        return redirect('customer_login')
    
    measurement = get_object_or_404(Measurement, pk=pk, customer=customer)
    related_orders = Order.objects.filter(measurement=measurement)
    
    context = {
        'measurement': measurement,
        'related_orders': related_orders,
    }
    return render(request, 'stitch_style/customer/view_measurement_detail.html', context)


@login_required
def customer_view_tailor(request, pk):
    """Customer view tailor details"""
    try:
        customer = Customer.objects.get(user=request.user)
    except Customer.DoesNotExist:
        messages.error(request, 'Customer profile not found.')
        return redirect('customer_login')
    
    tailor = get_object_or_404(Tailor, pk=pk, is_active=True)
    
    # Get recent orders by this tailor for this customer
    recent_orders = Order.objects.filter(tailor=tailor, customer=customer).order_by('-created_at')[:5]
    
    context = {
        'tailor': tailor,
        'recent_orders': recent_orders,
    }
    return render(request, 'stitch_style/customer/view_tailor.html', context)


@login_required
def customer_profile_update(request):
    """Update customer profile"""
    if request.method == 'POST':
        try:
            customer = Customer.objects.get(user=request.user)
            customer.name = request.POST.get('name')
            customer.phone = request.POST.get('phone')
            customer.email = request.POST.get('email')
            customer.address = request.POST.get('address')
            customer.save()
            messages.success(request, 'Profile updated successfully!')
        except Customer.DoesNotExist:
            messages.error(request, 'Customer profile not found.')
    
    return redirect('customer_dashboard')


# ==================== TAILOR AUTHENTICATION ====================

def tailor_login(request):
    """Tailor login view"""
    if request.user.is_authenticated:
        try:
            if Tailor.objects.filter(user=request.user).exists():
                return redirect('tailor_dashboard')
            elif Customer.objects.filter(user=request.user).exists():
                return redirect('customer_dashboard')
            else:
                logout(request)
        except:
            logout(request)
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            try:
                tailor = Tailor.objects.get(user=user)
                if tailor.is_active:
                    login(request, user)
                    messages.success(request, f'Welcome back, {tailor.name}!')
                    return redirect('tailor_dashboard')
                else:
                    messages.error(request, 'Your account is inactive. Please contact admin.')
            except Tailor.DoesNotExist:
                messages.error(request, 'This account is not registered as a tailor.')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'stitch_style/auth/tailor_login.html')


def tailor_register(request):
    """Tailor registration view"""
    if request.method == 'POST':
        form = TailorRegistrationForm(request.POST)
        if form.is_valid():
            # Create user
            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password1'],
                email=form.cleaned_data['email'],
                first_name=form.cleaned_data['name'].split()[0] if form.cleaned_data['name'] else '',
                last_name=' '.join(form.cleaned_data['name'].split()[1:]) if len(form.cleaned_data['name'].split()) > 1 else ''
            )
            user.is_active = False  # Require admin approval
            user.save()
            
            # Create tailor profile
            tailor = Tailor.objects.create(
                user=user,
                name=form.cleaned_data['name'],
                phone=form.cleaned_data['phone'],
                email=form.cleaned_data['email'],
                address=form.cleaned_data['address'],
                specialization=form.cleaned_data['specialization'],
                salary=form.cleaned_data['salary'],
                joining_date=timezone.now().date(),
                is_active=False  # Require admin approval
            )
            
            messages.success(request, 'Registration successful! Your account is pending admin approval. You will be notified once approved.')
            return redirect('tailor_login')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = TailorRegistrationForm()
    
    return render(request, 'stitch_style/auth/tailor_register.html', {'form': form})


@login_required
def tailor_dashboard(request):
    """Tailor dashboard"""
    try:
        tailor = Tailor.objects.get(user=request.user)
    except Tailor.DoesNotExist:
        messages.error(request, 'Tailor profile not found.')
        logout(request)
        return redirect('tailor_login')
    
    if not tailor.is_active:
        logout(request)
        messages.error(request, 'Your account is inactive.')
        return redirect('tailor_login')
    
    orders = Order.objects.filter(tailor=tailor).order_by('-created_at')
    measurements = Measurement.objects.filter(tailor=tailor).order_by('-date_taken')
    notifications = Notification.objects.filter(tailor=tailor).order_by('-created_at')[:5]
    
    # Add status colors
    for order in orders:
        if order.status == 'PENDING':
            order.status_color = 'warning'
        elif order.status == 'DELIVERED':
            order.status_color = 'success'
        elif order.status == 'CANCELLED':
            order.status_color = 'danger'
        else:
            order.status_color = 'info'
    
    # Calculate statistics
    total_orders = orders.count()
    pending_orders = orders.filter(status='PENDING').count()
    in_progress = orders.filter(status__in=['MEASUREMENT', 'CUTTING', 'STITCHING', 'QUALITY']).count()
    completed = orders.filter(status='DELIVERED').count()
    completed_today = orders.filter(status='DELIVERED', updated_at__date=timezone.now().date()).count()
    
    # Upcoming deliveries (next 7 days)
    upcoming_deliveries = orders.filter(
        delivery_date__gte=timezone.now().date(),
        delivery_date__lte=timezone.now().date() + timedelta(days=7),
        status__in=['PENDING', 'MEASUREMENT', 'CUTTING', 'STITCHING', 'QUALITY']
    )[:4]
    
    # Fabric statistics
    total_fabrics_used = measurements.exclude(fabric_type__isnull=True).count()
    unique_fabrics = measurements.exclude(fabric_type__isnull=True).values('fabric_type').distinct().count()
    
    # Most used fabric
    most_used_fabric = measurements.exclude(fabric_type__isnull=True).values('fabric_type').annotate(
        count=Count('fabric_type')
    ).order_by('-count').first()
    
    if most_used_fabric:
        fabric_id = most_used_fabric['fabric_type']
        try:
            fabric_obj = FabricType.objects.get(id=fabric_id)
            most_used_fabric_name = fabric_obj.get_name_display()
        except:
            most_used_fabric_name = "Unknown"
    else:
        most_used_fabric_name = "None"
    
    context = {
        'tailor': tailor,
        'orders': orders,
        'measurements': measurements,
        'notifications': notifications,
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'in_progress': in_progress,
        'completed': completed,
        'completed_today': completed_today,
        'recent_orders': orders[:5],
        'recent_measurements': measurements[:5],
        'upcoming_deliveries': upcoming_deliveries,
        'total_fabrics_used': total_fabrics_used,
        'unique_fabrics': unique_fabrics,
        'most_used_fabric': most_used_fabric_name,
    }
    
    return render(request, 'stitch_style/tailor/dashboard.html', context)


@login_required
def tailor_orders(request):
    """List all orders assigned to the tailor"""
    try:
        tailor = Tailor.objects.get(user=request.user)
    except Tailor.DoesNotExist:
        messages.error(request, 'Tailor profile not found.')
        return redirect('tailor_login')
    
    orders = Order.objects.filter(tailor=tailor).order_by('-created_at')
    
    # Add status colors
    for order in orders:
        if order.status == 'PENDING':
            order.status_color = 'warning'
        elif order.status == 'DELIVERED':
            order.status_color = 'success'
        elif order.status == 'CANCELLED':
            order.status_color = 'danger'
        else:
            order.status_color = 'info'
    
    # Apply filters
    status = request.GET.get('status')
    priority = request.GET.get('priority')
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    if status:
        orders = orders.filter(status=status)
    if priority:
        orders = orders.filter(priority=priority)
    if start_date and end_date:
        orders = orders.filter(created_at__date__range=[start_date, end_date])
    
    context = {
        'orders': orders,
        'tailor': tailor,
    }
    return render(request, 'stitch_style/tailor/orders.html', context)


@login_required
def tailor_measurements(request):
    """List all measurements taken by the tailor"""
    try:
        tailor = Tailor.objects.get(user=request.user)
    except Tailor.DoesNotExist:
        messages.error(request, 'Tailor profile not found.')
        return redirect('tailor_login')
    
    measurements = Measurement.objects.filter(tailor=tailor).order_by('-date_taken')
    
    # Pagination
    paginator = Paginator(measurements, 12)
    page = request.GET.get('page')
    measurements = paginator.get_page(page)
    
    context = {
        'measurements': measurements,
        'tailor': tailor,
    }
    return render(request, 'stitch_style/tailor/measurements.html', context)


@login_required
def tailor_measurement_detail(request, pk):
    """View measurement details"""
    try:
        tailor = Tailor.objects.get(user=request.user)
    except Tailor.DoesNotExist:
        messages.error(request, 'Tailor profile not found.')
        return redirect('tailor_login')
    
    measurement = get_object_or_404(Measurement, pk=pk)
    
    if measurement.tailor != tailor and not request.user.is_superuser:
        messages.error(request, 'You do not have permission to view this measurement.')
        return redirect('tailor_dashboard')
    
    previous_measurements = Measurement.objects.filter(
        customer=measurement.customer
    ).exclude(pk=pk).order_by('-date_taken')[:5]
    
    context = {
        'measurement': measurement,
        'previous_measurements': previous_measurements,
    }
    return render(request, 'stitch_style/tailor/measurement_detail.html', context)


@login_required
def tailor_measurement_edit(request, pk):
    """Edit a measurement"""
    try:
        tailor = Tailor.objects.get(user=request.user)
    except Tailor.DoesNotExist:
        messages.error(request, 'Tailor profile not found.')
        return redirect('tailor_login')
    
    measurement = get_object_or_404(Measurement, pk=pk, tailor=tailor)
    
    if request.method == 'POST':
        form = MeasurementForm(request.POST, instance=measurement)
        if form.is_valid():
            form.save()
            messages.success(request, 'Measurement updated successfully!')
            return redirect('measurement_detail', pk=measurement.pk)
    else:
        form = MeasurementForm(instance=measurement)
    
    context = {
        'form': form,
        'measurement': measurement,
        'customer': measurement.customer,
    }
    return render(request, 'stitch_style/tailor/edit_measurement.html', context)


@login_required
def tailor_measurement_delete(request, pk):
    """Delete a measurement"""
    if request.method == 'POST':
        try:
            tailor = Tailor.objects.get(user=request.user)
        except Tailor.DoesNotExist:
            messages.error(request, 'Tailor profile not found.')
            return redirect('tailor_login')
        
        measurement = get_object_or_404(Measurement, pk=pk, tailor=tailor)
        customer_name = measurement.customer.name
        measurement.delete()
        messages.success(request, f'Measurement for {customer_name} deleted successfully.')
    
    return redirect('tailor_measurements')


@login_required
def tailor_measurement_add(request, customer_id):
    """Add a new measurement for a customer"""
    try:
        tailor = Tailor.objects.get(user=request.user)
    except Tailor.DoesNotExist:
        messages.error(request, 'Tailor profile not found.')
        return redirect('tailor_login')
    
    customer = get_object_or_404(Customer, pk=customer_id)
    
    if request.method == 'POST':
        form = MeasurementForm(request.POST)
        if form.is_valid():
            measurement = form.save(commit=False)
            measurement.customer = customer
            measurement.tailor = tailor
            measurement.save()
            
            # Link to order if specified
            order_id = request.POST.get('order')
            if order_id:
                try:
                    order = Order.objects.get(pk=order_id)
                    order.measurement = measurement
                    order.save()
                except Order.DoesNotExist:
                    pass
            
            messages.success(request, f'Measurements added for {customer.name}')
            return redirect('measurement_detail', pk=measurement.pk)
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = MeasurementForm()
    
    # Get dress categories and fabric types
    dress_categories = DressCategory.objects.filter(is_active=True)
    fabric_types = FabricType.objects.filter(is_active=True)
    
    # Get previous measurements for this customer
    previous_measurements = Measurement.objects.filter(customer=customer).order_by('-date_taken')
    previous_count = previous_measurements.count()
    previous_measurement = previous_measurements.first()
    
    # Get customer's orders
    customer_orders = Order.objects.filter(customer=customer).order_by('-created_at')
    
    context = {
        'form': form,
        'customer': customer,
        'dress_categories': dress_categories,
        'fabric_types': fabric_types,
        'previous_measurements': previous_measurements,
        'previous_count': previous_count,
        'previous_measurement': previous_measurement,
        'customer_orders': customer_orders,
        'title': 'Add Measurements',
    }
    
    return render(request, 'stitch_style/measurement/form.html', context)


@login_required
def tailor_schedule(request, pk):
    """View tailor's schedule"""
    tailor = get_object_or_404(Tailor, pk=pk)
    orders = tailor.orders.filter(status__in=['PENDING', 'MEASUREMENT', 'CUTTING', 'STITCHING', 'QUALITY']).order_by('delivery_date')
    html = render_to_string('stitch_style/tailor/schedule.html', {'tailor': tailor, 'orders': orders})
    return HttpResponse(html)


# ==================== LOGOUT ====================

def logout_view(request):
    """Logout user"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('home')


# ==================== ADMIN/STAFF VIEWS ====================

def login_view(request):
    """Admin/Staff login view"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'stitch_style/login.html')


@login_required
def dashboard(request):
    """Admin dashboard"""
    today = timezone.now().date()
    
    total_customers = Customer.objects.count()
    total_tailors = Tailor.objects.filter(is_active=True).count()
    pending_tailors = Tailor.objects.filter(is_active=False).count()
    
    pending_orders = Order.objects.filter(status='PENDING').count()
    processing_orders = Order.objects.filter(status__in=['MEASUREMENT', 'CUTTING', 'STITCHING', 'QUALITY']).count()
    completed_orders = Order.objects.filter(status='COMPLETED').count()
    delivered_orders = Order.objects.filter(status='DELIVERED').count()
    
    today_revenue = Payment.objects.filter(payment_date__date=today).aggregate(Sum('amount'))['amount__sum'] or 0
    
    context = {
        'total_customers': total_customers,
        'total_tailors': total_tailors,
        'pending_tailors_count': pending_tailors,
        'pending_orders': pending_orders,
        'processing_orders': processing_orders,
        'completed_orders': completed_orders,
        'delivered_orders': delivered_orders,
        'today_revenue': today_revenue,
        'today_date': today,
    }
    
    return render(request, 'stitch_style/dashboard.html', context)


# ==================== CUSTOMER MANAGEMENT ====================

@login_required
def customer_list(request):
    """List all customers"""
    customers = Customer.objects.all().order_by('-created_at')
    return render(request, 'stitch_style/customer/list.html', {'customers': customers})


@login_required
def customer_add(request):
    """Add new customer"""
    if request.method == 'POST':
        form = CustomerForm(request.POST)
        if form.is_valid():
            customer = form.save()
            messages.success(request, f'Customer {customer.name} added successfully!')
            return redirect('customer_list')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = CustomerForm()
    
    return render(request, 'stitch_style/customer/form.html', {'form': form, 'title': 'Add Customer'})


@login_required
def customer_edit(request, pk):
    """Edit customer"""
    customer = get_object_or_404(Customer, pk=pk)
    
    if request.method == 'POST':
        form = CustomerForm(request.POST, instance=customer)
        if form.is_valid():
            form.save()
            messages.success(request, f'Customer {customer.name} updated successfully!')
            return redirect('customer_list')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = CustomerForm(instance=customer)
    
    return render(request, 'stitch_style/customer/form.html', {'form': form, 'title': 'Edit Customer', 'customer': customer})


@login_required
def customer_detail(request, pk):
    """View customer details"""
    customer = get_object_or_404(Customer, pk=pk)
    orders = customer.orders.all().order_by('-created_at')
    measurements = customer.measurements.all().order_by('-date_taken')
    
    # Add status colors to orders
    for order in orders:
        if order.status == 'PENDING':
            order.status_color = 'warning'
        elif order.status == 'DELIVERED':
            order.status_color = 'success'
        elif order.status == 'CANCELLED':
            order.status_color = 'danger'
        else:
            order.status_color = 'info'
    
    return render(request, 'stitch_style/customer/detail.html', {
        'customer': customer,
        'orders': orders,
        'measurements': measurements,
        'pending_count': orders.filter(status='PENDING').count(),
        'completed_count': orders.filter(status='DELIVERED').count(),
        'recent_orders': orders[:5],
    })


@login_required
def customer_delete(request, pk):
    """Delete customer"""
    customer = get_object_or_404(Customer, pk=pk)
    
    if request.method == 'POST':
        name = customer.name
        customer.delete()
        messages.success(request, f'Customer {name} deleted successfully')
        return redirect('customer_list')
    
    return render(request, 'stitch_style/customer/delete.html', {'customer': customer})


# ==================== TAILOR MANAGEMENT ====================

@login_required
def tailor_list(request):
    """List all tailors"""
    tailors = Tailor.objects.all()
    
    # Calculate additional stats
    for tailor in tailors:
        tailor.total_orders = tailor.orders.count()
        tailor.completed_orders = tailor.orders.filter(status='DELIVERED').count()
    
    context = {
        'tailors': tailors,
        'active_count': tailors.filter(is_active=True).count(),
        'total_orders': Order.objects.filter(tailor__isnull=False).count(),
        'avg_rating': 4.5,  # Placeholder, implement actual rating system later
    }
    
    return render(request, 'stitch_style/tailor/list.html', context)


@login_required
def tailor_add(request):
    """Add new tailor"""
    if request.method == 'POST':
        form = TailorForm(request.POST)
        if form.is_valid():
            tailor = form.save()
            messages.success(request, f'Tailor {tailor.name} added successfully!')
            return redirect('tailor_list')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = TailorForm()
    
    return render(request, 'stitch_style/tailor/form.html', {'form': form, 'title': 'Add Tailor'})


@login_required
def tailor_edit(request, pk):
    """Edit tailor"""
    tailor = get_object_or_404(Tailor, pk=pk)
    
    if request.method == 'POST':
        form = TailorForm(request.POST, instance=tailor)
        if form.is_valid():
            form.save()
            messages.success(request, f'Tailor {tailor.name} updated successfully!')
            return redirect('tailor_list')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = TailorForm(instance=tailor)
    
    return render(request, 'stitch_style/tailor/form.html', {'form': form, 'title': 'Edit Tailor', 'tailor': tailor})


@login_required
def tailor_toggle_status(request, pk):
    """Toggle tailor active status"""
    tailor = get_object_or_404(Tailor, pk=pk)
    tailor.is_active = not tailor.is_active
    tailor.save()
    
    # Also update user active status
    tailor.user.is_active = tailor.is_active
    tailor.user.save()
    
    return JsonResponse({'success': True, 'is_active': tailor.is_active})


# ==================== ORDER MANAGEMENT ====================

@login_required
def order_list(request):
    """List all orders"""
    orders = Order.objects.all().order_by('-created_at')
    
    # Add status colors
    for order in orders:
        if order.status == 'PENDING':
            order.status_color = 'warning'
        elif order.status == 'DELIVERED':
            order.status_color = 'success'
        elif order.status == 'CANCELLED':
            order.status_color = 'danger'
        else:
            order.status_color = 'info'
    
    # Filter by tailor if specified
    tailor_id = request.GET.get('tailor')
    if tailor_id:
        orders = orders.filter(tailor_id=tailor_id)
    
    # Calculate counts for summary cards
    context = {
        'orders': orders,
        'total_orders': orders.count(),
        'pending_count': orders.filter(status='PENDING').count(),
        'processing_count': orders.filter(status__in=['MEASUREMENT', 'CUTTING', 'STITCHING', 'QUALITY']).count(),
        'completed_count': orders.filter(status='COMPLETED').count(),
        'delivered_count': orders.filter(status='DELIVERED').count(),
        'cancelled_count': orders.filter(status='CANCELLED').count(),
    }
    
    return render(request, 'stitch_style/order/list.html', context)


@login_required
def order_add(request):
    """Add new order"""
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.created_by = request.user
            order.save()
            
            if order.tailor:
                Notification.objects.create(
                    tailor=order.tailor,
                    order=order,
                    notification_type='ORDER',
                    message=f'New order #{order.order_number} assigned to you'
                )
            
            messages.success(request, f'Order {order.order_number} created successfully!')
            return redirect('order_detail', pk=order.pk)
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        initial = {}
        customer_id = request.GET.get('customer')
        if customer_id and customer_id.isdigit():  # Validate that customer_id is a number
            initial['customer'] = int(customer_id)
        form = OrderForm(initial=initial)
    
    # Get data for dropdowns
    dress_categories = DressCategory.objects.filter(is_active=True)
    fabric_types = FabricType.objects.filter(is_active=True)
    customers = Customer.objects.all()
    tailors = Tailor.objects.filter(is_active=True)
    fabrics = Fabric.objects.filter(is_active=True)
    
    # Get the selected customer object if customer_id is provided
    selected_customer = None
    customer_id = request.GET.get('customer')
    if customer_id and customer_id.isdigit():
        try:
            selected_customer = Customer.objects.get(id=int(customer_id))
        except Customer.DoesNotExist:
            pass
    
    context = {
        'form': form,
        'title': 'Create Order',
        'dress_categories': dress_categories,
        'fabric_types': fabric_types,
        'customers': customers,
        'tailors': tailors,
        'fabrics': fabrics,
        'customer': customer_id,  # Keep this for backward compatibility
        'selected_customer': selected_customer,  # Add this for template use
    }
    return render(request, 'stitch_style/order/form.html', context)

@login_required
def order_detail(request, pk):
    """View order details"""
    order = get_object_or_404(Order, pk=pk)
    payments = order.payments.all()
    
    # Add status color
    if order.status == 'PENDING':
        order.status_color = 'warning'
    elif order.status == 'DELIVERED':
        order.status_color = 'success'
    elif order.status == 'CANCELLED':
        order.status_color = 'danger'
    else:
        order.status_color = 'info'
    
    return render(request, 'stitch_style/order/detail.html', {
        'order': order,
        'payments': payments
    })


@login_required
def order_edit(request, pk):
    """Edit order"""
    order = get_object_or_404(Order, pk=pk)
    
    # Add status colors
    if order.status == 'PENDING':
        order.status_color = 'warning'
    elif order.status == 'DELIVERED':
        order.status_color = 'success'
    elif order.status == 'CANCELLED':
        order.status_color = 'danger'
    else:
        order.status_color = 'info'
    
    # Add payment status colors
    if order.payment_status == 'COMPLETED':
        order.payment_status_color = 'success'
    elif order.payment_status == 'PARTIAL':
        order.payment_status_color = 'warning'
    else:
        order.payment_status_color = 'danger'
    
    if request.method == 'POST':
        form = OrderForm(request.POST, instance=order)
        if form.is_valid():
            form.save()
            messages.success(request, f'Order {order.order_number} updated successfully!')
            return redirect('order_detail', pk=order.pk)
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = OrderForm(instance=order)
    
    # Get data for dropdowns
    dress_categories = DressCategory.objects.filter(is_active=True)
    fabric_types = FabricType.objects.filter(is_active=True)
    tailors = Tailor.objects.filter(is_active=True)
    fabrics = Fabric.objects.filter(is_active=True)
    
    # Get the customer object from the order
    customer = order.customer
    
    context = {
        'form': form,
        'title': f'Edit Order #{order.order_number}',
        'order': order,
        'customer': customer,  # Pass customer explicitly
        'dress_categories': dress_categories,
        'fabric_types': fabric_types,
        'tailors': tailors,
        'fabrics': fabrics,
    }
    return render(request, 'stitch_style/order/form.html', context)

@login_required
def order_update_status(request, pk):
    """Update order status via AJAX"""
    if request.method == 'POST':
        order = get_object_or_404(Order, pk=pk)
        new_status = request.POST.get('status')
        
        if new_status and new_status in dict(Order.STATUS_CHOICES):
            order.status = new_status
            order.save()
            
            # Create notification
            Notification.objects.create(
                order=order,
                notification_type='STATUS',
                message=f'Order {order.order_number} status updated to {order.get_status_display()}'
            )
            
            return JsonResponse({'success': True})
    
    return JsonResponse({'success': False})


# ==================== MEASUREMENT MANAGEMENT ====================

@login_required
def measurement_add(request, customer_id):
    """Add measurement (staff view)"""
    customer = get_object_or_404(Customer, pk=customer_id)
    
    if request.method == 'POST':
        form = MeasurementForm(request.POST)
        if form.is_valid():
            measurement = form.save(commit=False)
            measurement.customer = customer
            measurement.save()
            
            messages.success(request, f'Measurements added for {customer.name}')
            return redirect('customer_detail', pk=customer_id)
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = MeasurementForm()
    
    # Get dress categories and fabric types
    dress_categories = DressCategory.objects.filter(is_active=True)
    fabric_types = FabricType.objects.filter(is_active=True)
    
    # Get previous measurements
    previous_measurements = Measurement.objects.filter(customer=customer).order_by('-date_taken')
    
    context = {
        'form': form,
        'customer': customer,
        'dress_categories': dress_categories,
        'fabric_types': fabric_types,
        'previous_measurements': previous_measurements,
        'previous_count': previous_measurements.count(),
        'title': 'Add Measurements',
    }
    
    return render(request, 'stitch_style/measurement/form.html', context)


@login_required
def measurement_detail(request, pk):
    """View measurement details"""
    measurement = get_object_or_404(Measurement, pk=pk)
    
    # Get previous measurements for this customer
    previous_measurements = Measurement.objects.filter(
        customer=measurement.customer
    ).exclude(pk=pk).order_by('-date_taken')[:5]
    
    context = {
        'measurement': measurement,
        'previous_measurements': previous_measurements,
    }
    return render(request, 'stitch_style/measurement/detail.html', context)


@login_required
def measurement_delete(request, pk):
    """Delete a measurement"""
    if request.method == 'POST':
        measurement = get_object_or_404(Measurement, pk=pk)
        customer_id = measurement.customer.pk
        measurement.delete()
        messages.success(request, 'Measurement deleted successfully.')
        return redirect('customer_detail', pk=customer_id)
    
    return redirect('customer_list')


@login_required
def measurement_process(request, pk):
    """View and manage measurement production process"""
    measurement = get_object_or_404(Measurement, pk=pk)
    
    # Get all process steps
    processes = measurement.processes.all().order_by('stage')
    
    # Calculate statistics
    completed_count = processes.filter(status='COMPLETED').count()
    pending_count = processes.filter(status='PENDING').count()
    in_progress_count = processes.filter(status='IN_PROGRESS').count()
    on_hold_count = processes.filter(status='ON_HOLD').count()
    
    # Get all active tailors for assignment
    tailors = Tailor.objects.filter(is_active=True)
    
    context = {
        'measurement': measurement,
        'processes': processes,
        'completed_count': completed_count,
        'pending_count': pending_count,
        'in_progress_count': in_progress_count,
        'on_hold_count': on_hold_count,
        'tailors': tailors,
    }
    
    return render(request, 'stitch_style/measurement/process.html', context)


@login_required
def add_process_step(request, pk):
    """Add a new process step to measurement"""
    if request.method == 'POST':
        measurement = get_object_or_404(Measurement, pk=pk)
        
        process = MeasurementProcess.objects.create(
            measurement=measurement,
            stage=request.POST.get('stage'),
            status=request.POST.get('status', 'PENDING'),
            notes=request.POST.get('notes', ''),
            assigned_to_id=request.POST.get('assigned_to') or None
        )
        
        if request.POST.get('status') == 'IN_PROGRESS':
            process.started_at = timezone.now()
            process.save()
        
        messages.success(request, f'Process step "{process.get_stage_display()}" added successfully!')
    
    return redirect('measurement_process', pk=pk)


# ==================== FABRIC MANAGEMENT ====================

@login_required
def fabric_list(request):
    """List all fabrics with inventory stats"""
    fabrics = Fabric.objects.all().order_by('name')
    
    # Calculate statistics
    total_stock = sum(f.stock_meters for f in fabrics)
    total_value = sum(f.stock_meters * f.purchase_price for f in fabrics)
    low_stock_count = fabrics.filter(stock_meters__lt=10).count()
    
    # Get recent purchases
    recent_purchases = FabricPurchase.objects.all().order_by('-purchase_date')[:5]
    
    # Calculate stock percentage for progress bar - use a default max value
    for fabric in fabrics:
        # Use a default max stock of 100 meters for percentage calculation
        # You can adjust this value based on your business needs
        default_max_stock = 100
        fabric.stock_percentage = min(100, (fabric.stock_meters / default_max_stock) * 100)
    
    # Get unique fabric types for filter
    fabric_types_list = fabrics.values_list('fabric_type', flat=True).distinct()
    
    context = {
        'fabrics': fabrics,
        'total_stock': total_stock,
        'total_value': total_value,
        'low_stock_count': low_stock_count,
        'recent_purchases': recent_purchases,
        'fabric_types_list': fabric_types_list,
    }
    return render(request, 'stitch_style/fabric/list.html', context)


@login_required
def fabric_detail(request, pk):
    """View fabric details and purchase history"""
    fabric = get_object_or_404(Fabric, pk=pk)
    purchases = fabric.purchases.all().order_by('-purchase_date')
    
    # Calculate stock percentage
    max_stock = fabric.max_stock_level or 100
    fabric.stock_percentage = min(100, (fabric.stock_meters / max_stock) * 100)
    
    context = {
        'fabric': fabric,
        'purchases': purchases,
    }
    return render(request, 'stitch_style/fabric/detail.html', context)


@login_required
def fabric_add(request):
    """Add new fabric"""
    if request.method == 'POST':
        form = FabricForm(request.POST)
        if form.is_valid():
            fabric = form.save()
            messages.success(request, f'Fabric {fabric.name} added successfully!')
            return redirect('fabric_list')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = FabricForm()
    
    return render(request, 'stitch_style/fabric/form.html', {'form': form, 'title': 'Add New Fabric'})


@login_required
def fabric_edit(request, pk):
    """Edit fabric details"""
    fabric = get_object_or_404(Fabric, pk=pk)
    
    if request.method == 'POST':
        form = FabricForm(request.POST, instance=fabric)
        if form.is_valid():
            form.save()
            messages.success(request, f'Fabric {fabric.name} updated successfully!')
            return redirect('fabric_detail', pk=fabric.pk)
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = FabricForm(instance=fabric)
    
    return render(request, 'stitch_style/fabric/form.html', {
        'form': form, 
        'fabric': fabric, 
        'title': f'Edit {fabric.name}'
    })


@login_required
def fabric_delete(request, pk):
    """Delete fabric"""
    fabric = get_object_or_404(Fabric, pk=pk)
    
    if request.method == 'POST':
        fabric_name = fabric.name
        fabric.delete()
        messages.success(request, f'Fabric {fabric_name} deleted successfully!')
        return redirect('fabric_list')
    
    return render(request, 'stitch_style/fabric/delete.html', {'fabric': fabric})


@login_required
def fabric_purchase(request, fabric_id):
    """Record a new fabric purchase"""
    fabric = get_object_or_404(Fabric, pk=fabric_id)
    
    if request.method == 'POST':
        form = FabricPurchaseForm(request.POST)
        if form.is_valid():
            purchase = form.save(commit=False)
            purchase.fabric = fabric
            purchase.save()
            
            messages.success(request, f'Purchase recorded successfully! Added {purchase.quantity}m to {fabric.name}')
            return redirect('fabric_detail', pk=fabric.pk)
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = FabricPurchaseForm(initial={
            'fabric': fabric, 
            'price_per_meter': fabric.purchase_price,
            'purchase_date': timezone.now().date()
        })
    
    return render(request, 'stitch_style/fabric/purchase.html', {
        'form': form,
        'fabric': fabric
    })


@login_required
def fabric_purchase_list(request):
    """List all fabric purchases"""
    purchases = FabricPurchase.objects.all().order_by('-purchase_date')
    
    # Apply filters
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    fabric_id = request.GET.get('fabric')
    
    if start_date:
        purchases = purchases.filter(purchase_date__gte=start_date)
    if end_date:
        purchases = purchases.filter(purchase_date__lte=end_date)
    if fabric_id:
        purchases = purchases.filter(fabric_id=fabric_id)
    
    # Calculate statistics in Python
    total_spent = sum(p.total_amount for p in purchases)
    purchase_count = purchases.count()
    avg_purchase = total_spent / purchase_count if purchase_count > 0 else 0
    
    fabrics = Fabric.objects.filter(is_active=True)
    
    context = {
        'purchases': purchases,
        'total_spent': total_spent,
        'avg_purchase': avg_purchase,
        'fabrics': fabrics,
        'start_date': start_date,
        'end_date': end_date,
    }
    return render(request, 'stitch_style/fabric/purchase_list.html', context)


@login_required
def fabric_purchase_detail(request, pk):
    """View purchase details"""
    purchase = get_object_or_404(FabricPurchase, pk=pk)
    
    # Calculate previous stock (estimate)
    previous_purchases = FabricPurchase.objects.filter(
        fabric=purchase.fabric,
        purchase_date__lt=purchase.purchase_date
    ).aggregate(Sum('quantity'))['quantity__sum'] or 0
    
    previous_stock = previous_purchases
    new_stock = previous_stock + purchase.quantity
    
    # Calculate percentage of current stock
    current_stock = purchase.fabric.stock_meters
    purchase.quantity_percentage = (purchase.quantity / current_stock * 100) if current_stock > 0 else 0
    
    context = {
        'purchase': purchase,
        'previous_stock': previous_stock,
        'new_stock': new_stock,
    }
    return render(request, 'stitch_style/fabric/purchase_detail.html', context)


# ==================== PAYMENT MANAGEMENT ====================

@login_required
def add_payment(request, order_id):
    """Add payment to order"""
    order = get_object_or_404(Order, pk=order_id)
    
    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.order = order
            payment.received_by = request.user
            payment.save()
            
            messages.success(request, f'Payment of ₹{payment.amount} recorded successfully!')
            return redirect('order_detail', pk=order_id)
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = PaymentForm()
    
    return render(request, 'stitch_style/payment/form.html', {
        'form': form,
        'order': order
    })


@login_required
def payment_receipt(request, pk):
    """View payment receipt"""
    payment = get_object_or_404(Payment, pk=pk)
    return render(request, 'stitch_style/payment/receipt.html', {'payment': payment})


# ==================== REPORTS ====================

@login_required
def reports(request):
    """Generate reports"""
    today = timezone.now().date()
    start_date = request.GET.get('start_date', today - timedelta(days=30))
    end_date = request.GET.get('end_date', today)
    
    orders = Order.objects.filter(created_at__date__range=[start_date, end_date])
    payments = Payment.objects.filter(payment_date__date__range=[start_date, end_date])
    
    # Calculate statistics
    total_orders = orders.count()
    completed_orders = orders.filter(status='DELIVERED').count()
    total_revenue = payments.aggregate(Sum('amount'))['amount__sum'] or 0
    avg_order_value = total_revenue / total_orders if total_orders > 0 else 0
    
    # Orders by status
    orders_by_status = orders.values('status').annotate(count=Count('id'))
    
    # Payments by method
    payments_by_method = payments.values('payment_method').annotate(total=Sum('amount'))
    
    # Top customers
    top_customers = orders.values('customer__name').annotate(
        order_count=Count('id'),
        total_spent=Sum('total_amount')
    ).order_by('-total_spent')[:5]
    
    # Top tailors
    top_tailors = orders.values('tailor__name').annotate(
        order_count=Count('id'),
        revenue=Sum('total_amount')
    ).order_by('-revenue')[:5]
    
    # Prepare chart data
    revenue_labels = []
    revenue_data = []
    
    for i in range(30):
        date = today - timedelta(days=i)
        daily_revenue = payments.filter(payment_date__date=date).aggregate(Sum('amount'))['amount__sum'] or 0
        revenue_labels.append(date.strftime('%d %b'))
        revenue_data.append(float(daily_revenue))
    
    context = {
        'start_date': start_date,
        'end_date': end_date,
        'total_orders': total_orders,
        'completed_orders': completed_orders,
        'total_revenue': total_revenue,
        'avg_order_value': avg_order_value,
        'orders_by_status': orders_by_status,
        'payments_by_method': payments_by_method,
        'top_customers': top_customers,
        'top_tailors': top_tailors,
        'revenue_labels': revenue_labels[::-1],
        'revenue_data': revenue_data[::-1],
    }
    
    return render(request, 'stitch_style/reports.html', context)


@login_required
def export_reports_excel(request):
    """Export reports to Excel/CSV"""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="report.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Date', 'Order #', 'Customer', 'Amount', 'Status'])
    
    orders = Order.objects.all()
    for order in orders:
        writer.writerow([
            order.created_at.date(),
            order.order_number,
            order.customer.name,
            order.total_amount,
            order.get_status_display()
        ])
    
    return response


@login_required
def export_reports_pdf(request):
    """Export reports to PDF"""
    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.units import inch
        
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="report.pdf"'
        
        p = canvas.Canvas(response, pagesize=letter)
        width, height = letter
        
        # Title
        p.setFont("Helvetica-Bold", 16)
        p.drawString(1*inch, height-1*inch, "Stitch & Style Report")
        
        # Date
        p.setFont("Helvetica", 10)
        p.drawString(1*inch, height-1.5*inch, f"Generated on: {timezone.now().date()}")
        
        # Table headers
        y = height - 2*inch
        p.setFont("Helvetica-Bold", 10)
        p.drawString(1*inch, y, "Date")
        p.drawString(2.5*inch, y, "Order #")
        p.drawString(4*inch, y, "Customer")
        p.drawString(5.5*inch, y, "Amount")
        
        # Table data
        y -= 0.3*inch
        p.setFont("Helvetica", 9)
        orders = Order.objects.all()[:20]
        
        for order in orders:
            if y < 1*inch:
                p.showPage()
                y = height - 1*inch
            
            p.drawString(1*inch, y, order.created_at.date().strftime('%Y-%m-%d'))
            p.drawString(2.5*inch, y, order.order_number)
            p.drawString(4*inch, y, order.customer.name[:20])
            p.drawString(5.5*inch, y, f"₹{order.total_amount}")
            
            y -= 0.2*inch
        
        p.save()
        return response
    except ImportError:
        messages.error(request, 'PDF export is currently unavailable. Please install reportlab.')
        return redirect('reports')

# ==================== ADMIN APPROVAL VIEWS ====================

@login_required
def pending_tailors(request):
    """List all pending tailors for approval"""
    pending_tailors = Tailor.objects.filter(is_active=False).select_related('user')
    return render(request, 'stitch_style/admin/pending_tailors.html', {'pending_tailors': pending_tailors})


@login_required
def approve_tailor(request, pk):
    """Approve or reject a tailor"""
    tailor = get_object_or_404(Tailor, pk=pk)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'approve':
            tailor.is_active = True
            tailor.user.is_active = True
            tailor.user.save()
            tailor.save()
            messages.success(request, f'Tailor {tailor.name} has been approved.')
            
            # Create notification
            Notification.objects.create(
                tailor=tailor,
                notification_type='ACCOUNT',
                message='Your tailor account has been approved! You can now login.'
            )
            
        elif action == 'reject':
            user = tailor.user
            tailor.delete()
            user.delete()
            messages.success(request, f'Tailor registration has been rejected.')
        
        return redirect('pending_tailors')
    
    return render(request, 'stitch_style/admin/approve_tailor.html', {'tailor': tailor})


# ==================== API ENDPOINTS ====================

@login_required
def api_notifications(request):
    """Get unread notifications"""
    notifications = Notification.objects.filter(is_read=False)[:10]
    data = {
        'count': notifications.count(),
        'notifications': [
            {
                'id': n.id,
                'message': n.message,
                'type': n.notification_type,
                'time': n.created_at.isoformat()
            } for n in notifications
        ]
    }
    return JsonResponse(data)


@login_required
def api_dashboard_stats(request):
    """Get dashboard statistics"""
    today = timezone.now().date()
    
    data = {
        'total_customers': Customer.objects.count(),
        'total_orders': Order.objects.count(),
        'today_revenue': Payment.objects.filter(payment_date__date=today).aggregate(Sum('amount'))['amount__sum'] or 0,
        'pending_orders': Order.objects.filter(status='PENDING').count(),
    }
    return JsonResponse(data)


@login_required
def api_search_customers(request):
    """Search customers API"""
    query = request.GET.get('q', '')
    customers = Customer.objects.filter(
        Q(name__icontains=query) | 
        Q(phone__icontains=query) | 
        Q(email__icontains=query)
    )[:10]
    
    data = [{
        'id': c.id,
        'text': f"{c.name} - {c.phone}",
        'name': c.name,
        'phone': c.phone
    } for c in customers]
    
    return JsonResponse({'results': data})


@login_required
def api_get_measurement(request, pk):
    """Get measurement data for copying"""
    try:
        measurement = Measurement.objects.get(pk=pk)
        
        # Check permission (tailor or admin)
        if request.user.is_staff or (hasattr(request.user, 'tailor') and measurement.tailor == request.user.tailor):
            data = {
                'chest': str(measurement.chest),
                'waist': str(measurement.waist),
                'hips': str(measurement.hips),
                'shoulder': str(measurement.shoulder),
                'sleeve_length': str(measurement.sleeve_length),
                'sleeve_width': str(measurement.sleeve_width) if measurement.sleeve_width else '',
                'neck': str(measurement.neck) if measurement.neck else '',
                'shirt_length': str(measurement.shirt_length) if measurement.shirt_length else '',
                'pant_length': str(measurement.pant_length),
                'thigh': str(measurement.thigh) if measurement.thigh else '',
                'knee': str(measurement.knee) if measurement.knee else '',
                'bottom': str(measurement.bottom) if measurement.bottom else '',
                'fabric_type': measurement.fabric_type_id if measurement.fabric_type else '',
                'fabric_quantity': str(measurement.fabric_quantity) if measurement.fabric_quantity else '',
                'lining_fabric': measurement.lining_fabric or '',
                'buttons': measurement.buttons or '',
                'thread_color': measurement.thread_color or '',
                'notes': measurement.notes or '',
            }
            return JsonResponse(data)
        else:
            return JsonResponse({'error': 'Permission denied'}, status=403)
    except Measurement.DoesNotExist:
        return JsonResponse({'error': 'Measurement not found'}, status=404)


# ==================== DEBUG VIEWS ====================

def debug_auth(request):
    """Debug authentication"""
    output = f"""
    <h1>Authentication Debug Info</h1>
    <hr>
    <h3>User Information:</h3>
    <ul>
        <li>Is Authenticated: {request.user.is_authenticated}</li>
        <li>Username: {request.user.username if request.user.is_authenticated else 'N/A'}</li>
        <li>User ID: {request.user.id if request.user.is_authenticated else 'N/A'}</li>
    </ul>
    
    <h3>Session Information:</h3>
    <ul>
        <li>Session Key: {request.session.session_key}</li>
        <li>Session Items: {list(request.session.items())}</li>
    </ul>
    
    <h3>Cookie Information:</h3>
    <ul>
    """
    
    for key, value in request.COOKIES.items():
        output += f"<li>{key}: {value}</li>"
    
    output += """
    </ul>
    
    <hr>
    <a href="/">Go to Home</a> | 
    <a href="/customer/login/">Customer Login</a> | 
    <a href="/tailor/login/">Tailor Login</a> | 
    <a href="/logout/">Logout</a>
    """
    
    return HttpResponse(output)


def debug_tailor(request):
    """Debug tailor information"""
    output = "<h1>Tailor Debug Info</h1>"
    
    output += "<h2>All Users:</h2><ul>"
    for user in User.objects.all():
        output += f"<li>{user.username} - {user.email} - Active: {user.is_active}</li>"
    output += "</ul>"
    
    output += "<h2>All Tailors:</h2><ul>"
    for tailor in Tailor.objects.all():
        output += f"<li>{tailor.name} - User: {tailor.user.username} - Active: {tailor.is_active}</li>"
    output += "</ul>"
    
    return HttpResponse(output)


def test_template_path(request):
    """Test template path debugging"""
    from django.conf import settings
    import os
    
    template_dirs = settings.TEMPLATES[0]['DIRS']
    result = "<h2>Template Debug Info</h2>"
    result += "<h3>Template Directories:</h3><ul>"
    
    for dir_path in template_dirs:
        result += f"<li>{dir_path}"
        if os.path.exists(dir_path):
            result += " - <span style='color:green'>✓ EXISTS</span>"
            stitch_path = os.path.join(dir_path, 'stitch_style')
            if os.path.exists(stitch_path):
                result += f"<br>Files in stitch_style:<ul>"
                for file in os.listdir(stitch_path):
                    result += f"<li>{file}</li>"
                result += "</ul>"
            else:
                result += f"<br>✗ stitch_style folder missing"
        else:
            result += " - <span style='color:red'>✗ DOES NOT EXIST</span>"
        result += "</li>"
    
    result += "</ul>"
    result += f"<h3>BASE_DIR: {settings.BASE_DIR}</h3>"
    result += f"<h3>Current Working Directory: {os.getcwd()}</h3>"
    
    return HttpResponse(result)

@login_required
def tailor_sales_report(request):
    """Tailor sales report with analytics"""
    try:
        tailor = Tailor.objects.get(user=request.user)
    except Tailor.DoesNotExist:
        messages.error(request, 'Tailor profile not found.')
        return redirect('tailor_login')
    
    if not tailor.is_active:
        messages.error(request, 'Your account is inactive.')
        return redirect('tailor_login')
    
    # Get date range from request or default to current month
    today = timezone.now().date()
    start_date = request.GET.get('start_date', today.replace(day=1).strftime('%Y-%m-%d'))
    end_date = request.GET.get('end_date', today.strftime('%Y-%m-%d'))
    
    # Convert to date objects
    try:
        from datetime import datetime
        start_date_obj = datetime.strptime(start_date, '%Y-%m-%d').date()
        end_date_obj = datetime.strptime(end_date, '%Y-%m-%d').date()
    except ValueError:
        start_date_obj = today.replace(day=1)
        end_date_obj = today
    
    # Get all orders assigned to this tailor within date range
    orders = Order.objects.filter(
        tailor=tailor,
        created_at__date__gte=start_date_obj,
        created_at__date__lte=end_date_obj
    ).order_by('-created_at')
    
    # Calculate statistics
    total_orders = orders.count()
    completed_orders = orders.filter(status='DELIVERED').count()
    pending_orders = orders.filter(status='PENDING').count()
    in_progress = orders.filter(status__in=['MEASUREMENT', 'CUTTING', 'STITCHING', 'QUALITY']).count()
    cancelled_orders = orders.filter(status='CANCELLED').count()
    
    # Financial calculations - using database fields
    total_revenue = orders.filter(status='DELIVERED').aggregate(Sum('total_amount'))['total_amount__sum'] or 0
    total_advance = orders.aggregate(Sum('advance_payment'))['advance_payment__sum'] or 0
    
    # Calculate pending payments manually (since balance_amount is a property)
    total_pending_payments = 0
    for order in orders:
        total_pending_payments += order.balance_amount  # Using the property
    
    # Average order value
    avg_order_value = total_revenue / completed_orders if completed_orders > 0 else 0
    
    # Orders by dress category
    orders_by_category = orders.values('dress_category__name').annotate(
        count=Count('id')
    ).order_by('-count')
    
    # Add revenue to category data manually
    category_data = []
    for item in orders_by_category:
        category_orders = orders.filter(dress_category__name=item['dress_category__name'])
        revenue = category_orders.filter(status='DELIVERED').aggregate(Sum('total_amount'))['total_amount__sum'] or 0
        category_data.append({
            'dress_category__name': item['dress_category__name'],
            'count': item['count'],
            'revenue': revenue
        })
    
    # Monthly breakdown
    monthly_data = []
    current_date = start_date_obj
    while current_date <= end_date_obj:
        month_orders = orders.filter(
            created_at__year=current_date.year,
            created_at__month=current_date.month
        )
        month_revenue = month_orders.filter(status='DELIVERED').aggregate(Sum('total_amount'))['total_amount__sum'] or 0
        monthly_data.append({
            'month': current_date.strftime('%B %Y'),
            'orders': month_orders.count(),
            'completed': month_orders.filter(status='DELIVERED').count(),
            'revenue': month_revenue
        })
        # Move to next month
        if current_date.month == 12:
            current_date = current_date.replace(year=current_date.year + 1, month=1)
        else:
            current_date = current_date.replace(month=current_date.month + 1)
    
    # Get measurements taken in this period
    measurements_taken = Measurement.objects.filter(
        tailor=tailor,
        date_taken__date__gte=start_date_obj,
        date_taken__date__lte=end_date_obj
    ).count()
    
    # Calculate earnings (assuming tailor gets percentage of order value)
    commission_percentage = 30  # Example: 30% commission
    estimated_earnings = total_revenue * commission_percentage / 100
    
    context = {
        'tailor': tailor,
        'orders': orders,
        'start_date': start_date,
        'end_date': end_date,
        'total_orders': total_orders,
        'completed_orders': completed_orders,
        'pending_orders': pending_orders,
        'in_progress': in_progress,
        'cancelled_orders': cancelled_orders,
        'total_revenue': total_revenue,
        'total_advance': total_advance,
        'total_pending_payments': total_pending_payments,
        'avg_order_value': avg_order_value,
        'orders_by_category': category_data,  # Use the manually created data
        'monthly_data': monthly_data,
        'measurements_taken': measurements_taken,
        'estimated_earnings': estimated_earnings,
        'commission_percentage': commission_percentage,
    }
    
    return render(request, 'stitch_style/tailor/sales_report.html', context)

@login_required
def tailor_export_sales(request):
    """Export tailor sales report to Excel/CSV"""
    try:
        tailor = Tailor.objects.get(user=request.user)
    except Tailor.DoesNotExist:
        messages.error(request, 'Tailor profile not found.')
        return redirect('tailor_login')
    
    # Get date range
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    # Get orders
    orders = Order.objects.filter(tailor=tailor)
    if start_date and end_date:
        orders = orders.filter(created_at__date__gte=start_date, created_at__date__lte=end_date)
    
    # Create CSV response
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="tailor_sales_{tailor.name}_{start_date}_to_{end_date}.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Order #', 'Date', 'Customer', 'Category', 'Status', 'Amount', 'Advance', 'Balance'])
    
    for order in orders:
        writer.writerow([
            order.order_number,
            order.created_at.date(),
            order.customer.name,
            order.dress_category.get_name_display() if order.dress_category else 'N/A',
            order.get_status_display(),
            order.total_amount,
            order.advance_payment,
            order.balance_amount
        ])
    
    return response