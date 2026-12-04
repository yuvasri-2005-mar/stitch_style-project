# fix_tailors.py
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Style.settings')
django.setup()

from stitch_style.models import Tailor
from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password

def fix_all_tailors():
    print("="*60)
    print("FIXING ALL TAILOR ACCOUNTS")
    print("="*60)
    
    # Fix all tailors
    tailors = Tailor.objects.all()
    print(f"\nFound {tailors.count()} tailors")
    
    for tailor in tailors:
        print(f"\n--- Processing: {tailor.name} (Username: {tailor.user.username}) ---")
        
        # Fix 1: Ensure tailor.is_active matches user.is_active
        if tailor.is_active != tailor.user.is_active:
            print(f"  Mismatch: tailor.is_active={tailor.is_active}, user.is_active={tailor.user.is_active}")
            # Set both to True
            tailor.is_active = True
            tailor.user.is_active = True
            print("  ✓ Fixed: Set both to True")
        else:
            print(f"  ✓ Status matches: both are {tailor.is_active}")
        
        # Fix 2: Ensure user has a usable password
        if not tailor.user.password or tailor.user.password.startswith('!'):
            print("  ⚠ User has invalid password")
            # Set a default password (you should change this)
            tailor.user.set_password('tailor123')
            print("  ✓ Set password to 'tailor123'")
        
        # Fix 3: Ensure email is set
        if not tailor.user.email:
            tailor.user.email = tailor.email
            print(f"  ✓ Set email to {tailor.email}")
        
        # Save both
        tailor.user.save()
        tailor.save()
        
        # Verify
        print(f"  ✓ Final state: tailor.is_active={tailor.is_active}, user.is_active={tailor.user.is_active}")
    
    print("\n" + "="*60)
    print("CREATING A NEW TEST TAILOR")
    print("="*60)
    
    # Create a brand new test tailor
    try:
        # Check if already exists
        if not User.objects.filter(username='newtailor').exists():
            user = User.objects.create_user(
                username='newtailor',
                password='newtailor123',
                email='newtailor@example.com',
                first_name='New',
                last_name='Tailor'
            )
            user.is_active = True
            user.save()
            
            tailor = Tailor.objects.create(
                user=user,
                name='New Tailor',
                phone='9876543210',
                email='newtailor@example.com',
                address='123 Tailor Street',
                specialization='ALL',
                salary=25000,
                joining_date=django.utils.timezone.now().date(),
                is_active=True
            )
            print(f"✓ Created new test tailor:")
            print(f"  Username: newtailor")
            print(f"  Password: newtailor123")
            print(f"  Name: New Tailor")
        else:
            print("✗ Username 'newtailor' already exists")
            
    except Exception as e:
        print(f"✗ Error creating test tailor: {e}")
    
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    
    # Final summary
    for tailor in Tailor.objects.all():
        print(f"\n{tailor.name}:")
        print(f"  Username: {tailor.user.username}")
        print(f"  Active: {tailor.is_active}")
        print(f"  Can login: {tailor.is_active and tailor.user.is_active}")

if __name__ == "__main__":
    fix_all_tailors()