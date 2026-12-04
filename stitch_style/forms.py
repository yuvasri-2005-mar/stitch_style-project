from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import *

# ==================== CUSTOMER FORMS ====================

class CustomerRegistrationForm(UserCreationForm):
    name = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={'placeholder': 'Full Name'}))
    phone = forms.CharField(max_length=15, required=True, widget=forms.TextInput(attrs={'placeholder': '10-digit mobile number'}))
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'placeholder': 'email@example.com'}))
    address = forms.CharField(widget=forms.Textarea(attrs={'rows': 3, 'placeholder': 'Complete address'}), required=True)
    gender = forms.ChoiceField(choices=Customer.GENDER_CHOICES, required=True)
    
    class Meta:
        model = User
        fields = ['username', 'name', 'phone', 'email', 'address', 'gender', 'password1', 'password2']
    
    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if not phone.isdigit() or len(phone) != 10:
            raise forms.ValidationError('Please enter a valid 10-digit mobile number')
        return phone
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('Email already exists')
        return email
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['name'].split()[0] if self.cleaned_data['name'] else ''
        user.last_name = ' '.join(self.cleaned_data['name'].split()[1:]) if len(self.cleaned_data['name'].split()) > 1 else ''
        
        if commit:
            user.save()
        return user


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ['name', 'phone', 'email', 'address', 'gender']
        widgets = {
            'address': forms.Textarea(attrs={'rows': 3}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs['class'] = 'form-control'


# ==================== TAILOR FORMS ====================

class TailorRegistrationForm(UserCreationForm):
    name = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={'placeholder': 'Full Name'}))
    phone = forms.CharField(max_length=15, required=True, widget=forms.TextInput(attrs={'placeholder': '10-digit mobile number'}))
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'placeholder': 'email@example.com'}))
    address = forms.CharField(widget=forms.Textarea(attrs={'rows': 3, 'placeholder': 'Complete address'}), required=True)
    specialization = forms.ChoiceField(choices=Tailor.SPECIALIZATION_CHOICES, required=True)
    salary = forms.DecimalField(max_digits=10, decimal_places=2, required=True, widget=forms.NumberInput(attrs={'placeholder': 'Monthly salary expectation'}))
    
    class Meta:
        model = User
        fields = ['username', 'name', 'phone', 'email', 'address', 'specialization', 'salary', 'password1', 'password2']
    
    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if not phone.isdigit() or len(phone) != 10:
            raise forms.ValidationError('Please enter a valid 10-digit mobile number')
        return phone
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('Email already exists')
        return email
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['name'].split()[0] if self.cleaned_data['name'] else ''
        user.last_name = ' '.join(self.cleaned_data['name'].split()[1:]) if len(self.cleaned_data['name'].split()) > 1 else ''
        
        if commit:
            user.save()
        return user


class TailorForm(forms.ModelForm):
    class Meta:
        model = Tailor
        fields = ['name', 'phone', 'email', 'address', 'specialization', 'salary', 'joining_date', 'is_active']
        widgets = {
            'joining_date': forms.DateInput(attrs={'type': 'date'}),
            'address': forms.Textarea(attrs={'rows': 3}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs['class'] = 'form-control'


# ==================== ORDER FORMS ====================

class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['customer', 'tailor', 'fabric', 'dress_category', 'fabric_type', 'fabric_quantity',
                  'delivery_date', 'status', 'total_amount', 'advance_payment', 'discount', 'tax', 'notes']
        widgets = {
            'delivery_date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 3}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs['class'] = 'form-control'
        self.fields['fabric'].required = False
        self.fields['dress_category'].required = False
        self.fields['fabric_type'].required = False


# ==================== MEASUREMENT FORMS ====================

class MeasurementForm(forms.ModelForm):
    class Meta:
        model = Measurement
        fields = ['chest', 'waist', 'hips', 'shoulder', 'sleeve_length', 'sleeve_width',
                  'neck', 'shirt_length', 'pant_length', 'thigh', 'knee', 'bottom',
                  'dress_category', 'fabric_type', 'fabric_quantity', 'lining_fabric',
                  'buttons', 'thread_color', 'price', 'notes']
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 3}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs['class'] = 'form-control'
        # Make optional fields not required
        self.fields['sleeve_width'].required = False
        self.fields['neck'].required = False
        self.fields['shirt_length'].required = False
        self.fields['thigh'].required = False
        self.fields['knee'].required = False
        self.fields['bottom'].required = False
        self.fields['dress_category'].required = False
        self.fields['fabric_type'].required = False
        self.fields['lining_fabric'].required = False
        self.fields['buttons'].required = False
        self.fields['thread_color'].required = False


# ==================== FABRIC FORMS ====================
class FabricForm(forms.ModelForm):
    class Meta:
        model = Fabric
        fields = ['name', 'fabric_type', 'color', 'color_code', 'stock_meters',
                  'purchase_price', 'selling_price', 'min_stock_level',
                  'description', 'care_instructions', 'is_active']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
            'care_instructions': forms.Textarea(attrs={'rows': 2}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs['class'] = 'form-control'
        self.fields['stock_meters'].required = False
        self.fields['stock_meters'].initial = 0
        self.fields['purchase_price'].required = True
        self.fields['selling_price'].required = True
    
    def clean(self):
        cleaned_data = super().clean()
        purchase_price = cleaned_data.get('purchase_price')
        selling_price = cleaned_data.get('selling_price')
        
        if purchase_price and selling_price and selling_price < purchase_price:
            raise forms.ValidationError(
                "Selling price should be greater than purchase price to ensure profit."
            )
        return cleaned_data


class FabricPurchaseForm(forms.ModelForm):
    class Meta:
        model = FabricPurchase
        fields = ['fabric', 'quantity', 'price_per_meter', 'purchase_date',
                  'invoice_number', 'supplier', 'payment_status', 'paid_amount',
                  'payment_date', 'notes']
        widgets = {
            'purchase_date': forms.DateInput(attrs={'type': 'date'}),
            'payment_date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 2}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs['class'] = 'form-control'
        self.fields['paid_amount'].initial = 0
        self.fields['fabric'].widget = forms.HiddenInput()  # Hide fabric field as it's passed via URL


# ==================== PAYMENT FORMS ====================

class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ['amount', 'payment_method', 'transaction_id', 'notes']
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 2}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs['class'] = 'form-control'
        self.fields['transaction_id'].required = False


# ==================== MEASUREMENT PROCESS FORM ====================

class MeasurementProcessForm(forms.ModelForm):
    class Meta:
        model = MeasurementProcess
        fields = ['stage', 'status', 'notes', 'assigned_to']
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 2}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs['class'] = 'form-control'