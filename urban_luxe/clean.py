#!/usr/bin/env python
import os
import sys
import subprocess
import shutil


def run_command(command):
    """Run a shell command"""
    print(f"Running: {command}")
    result = subprocess.run(command, shell=True,
                            capture_output=True, text=True)
    if result.stdout:
        print(f"Output: {result.stdout}")
    if result.stderr:
        print(f"Error: {result.stderr}")
    return result


def clean_setup():
    print("=" * 60)
    print("URBAN LUXE POS - Clean SQLite Setup")
    print("=" * 60)

    # Step 1: Remove existing database
    print("\n1. Removing existing database...")
    db_file = 'db.sqlite3'
    if os.path.exists(db_file):
        os.remove(db_file)
        print(f"Removed: {db_file}")
    else:
        print(f"Database file not found: {db_file}")

    # Step 2: Clean migration files
    print("\n2. Cleaning migration files...")
    migration_dirs = [
        'accounts/migrations',
        'products/migrations',
        'sales/migrations',
        'reports/migrations',
        'theme/migrations',
    ]

    for dir_path in migration_dirs:
        if os.path.exists(dir_path):
            # Remove all .py files except __init__.py
            for file in os.listdir(dir_path):
                if file.endswith('.py') and file != '__init__.py':
                    file_path = os.path.join(dir_path, file)
                    os.remove(file_path)
                    print(f"Removed: {file_path}")

    # Step 3: Remove pycache directories
    print("\n3. Removing pycache directories...")
    for root, dirs, files in os.walk('.'):
        if '__pycache__' in dirs:
            pycache_path = os.path.join(root, '__pycache__')
            shutil.rmtree(pycache_path)
            print(f"Removed: {pycache_path}")

    # Step 4: Create migrations
    print("\n4. Creating migrations...")
    result = run_command("python manage.py makemigrations")
    if result.returncode != 0:
        print("Failed to create migrations.")
        return False

    # Step 5: Apply migrations
    print("\n5. Applying migrations...")
    result = run_command("python manage.py migrate")
    if result.returncode != 0:
        print("Failed to apply migrations.")
        return False

    # Step 6: Create superuser (non-interactive)
    print("\n6. Creating superuser...")
    superuser_script = '''
from django.contrib.auth import get_user_model
import os

User = get_user_model()

# Delete existing superusers if any
User.objects.filter(is_superuser=True).delete()

# Create new superuser
user = User.objects.create_superuser(
    username='admin',
    email='admin@urbanluxe.com',
    password='admin123',
    role='admin'
)
print(f"Superuser created: {user.username}")
'''

    with open('create_superuser.py', 'w') as f:
        f.write(superuser_script)

    result = run_command("python manage.py shell < create_superuser.py")
    os.remove('create_superuser.py')

    # Step 7: Seed data
    print("\n7. Seeding initial data...")
    result = run_command("python manage.py seed_data")
    if result.returncode != 0:
        print("Note: seed_data command might need to be created first")
        # Create seed_data command if it doesn't exist
        print("Creating seed data directly...")
        create_seed_data()

    print("\n" + "=" * 60)
    print("Setup completed successfully!")
    print("\nLogin Credentials:")
    print("Username: admin")
    print("Password: admin123")
    print("\nRun server: python manage.py runserver")
    print("=" * 60)
    return True


def create_seed_data():
    """Create seed data directly if command doesn't exist"""
    seed_script = '''
from products.models import Size, Color, Category, Brand, Material

# Create sizes
us_sizes = [
    ('5', 5, 10),
    ('6', 6, 20),
    ('7', 7, 30),
    ('8', 8, 40),
    ('9', 9, 50),
    ('10', 10, 60),
    ('11', 11, 70),
    ('12', 12, 80),
    ('13', 13, 90),
]

for name, value, order in us_sizes:
    Size.objects.get_or_create(
        name=name,
        system='US',
        defaults={'value': value, 'order': order, 'is_active': True}
    )
print(f"Created {len(us_sizes)} US sizes")

# Create colors
colors = [
    ('Black', '#000000'),
    ('White', '#FFFFFF'),
    ('Red', '#FF0000'),
    ('Blue', '#0000FF'),
    ('Green', '#008000'),
    ('Brown', '#A52A2A'),
    ('Gray', '#808080'),
    ('Navy', '#000080'),
    ('Beige', '#F5F5DC'),
    ('Burgundy', '#800020'),
]

for name, hex_code in colors:
    Color.objects.get_or_create(
        name=name,
        defaults={'hex_code': hex_code, 'is_active': True}
    )
print(f"Created {len(colors)} colors")

# Create categories
categories = [
    'Sneakers',
    'Running Shoes',
    'Casual Shoes',
    'Formal Shoes',
    'Boots',
    'Sandals',
    'Sports Shoes',
]

for name in categories:
    Category.objects.get_or_create(name=name)
print(f"Created {len(categories)} categories")

# Create brands
brands = [
    'Nike',
    'Adidas',
    'Puma',
    'Reebok',
    'Converse',
    'Vans',
]

for name in brands:
    Brand.objects.get_or_create(
        name=name,
        defaults={'is_active': True}
    )
print(f"Created {len(brands)} brands")

# Create materials
materials = [
    'Leather',
    'Suede',
    'Canvas',
    'Mesh',
    'Rubber',
    'Synthetic',
]

for name in materials:
    Material.objects.get_or_create(
        name=name,
        defaults={'is_active': True}
    )
print(f"Created {len(materials)} materials")

print("Seed data created successfully!")
'''

    with open('seed_direct.py', 'w') as f:
        f.write(seed_script)

    run_command("python manage.py shell < seed_direct.py")
    os.remove('seed_direct.py')


if __name__ == "__main__":
    clean_setup()
