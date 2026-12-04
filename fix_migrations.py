# fix_migrations.py
import os
import django
import subprocess

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Style.settings')
django.setup()

def run_command(command):
    print(f"Running: {command}")
    result = subprocess.run(command, shell=True, capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print(f"Error: {result.stderr}")
    return result

print("="*60)
print("FIXING MIGRATIONS")
print("="*60)

# Step 1: Show current migrations
print("\n1. Current migration state:")
run_command("python manage.py showmigrations")

# Step 2: Backup data
print("\n2. Creating backup...")
run_command("python manage.py dumpdata > backup_before_fix.json")

# Step 3: Reset stitch_style migrations
print("\n3. Resetting stitch_style migrations...")
run_command("python manage.py migrate stitch_style zero")

# Step 4: Delete migration files
print("\n4. Deleting migration files...")
migrations_dir = "stitch_style/migrations"
if os.path.exists(migrations_dir):
    for file in os.listdir(migrations_dir):
        if file.endswith(".py") and file != "__init__.py":
            os.remove(os.path.join(migrations_dir, file))
            print(f"   Deleted: {file}")

# Step 5: Create new migrations
print("\n5. Creating new migrations...")
run_command("python manage.py makemigrations stitch_style")

# Step 6: Apply migrations
print("\n6. Applying migrations...")
run_command("python manage.py migrate")

print("\n" + "="*60)
print("MIGRATIONS FIXED!")
print("="*60)
print("\nNext steps:")
print("1. Run: python manage.py createsuperuser")
print("2. Run: python manage.py runserver")