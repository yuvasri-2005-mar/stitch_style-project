# fix_models.py
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Style.settings')
django.setup()

from django.db import connection
from django.contrib.auth.models import User
from stitch_style.models import Measurement, DressCategory, FabricType

print("="*60)
print("FIXING DATABASE MODELS")
print("="*60)

# Check for duplicate Measurement class issues
try:
    # Test if Measurement model works
    Measurement.objects.first()
    print("✓ Measurement model is working")
except Exception as e:
    print(f"✗ Measurement model error: {e}")

# Create default dress categories
categories = [
    {'name': 'SHIRT', 'base_price': 500},
    {'name': 'PANT', 'base_price': 600},
    {'name': 'SUIT', 'base_price': 3000},
    {'name': 'KURTA', 'base_price': 800},
    {'name': 'SHERWANI', 'base_price': 5000},
    {'name': 'BLAZER', 'base_price': 3500},
    {'name': 'COAT', 'base_price': 4000},
    {'name': 'ETHNIC', 'base_price': 1200},
    {'name': 'WESTERN', 'base_price': 1500},
    {'name': 'OTHER', 'base_price': 1000},
]

for cat in categories:
    obj, created = DressCategory.objects.get_or_create(
        name=cat['name'],
        defaults={'base_price': cat['base_price']}
    )
    print(f"{'✓ Created' if created else '✓ Already exists'}: Dress category {obj.get_name_display()}")

# Create default fabric types
fabrics = [
    {'name': 'COTTON', 'price_multiplier': 1.0},
    {'name': 'SILK', 'price_multiplier': 2.5},
    {'name': 'LINEN', 'price_multiplier': 1.8},
    {'name': 'WOOL', 'price_multiplier': 2.0},
    {'name': 'POLYESTER', 'price_multiplier': 0.8},
    {'name': 'BLEND', 'price_multiplier': 1.2},
    {'name': 'DENIM', 'price_multiplier': 1.3},
    {'name': 'VELVET', 'price_multiplier': 3.0},
    {'name': 'CHIFFON', 'price_multiplier': 1.5},
    {'name': 'SATIN', 'price_multiplier': 1.6},
    {'name': 'OTHER', 'price_multiplier': 1.0},
]

for fab in fabrics:
    obj, created = FabricType.objects.get_or_create(
        name=fab['name'],
        defaults={'price_multiplier': fab['price_multiplier']}
    )
    print(f"{'✓ Created' if created else '✓ Already exists'}: Fabric type {obj.get_name_display()}")

print("\n" + "="*60)
print("FIX COMPLETE!")
print("="*60)
print("\nNext steps:")
print("1. Run: python manage.py runserver")
print("2. Login to admin panel at http://127.0.0.1:8000/admin/")
print("3. Verify DressCategory and FabricType models are visible")