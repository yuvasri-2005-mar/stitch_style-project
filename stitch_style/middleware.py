# stitch_style/middleware.py
from django.shortcuts import redirect
from django.contrib import messages
from .models import Customer, Tailor

class DashboardAccessMiddleware:
    """
    Middleware to ensure users can only access their own dashboard types
    Prevents customers from accessing tailor dashboards and vice versa
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Only check for authenticated users
        if request.user.is_authenticated:
            path = request.path_info
            
            # Check if trying to access customer dashboard
            if path.startswith('/customer/dashboard/') or path.startswith('/customer/orders/') or \
               path.startswith('/customer/measurements/') or path.startswith('/customer/order/'):
                
                # Verify user has customer profile
                if not Customer.objects.filter(user=request.user).exists():
                    messages.error(request, 'Access denied. This area is for customers only.')
                    # Redirect to appropriate dashboard or home
                    if Tailor.objects.filter(user=request.user).exists():
                        return redirect('tailor_dashboard')
                    else:
                        return redirect('home')
            
            # Check if trying to access tailor dashboard
            elif path.startswith('/tailor/dashboard/') or path.startswith('/tailor/orders/') or \
                 path.startswith('/tailor/measurements/') or path.startswith('/tailor/measurement/'):
                
                # Verify user has tailor profile
                if not Tailor.objects.filter(user=request.user).exists():
                    messages.error(request, 'Access denied. This area is for tailors only.')
                    # Redirect to appropriate dashboard or home
                    if Customer.objects.filter(user=request.user).exists():
                        return redirect('customer_dashboard')
                    else:
                        return redirect('home')
        
        response = self.get_response(request)
        return response