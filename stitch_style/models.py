from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from decimal import Decimal

# ==================== CUSTOMER MODEL ====================

class Customer(models.Model):
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other')
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15, unique=True)
    email = models.EmailField(blank=True, null=True)
    address = models.TextField()
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['-created_at']


# ==================== TAILOR MODEL ====================

class Tailor(models.Model):
    SPECIALIZATION_CHOICES = [
        ('SHIRT', 'Shirt Specialist'),
        ('PANT', 'Pant Specialist'),
        ('SUIT', 'Suit Specialist'),
        ('KURTA', 'Kurta Specialist'),
        ('ALL', 'All Rounder')
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15, unique=True)
    email = models.EmailField()
    address = models.TextField()
    specialization = models.CharField(max_length=20, choices=SPECIALIZATION_CHOICES)
    salary = models.DecimalField(max_digits=10, decimal_places=2)
    joining_date = models.DateField(default=timezone.now)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return f"{self.name} - {self.get_specialization_display()}"


# ==================== DRESS CATEGORY MODEL ====================

class DressCategory(models.Model):
    """Dress categories like Shirt, Pant, Suit, Kurta, etc."""
    CATEGORY_CHOICES = [
        ('SHIRT', 'Shirt'),
        ('PANT', 'Pant'),
        ('SUIT', 'Suit'),
        ('KURTA', 'Kurta'),
        ('SHERWANI', 'Sherwani'),
        ('BLAZER', 'Blazer'),
        ('COAT', 'Coat'),
        ('ETHNIC', 'Ethnic Wear'),
        ('WESTERN', 'Western Wear'),
        ('OTHER', 'Other'),
    ]
    
    name = models.CharField(max_length=50, choices=CATEGORY_CHOICES, unique=True)
    description = models.TextField(blank=True)
    base_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    difficulty_level = models.CharField(max_length=20, choices=[
        ('EASY', 'Easy'),
        ('MEDIUM', 'Medium'),
        ('HARD', 'Hard'),
        ('EXPERT', 'Expert'),
    ], default='MEDIUM')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.get_name_display()
    
    class Meta:
        verbose_name_plural = "Dress Categories"
        ordering = ['name']


# ==================== FABRIC TYPE MODEL ====================

class FabricType(models.Model):
    """Fabric types available for customers to choose"""
    FABRIC_CHOICES = [
        ('COTTON', 'Cotton'),
        ('SILK', 'Silk'),
        ('LINEN', 'Linen'),
        ('WOOL', 'Wool'),
        ('POLYESTER', 'Polyester'),
        ('RAYON', 'Rayon'),
        ('NYLON', 'Nylon'),
        ('DENIM', 'Denim'),
        ('VELVET', 'Velvet'),
        ('CHIFFON', 'Chiffon'),
        ('GEORGETTE', 'Georgette'),
        ('CREPE', 'Crepe'),
        ('SATIN', 'Satin'),
        ('BROCADE', 'Brocade'),
        ('JUTE', 'Jute'),
        ('BAMBOO', 'Bamboo'),
        ('TENCEL', 'Tencel'),
        ('MODAL', 'Modal'),
        ('SPANDEX', 'Spandex'),
        ('BLEND', 'Blended'),
        ('OTHER', 'Other'),
    ]
    
    name = models.CharField(max_length=50, choices=FABRIC_CHOICES, unique=True)
    description = models.TextField(blank=True)
    price_multiplier = models.DecimalField(max_digits=3, decimal_places=2, default=1.00)
    average_width = models.DecimalField(max_digits=4, decimal_places=1, default=44)
    care_instructions = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return self.get_name_display()
    
    class Meta:
        ordering = ['name']


# ==================== FABRIC MODEL ====================

class Fabric(models.Model):
    """Fabric inventory management"""
    FABRIC_TYPES = [
        ('COTTON', 'Cotton'),
        ('SILK', 'Silk'),
        ('LINEN', 'Linen'),
        ('WOOL', 'Wool'),
        ('POLYESTER', 'Polyester'),
        ('RAYON', 'Rayon'),
        ('NYLON', 'Nylon'),
        ('DENIM', 'Denim'),
        ('VELVET', 'Velvet'),
        ('CHIFFON', 'Chiffon'),
        ('GEORGETTE', 'Georgette'),
        ('CREPE', 'Crepe'),
        ('SATIN', 'Satin'),
        ('BROCADE', 'Brocade'),
        ('JUTE', 'Jute'),
        ('BAMBOO', 'Bamboo'),
        ('TENCEL', 'Tencel'),
        ('MODAL', 'Modal'),
        ('SPANDEX', 'Spandex'),
        ('BLEND', 'Blended'),
        ('OTHER', 'Other'),
    ]
    
    name = models.CharField(max_length=100)
    fabric_type = models.CharField(max_length=20, choices=FABRIC_TYPES)
    color = models.CharField(max_length=50)
    color_code = models.CharField(max_length=7, blank=True, null=True, help_text="Hex color code")
    
    # Stock management
    stock_meters = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    min_stock_level = models.DecimalField(max_digits=10, decimal_places=2, default=10)
    # Remove max_stock_level or add it if you want it
    # max_stock_level = models.DecimalField(max_digits=10, decimal_places=2, default=100)
    
    # Pricing
    purchase_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    selling_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Details
    description = models.TextField(blank=True, null=True)
    care_instructions = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} - {self.get_fabric_type_display()} ({self.color})"
    
    @property
    def available_stock(self):
        return self.stock_meters
    
    @property
    def total_value(self):
        return self.stock_meters * self.purchase_price
    
    @property
    def stock_status(self):
        if self.available_stock <= 0:
            return 'Out of Stock'
        elif self.available_stock <= self.min_stock_level:
            return 'Low Stock'
        else:
            return 'In Stock'
    
    @property
    def profit_margin(self):
        """Calculate profit margin percentage"""
        if self.selling_price > 0:
            return ((self.selling_price - self.purchase_price) / self.selling_price) * 100
        return 0
    
    @property
    def profit_per_meter(self):
        """Calculate profit per meter"""
        return self.selling_price - self.purchase_price
    
# ==================== FABRIC PURCHASE MODEL ====================

class FabricPurchase(models.Model):
    """Record of fabric purchases"""
    PAYMENT_STATUS = [
        ('PENDING', 'Pending'),
        ('PARTIAL', 'Partial'),
        ('COMPLETED', 'Completed'),
    ]
    
    fabric = models.ForeignKey(Fabric, on_delete=models.CASCADE, related_name='purchases')
    quantity = models.DecimalField(max_digits=10, decimal_places=2)
    price_per_meter = models.DecimalField(max_digits=10, decimal_places=2)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, editable=False)
    
    purchase_date = models.DateField(default=timezone.now)
    invoice_number = models.CharField(max_length=100, blank=True, null=True)
    supplier = models.CharField(max_length=200, blank=True, null=True)
    
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default='PENDING')
    paid_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    payment_date = models.DateField(blank=True, null=True)
    
    notes = models.TextField(blank=True, null=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='fabric_purchases')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-purchase_date']
    
    def save(self, *args, **kwargs):
        # Calculate total amount
        self.total_amount = self.quantity * self.price_per_meter
        
        # Update fabric stock for new purchases
        if not self.pk:
            # Update fabric stock
            self.fabric.stock_meters += self.quantity
            
            # Update average purchase price
            old_total = self.fabric.purchase_price * (self.fabric.stock_meters - self.quantity)
            new_total = self.total_amount
            total_quantity = self.fabric.stock_meters
            
            if total_quantity > 0:
                self.fabric.purchase_price = (old_total + new_total) / total_quantity
            
            self.fabric.save()
        
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.fabric.name} - {self.quantity}m (₹{self.total_amount})"
    
    @property
    def balance_amount(self):
        return self.total_amount - self.paid_amount


# ==================== MEASUREMENT MODEL ====================

class Measurement(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='measurements')
    tailor = models.ForeignKey(Tailor, on_delete=models.SET_NULL, null=True, related_name='taken_measurements')
    date_taken = models.DateTimeField(auto_now_add=True)
    
    # Body measurements
    chest = models.DecimalField(max_digits=5, decimal_places=2)
    waist = models.DecimalField(max_digits=5, decimal_places=2)
    hips = models.DecimalField(max_digits=5, decimal_places=2)
    shoulder = models.DecimalField(max_digits=5, decimal_places=2)
    sleeve_length = models.DecimalField(max_digits=5, decimal_places=2)
    sleeve_width = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    neck = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    shirt_length = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    pant_length = models.DecimalField(max_digits=5, decimal_places=2)
    thigh = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    knee = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    bottom = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    
    # Dress category and fabric
    dress_category = models.ForeignKey(DressCategory, on_delete=models.SET_NULL, null=True, blank=True)
    fabric_type = models.ForeignKey(FabricType, on_delete=models.SET_NULL, null=True, blank=True)
    fabric_quantity = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    # Fabric details
    lining_fabric = models.CharField(max_length=100, blank=True)
    buttons = models.CharField(max_length=100, blank=True)
    thread_color = models.CharField(max_length=50, blank=True)
    
    # Pricing
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Notes
    notes = models.TextField(blank=True)
    
    def __str__(self):
        return f"Measurements for {self.customer.name} - {self.date_taken.date()}"
    
    class Meta:
        ordering = ['-date_taken']


# ==================== ORDER MODEL ====================

class Order(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('MEASUREMENT', 'Measurement Taken'),
        ('CUTTING', 'Cutting'),
        ('STITCHING', 'Stitching'),
        ('QUALITY', 'Quality Check'),
        ('COMPLETED', 'Completed'),
        ('DELIVERED', 'Delivered'),
        ('CANCELLED', 'Cancelled')
    ]
    
    PAYMENT_STATUS = [
        ('PENDING', 'Pending'),
        ('PARTIAL', 'Partial'),
        ('COMPLETED', 'Completed')
    ]
    
    order_number = models.CharField(max_length=20, unique=True)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='orders')
    tailor = models.ForeignKey(Tailor, on_delete=models.SET_NULL, null=True, related_name='orders')
    measurement = models.OneToOneField(Measurement, on_delete=models.SET_NULL, null=True, blank=True, related_name='order')
    fabric = models.ForeignKey(Fabric, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders')
    
    dress_category = models.ForeignKey(DressCategory, on_delete=models.SET_NULL, null=True, blank=True)
    fabric_type = models.ForeignKey(FabricType, on_delete=models.SET_NULL, null=True, blank=True)
    fabric_quantity = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    
    order_date = models.DateTimeField(auto_now_add=True)
    delivery_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default='PENDING')
    
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    advance_payment = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=0)  # Fixed: removed underscore
    tax = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_orders')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    @property
    def balance_amount(self):
        return self.total_amount - self.advance_payment - self.discount + self.tax
    
    @property
    def is_overdue(self):
        return self.delivery_date < timezone.now().date() and self.status not in ['DELIVERED', 'CANCELLED']
    
    def save(self, *args, **kwargs):
        if not self.order_number:
            last_order = Order.objects.all().order_by('-id').first()
            if last_order:
                last_number = int(last_order.order_number.split('-')[-1])
                new_number = last_number + 1
            else:
                new_number = 1
            self.order_number = f"ORD-{timezone.now().strftime('%Y%m')}-{str(new_number).zfill(4)}"
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.order_number} - {self.customer.name}"
    
# ==================== PAYMENT MODEL ====================

class Payment(models.Model):
    PAYMENT_METHODS = [
        ('CASH', 'Cash'),
        ('CARD', 'Credit/Debit Card'),
        ('UPI', 'UPI'),
        ('BANK', 'Bank Transfer'),
        ('CHEQUE', 'Cheque')
    ]
    
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS)
    transaction_id = models.CharField(max_length=100, blank=True)
    payment_date = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)
    received_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='received_payments')
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Update order payment status
        total_paid = sum(p.amount for p in self.order.payments.all())
        if total_paid >= self.order.total_amount:
            self.order.payment_status = 'COMPLETED'
        elif total_paid > 0:
            self.order.payment_status = 'PARTIAL'
        self.order.advance_payment = total_paid
        self.order.save()
    
    def __str__(self):
        return f"Payment of ₹{self.amount} for {self.order.order_number}"


# ==================== NOTIFICATION MODEL ====================

class Notification(models.Model):
    NOTIFICATION_TYPES = [
        ('ORDER', 'New Order'),
        ('MEASUREMENT', 'Measurement Taken'),
        ('PAYMENT', 'Payment Received'),
        ('DELIVERY', 'Delivery Due'),
        ('STATUS', 'Status Update'),
        ('ACCOUNT', 'Account Update')
    ]
    
    tailor = models.ForeignKey(Tailor, on_delete=models.CASCADE, null=True, blank=True)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, null=True, blank=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    order = models.ForeignKey(Order, on_delete=models.CASCADE, null=True, blank=True)
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.get_notification_type_display()} - {self.created_at}"
    
    class Meta:
        ordering = ['-created_at']


# ==================== MEASUREMENT PROCESS MODEL ====================

class MeasurementProcess(models.Model):
    """Track the progress of measurement through different stages"""
    measurement = models.ForeignKey(Measurement, on_delete=models.CASCADE, related_name='processes')
    stage = models.CharField(max_length=50, choices=[
        ('PATTERN', 'Pattern Making'),
        ('CUTTING', 'Fabric Cutting'),
        ('STITCHING', 'Stitching'),
        ('EMBROIDERY', 'Embroidery'),
        ('FITTING', 'Fitting'),
        ('ALTERATION', 'Alteration'),
        ('FINISHING', 'Finishing'),
        ('QUALITY', 'Quality Check'),
    ])
    status = models.CharField(max_length=20, choices=[
        ('PENDING', 'Pending'),
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
        ('ON_HOLD', 'On Hold'),
    ], default='PENDING')
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True, null=True)
    assigned_to = models.ForeignKey(Tailor, on_delete=models.SET_NULL, null=True, blank=True)
    
    class Meta:
        ordering = ['stage']
    
    def __str__(self):
        return f"{self.measurement.id} - {self.stage}"