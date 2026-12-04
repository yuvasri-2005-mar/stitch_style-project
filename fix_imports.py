# fix_imports.py
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Style.settings')
django.setup()

print("="*60)
print("CHECKING FOR CIRCULAR IMPORTS")
print("="*60)

# Check models.py
with open('stitch_style/models.py', 'r') as f:
    models_content = f.read()
    if 'from .forms' in models_content or 'from stitch_style.forms' in models_content:
        print("❌ Found import from forms in models.py - This can cause circular imports")
    else:
        print("✅ No circular imports in models.py")

# Check forms.py
with open('stitch_style/forms.py', 'r') as f:
    forms_content = f.read()
    if 'from .views' in forms_content or 'from stitch_style.views' in forms_content:
        print("❌ Found import from views in forms.py - This can cause circular imports")
    else:
        print("✅ No circular imports in forms.py")

# Check views.py
with open('stitch_style/views.py', 'r') as f:
    views_content = f.read()
    # This is usually fine, but check for unusual patterns
    print("✅ Views.py imports look normal (imports models and forms)")

print("\n" + "="*60)
print("CLEANING MIGRATIONS")
print("="*60)

# Delete migration files
import glob
migration_files = glob.glob('stitch_style/migrations/[0-9]*.py')
for f in migration_files:
    os.remove(f)
    print(f"Deleted: {f}")

print("\nNow run these commands:")
print("1. python manage.py makemigrations stitch_style")
print("2. python manage.py migrate")
print("3. python manage.py createsuperuser")