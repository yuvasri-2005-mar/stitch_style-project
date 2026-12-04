# test_measurement_save.py
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Style.settings')
django.setup()

from stitch_style.models import Customer, Tailor, Measurement, DressCategory, FabricType
from django.contrib.auth.models import User

def test_measurement_creation():
    print("="*60)
    print("TESTING MEASUREMENT CREATION")
    print("="*60)
    
    # Check if we have dress categories
    dress_count = DressCategory.objects.count()
    print(f"Dress categories available: {dress_count}")
    if dress_count == 0:
        print("❌ No dress categories found! Please add dress categories first.")
    else:
        print("✅ Dress categories exist")
    
    # Check if we have fabric types
    fabric_count = FabricType.objects.count()
    print(f"Fabric types available: {fabric_count}")
    if fabric_count == 0:
        print("❌ No fabric types found! Please add fabric types first.")
    else:
        print("✅ Fabric types exist")
    
    # Check if we have customers
    customer_count = Customer.objects.count()
    print(f"Customers available: {customer_count}")
    
    # Check if we have tailors
    tailor_count = Tailor.objects.count()
    print(f"Tailors available: {tailor_count}")
    
    print("\n" + "="*60)
    print("RECOMMENDATIONS")
    print("="*60)
    
    if dress_count == 0 or fabric_count == 0:
        print("\nTo add dress categories and fabric types:")
        print("1. Run: python manage.py shell")
        print("2. Copy and paste the code from add_dress_data.py")
    
    if customer_count == 0:
        print("\nNo customers found. Add a customer first.")
    
    if tailor_count == 0:
        print("\nNo tailors found. Add a tailor first.")

if __name__ == "__main__":
    test_measurement_creation()