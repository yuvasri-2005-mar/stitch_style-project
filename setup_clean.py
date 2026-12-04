# setup_clean.py
import subprocess
import sys

def run_command(command):
    print(f"Running: {command}")
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=30)
        print(result.stdout)
        if result.stderr:
            print(f"Error: {result.stderr}")
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        print(f"Command timed out: {command}")
        return False

print("="*60)
print("CLEAN SETUP FOR STITCH & STYLE")
print("="*60)

# Step 1: Check Python
print("\n1. Checking Python...")
py_version = subprocess.run("python --version", shell=True, capture_output=True, text=True)
print(py_version.stdout)

# Step 2: Upgrade pip
print("\n2. Upgrading pip...")
run_command("python -m pip install --upgrade pip")

# Step 3: Install Django
print("\n3. Installing Django...")
run_command("python -m pip install django")

# Step 4: Install Pillow
print("\n4. Installing Pillow...")
run_command("python -m pip install pillow")

# Step 5: Install crispy forms
print("\n5. Installing crispy forms...")
run_command("python -m pip install django-crispy-forms crispy-bootstrap5")

# Step 6: Verify installations
print("\n6. Verifying installations...")
run_command("pip list")

print("\n" + "="*60)
print("SETUP COMPLETE!")
print("="*60)
print("\nNow run: python manage.py runserver")