# reset_migrations.py
import os
import django
import shutil

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Style.settings')
django.setup()

from django.db import connection
from django.contrib.contenttypes.models import ContentType

print("="*60)
print("RESETTING MIGRATIONS")
print("="*60)

# Step 1: Backup data
print("\n1. Creating backup...")
os.system('python manage.py dumpdata > backup_before_reset.json')
print("✓ Backup created: backup_before_reset.json")

# Step 2: Reset migrations for stitch_style
print("\n2. Resetting stitch_style migrations...")
os.system('python manage.py migrate stitch_style zero')
print("✓ Migrations reset")

# Step 3: Delete migration files
print("\n3. Deleting migration files...")
migrations_dir = 'stitch_style/migrations'
if os.path.exists(migrations_dir):
    for file in os.listdir(migrations_dir):
        if file.endswith('.py') and file != '__init__.py':
            os.remove(os.path.join(migrations_dir, file))
            print(f"   Deleted: {file}")
print("✓ Migration files deleted")

# Step 4: Create new migrations
print("\n4. Creating new migrations...")
os.system('python manage.py makemigrations stitch_style')
print("✓ New migrations created")

# Step 5: Apply migrations
print("\n5. Applying migrations...")
os.system('python manage.py migrate')
print("✓ Migrations applied")

print("\n" + "="*60)
print("RESET COMPLETE!")
print("="*60)
print("\nNext steps:")
print("1. Check if data needs to be restored: python manage.py loaddata backup_before_reset.json")
print("2. Run server: python manage.py runserver")