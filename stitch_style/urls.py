from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Home Page
    path('', views.home, name='home'),
    
    # ========== AUTHENTICATION URLS ==========
    # General Login/Logout
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Customer Authentication
    path('customer/login/', views.customer_login, name='customer_login'),
    path('customer/register/', views.customer_register, name='customer_register'),
    path('customer/dashboard/', views.customer_dashboard, name='customer_dashboard'),
    
    # Tailor Authentication
    path('tailor/login/', views.tailor_login, name='tailor_login'),
    path('tailor/register/', views.tailor_register, name='tailor_register'),
    path('tailor/dashboard/', views.tailor_dashboard, name='tailor_dashboard'),
    
    # Password Reset URLs
    path('password-reset/',
         auth_views.PasswordResetView.as_view(
             template_name='stitch_style/auth/password_reset.html',
             email_template_name='stitch_style/auth/password_reset_email.html',
             subject_template_name='stitch_style/auth/password_reset_subject.txt'
         ),
         name='password_reset'),
    path('password-reset/done/',
         auth_views.PasswordResetDoneView.as_view(
             template_name='stitch_style/auth/password_reset_done.html'
         ),
         name='password_reset_done'),
    path('password-reset/<uidb64>/<token>/',
         auth_views.PasswordResetConfirmView.as_view(
             template_name='stitch_style/auth/password_reset_confirm.html'
         ),
         name='password_reset_confirm'),
    path('password-reset/complete/',
         auth_views.PasswordResetCompleteView.as_view(
             template_name='stitch_style/auth/password_reset_complete.html'
         ),
         name='password_reset_complete'),
    
    # ========== CUSTOMER MANAGEMENT URLS ==========
    path('customers/', views.customer_list, name='customer_list'),
    path('customers/add/', views.customer_add, name='customer_add'),
    path('customers/<int:pk>/', views.customer_detail, name='customer_detail'),
    path('customers/<int:pk>/edit/', views.customer_edit, name='customer_edit'),
    path('customers/<int:pk>/delete/', views.customer_delete, name='customer_delete'),
    
    # Customer Self-Service URLs
    path('customer/orders/', views.customer_orders, name='customer_orders'),
    path('customer/order/<int:pk>/', views.customer_order_detail, name='customer_order_detail'),
    path('customer/measurements/', views.customer_view_measurements, name='customer_view_measurements'),
    path('customer/measurement/<int:pk>/', views.customer_view_measurement_detail, name='customer_view_measurement_detail'),
    path('customer/profile/update/', views.customer_profile_update, name='customer_profile_update'),
    path('customer/tailor/<int:pk>/', views.customer_view_tailor, name='customer_view_tailor'),
    
    # ========== TAILOR MANAGEMENT URLS ==========
    path('tailors/', views.tailor_list, name='tailor_list'),
    path('tailors/add/', views.tailor_add, name='tailor_add'),
    path('tailors/<int:pk>/edit/', views.tailor_edit, name='tailor_edit'),
    path('tailors/<int:pk>/toggle-status/', views.tailor_toggle_status, name='tailor_toggle_status'),
    path('tailors/<int:pk>/schedule/', views.tailor_schedule, name='tailor_schedule'),
    
    # Tailor Self-Service URLs
    path('tailor/orders/', views.tailor_orders, name='tailor_orders'),
    path('tailor/measurements/', views.tailor_measurements, name='tailor_measurements'),
    path('tailor/measurement/<int:pk>/', views.tailor_measurement_detail, name='measurement_detail'),
    path('tailor/measurement/<int:pk>/edit/', views.tailor_measurement_edit, name='measurement_edit'),
    path('tailor/measurement/<int:pk>/delete/', views.tailor_measurement_delete, name='measurement_delete'),
    path('tailor/measurement/add/<int:customer_id>/', views.tailor_measurement_add, name='measurement_add'),
    
    # ========== ORDER MANAGEMENT URLS ==========
    path('orders/', views.order_list, name='order_list'),
    path('orders/add/', views.order_add, name='order_add'),
    path('orders/<int:pk>/', views.order_detail, name='order_detail'),
    path('orders/<int:pk>/edit/', views.order_edit, name='order_edit'),
    path('orders/<int:pk>/update-status/', views.order_update_status, name='order_update_status'),
    
    # ========== MEASUREMENT URLS ==========
    path('customers/<int:customer_id>/measurements/add/', views.measurement_add, name='measurement_add'),
    path('measurements/<int:pk>/', views.measurement_detail, name='measurement_detail'),
    path('measurement/<int:pk>/delete/', views.measurement_delete, name='measurement_delete'),
    path('measurement/<int:pk>/process/', views.measurement_process, name='measurement_process'),
    path('measurement/<int:pk>/add-step/', views.add_process_step, name='add_process_step'),
    
    # ========== FABRIC MANAGEMENT URLS (Basic) ==========
    path('fabrics/', views.fabric_list, name='fabric_list'),
    path('fabrics/add/', views.fabric_add, name='fabric_add'),
    path('fabrics/<int:pk>/', views.fabric_detail, name='fabric_detail'),
    path('fabrics/<int:pk>/edit/', views.fabric_edit, name='fabric_edit'),
    path('fabrics/<int:pk>/delete/', views.fabric_delete, name='fabric_delete'),
    path('fabrics/<int:fabric_id>/purchase/', views.fabric_purchase, name='fabric_purchase'),
    path('fabrics/purchases/', views.fabric_purchase_list, name='fabric_purchase_list'),
    path('fabrics/purchases/<int:pk>/', views.fabric_purchase_detail, name='fabric_purchase_detail'),
    
    # ========== PAYMENT URLS ==========
    path('orders/<int:order_id>/payment/', views.add_payment, name='add_payment'),
    path('payments/<int:pk>/receipt/', views.payment_receipt, name='payment_receipt'),
    
    # ========== REPORTS URLS ==========
    path('reports/', views.reports, name='reports'),
    path('reports/export/excel/', views.export_reports_excel, name='export_reports_excel'),
    path('reports/export/pdf/', views.export_reports_pdf, name='export_reports_pdf'),
    
    # ========== ADMIN APPROVAL URLS ==========
    path('admin/pending-tailors/', views.pending_tailors, name='pending_tailors'),
    path('admin/approve-tailor/<int:pk>/', views.approve_tailor, name='approve_tailor'),
    
    # ========== API ENDPOINTS ==========
    path('api/notifications/', views.api_notifications, name='api_notifications'),
    path('api/dashboard/stats/', views.api_dashboard_stats, name='api_dashboard_stats'),
    path('api/search/customers/', views.api_search_customers, name='api_search_customers'),
    path('api/measurements/<int:pk>/', views.api_get_measurement, name='api_get_measurement'),
    
    # ========== DEBUG URLS ==========
    path('debug/', views.debug_auth, name='debug_auth'),
    path('debug-tailor/', views.debug_tailor, name='debug_tailor'),
    path('test-template/', views.test_template_path, name='test_template'),

    # Tailor Sales Report URLs
path('tailor/sales-report/', views.tailor_sales_report, name='tailor_sales_report'),
path('tailor/sales-report/export/', views.tailor_export_sales, name='tailor_export_sales'),
]