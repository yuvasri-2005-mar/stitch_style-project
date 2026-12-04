from django.contrib import admin
from .models import *

# ==================== CUSTOMER ADMIN ====================

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'phone', 'email', 'gender', 'created_at']
    list_display_links = ['id', 'name']
    search_fields = ['name', 'phone', 'email']
    list_filter = ['gender', 'created_at']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Personal Information', {
            'fields': ('user', 'name', 'phone', 'email', 'gender')
        }),
        ('Address', {
            'fields': ('address',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


# ==================== TAILOR ADMIN ====================

@admin.register(Tailor)
class TailorAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'phone', 'specialization', 'salary', 'is_active', 'joining_date']
    list_display_links = ['id', 'name']
    search_fields = ['name', 'phone', 'email']
    list_filter = ['specialization', 'is_active', 'joining_date']
    readonly_fields = ['joining_date']
    fieldsets = (
        ('Personal Information', {
            'fields': ('user', 'name', 'phone', 'email', 'address')
        }),
        ('Professional Information', {
            'fields': ('specialization', 'salary', 'joining_date', 'is_active')
        }),
    )


# ==================== DRESS CATEGORY ADMIN ====================

@admin.register(DressCategory)
class DressCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'base_price', 'difficulty_level', 'is_active', 'created_at']
    list_filter = ['difficulty_level', 'is_active']
    search_fields = ['name', 'description']
    prepopulated_fields = {}  # No slug field


# ==================== FABRIC TYPE ADMIN ====================

@admin.register(FabricType)
class FabricTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'price_multiplier', 'average_width', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name', 'description']


# ==================== FABRIC ADMIN ====================

@admin.register(Fabric)
class FabricAdmin(admin.ModelAdmin):
    list_display = ['name', 'fabric_type', 'color', 'stock_meters', 'purchase_price', 'selling_price', 'stock_status', 'is_active']
    list_filter = ['fabric_type', 'is_active']
    search_fields = ['name', 'color', 'description']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'fabric_type', 'color', 'color_code')
        }),
        ('Inventory', {
            'fields': ('stock_meters', 'min_stock_level')
        }),
        ('Pricing', {
            'fields': ('purchase_price', 'selling_price')
        }),
        ('Details', {
            'fields': ('description', 'care_instructions', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


# ==================== FABRIC PURCHASE ADMIN ====================

@admin.register(FabricPurchase)
class FabricPurchaseAdmin(admin.ModelAdmin):
    list_display = ['id', 'fabric', 'quantity', 'price_per_meter', 'total_amount', 'purchase_date', 'payment_status']
    list_filter = ['payment_status', 'purchase_date']
    search_fields = ['fabric__name', 'invoice_number', 'supplier']
    readonly_fields = ['total_amount', 'created_at']
    fieldsets = (
        ('Purchase Details', {
            'fields': ('fabric', 'quantity', 'price_per_meter', 'total_amount', 'purchase_date')
        }),
        ('Supplier Information', {
            'fields': ('supplier', 'invoice_number')
        }),
        ('Payment Information', {
            'fields': ('payment_status', 'paid_amount', 'payment_date')
        }),
        ('Additional Information', {
            'fields': ('notes', 'created_by', 'created_at')
        }),
    )


# ==================== MEASUREMENT ADMIN ====================

@admin.register(Measurement)
class MeasurementAdmin(admin.ModelAdmin):
    list_display = ['id', 'customer', 'tailor', 'date_taken', 'chest', 'waist', 'hips']
    list_filter = ['date_taken']
    search_fields = ['customer__name', 'tailor__name']
    readonly_fields = ['date_taken']
    fieldsets = (
        ('Customer Information', {
            'fields': ('customer', 'tailor', 'date_taken')
        }),
        ('Upper Body Measurements', {
            'fields': ('chest', 'shoulder', 'neck', 'sleeve_length', 'sleeve_width', 'shirt_length')
        }),
        ('Lower Body Measurements', {
            'fields': ('waist', 'hips', 'thigh', 'knee', 'bottom', 'pant_length')
        }),
        ('Dress Details', {
            'fields': ('dress_category', 'fabric_type', 'fabric_quantity')
        }),
        ('Additional Details', {
            'fields': ('lining_fabric', 'buttons', 'thread_color', 'price', 'notes')
        }),
    )


# ==================== ORDER ADMIN ====================

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['order_number', 'customer', 'tailor', 'status', 'payment_status', 'total_amount', 'delivery_date']
    list_filter = ['status', 'payment_status', 'order_date', 'delivery_date']
    search_fields = ['order_number', 'customer__name', 'tailor__name']
    readonly_fields = ['order_number', 'created_at', 'updated_at']
    fieldsets = (
        ('Order Information', {
            'fields': ('order_number', 'customer', 'tailor', 'measurement', 'fabric')
        }),
        ('Dress Details', {
            'fields': ('dress_category', 'fabric_type', 'fabric_quantity')
        }),
        ('Dates', {
            'fields': ('order_date', 'delivery_date')
        }),
        ('Status', {
            'fields': ('status', 'payment_status')
        }),
        ('Financial', {
            'fields': ('total_amount', 'advance_payment', 'discount', 'tax')
        }),
        ('Additional Information', {
            'fields': ('notes', 'created_by', 'created_at', 'updated_at')
        }),
    )


# ==================== PAYMENT ADMIN ====================

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['id', 'order', 'amount', 'payment_method', 'payment_date']
    list_filter = ['payment_method', 'payment_date']
    search_fields = ['order__order_number', 'transaction_id']
    readonly_fields = ['payment_date']


# ==================== NOTIFICATION ADMIN ====================

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['notification_type', 'message', 'is_read', 'created_at']
    list_filter = ['notification_type', 'is_read', 'created_at']
    search_fields = ['message']


# ==================== MEASUREMENT PROCESS ADMIN ====================

@admin.register(MeasurementProcess)
class MeasurementProcessAdmin(admin.ModelAdmin):
    list_display = ['measurement', 'stage', 'status', 'assigned_to', 'started_at', 'completed_at']
    list_filter = ['stage', 'status']
    search_fields = ['measurement__customer__name']
    readonly_fields = ['started_at', 'completed_at']