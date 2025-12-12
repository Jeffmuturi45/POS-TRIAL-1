URBAN LUXE POS

A modern, web-based Point of Sale (POS) system built for URBAN LUXE, a shoe shop.
Built with Django, TailwindCSS, and MySQL, featuring a sleek and customizable interface for managing products, sales, stock, and reports.

Features
Core Features

User Authentication: Secure login/logout with session management, avatar support, and role-based access (Admin, Cashier).

Dashboard: Displays key sales metrics, recent sales, and low stock alerts.

Products Module:

Add/edit products with images

Select sizes (predefined in admin)

Update prices and stock

Bulk import products via Excel

Sales POS Screen:

Search and filter products

Add to cart, update quantities, remove items

Checkout with payment method (Cash, MPESA, Bank)

Auto stock reduction

Receipts: Printable and downloadable PDF receipts, saved in the database for reference.

Reports: Daily, weekly, and monthly sales reports with filter options.

Theme Customization: Admin can update primary colors, sidebar colors, logos, and toggle dark/light mode.

Avatar Support: Users can upload profile avatars displayed on the navbar and dashboard.

Future / Optional Features

Low stock notifications

Hold/resume sales

Favorites / quick-add items

Detailed analytics with charts

Lock screen mode

Multi-theme dashboards

Activity log / audit trail

Smart restock suggestions

Tech Stack

Backend: Django (Python)

Database: MySQL

Frontend: HTML, TailwindCSS, FontAwesome

Libraries / Tools: Pillow, OpenPyXL, Django Crispy Forms

Installation Guide (Development)
1. Clone Repository
git clone <your-repo-url>
cd urban_luxe_pos

2. Create & Activate Virtual Environment
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python -m venv venv
source venv/bin/activate

3. Install Dependencies
pip install --upgrade pip
pip install django mysqlclient pillow django-crispy-forms openpyxl

4. Configure Database

Install MySQL locally or use a remote server

Update settings.py with MySQL credentials:

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'urban_luxe_db',
        'USER': 'your_user',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}

5. Migrate Database
python manage.py makemigrations
python manage.py migrate

6. Create Superuser
python manage.py createsuperuser

7. Run Development Server
python manage.py runserver


Access the POS at: http://127.0.0.1:8000/

Project Structure
urban_luxe/
 ├── accounts/        # User auth, profile, avatars
 ├── products/        # Product management, images, sizes
 ├── sales/           # POS screen, cart, checkout, receipts
 ├── reports/         # Sales and stock reports
 ├── theme/           # Theme customization
 ├── templates/       # HTML templates
 ├── static/          # TailwindCSS, JS, images, fonts
 ├── media/           # Product images, avatars
 ├── urban_luxe/      # Django settings and project configs
 └── manage.py

Key Notes

Media files: Product images and avatars are stored in /media/

Theme customization: Admin can change colors, logos, dark/light mode

Security: Dashboard requires login to perform any action; sessions auto-logout after inactivity

Deployment

Connect GitHub repository to Render

Configure environment variables (Django SECRET_KEY, MySQL credentials)

Deploy to Render

The system will be live for your sister to use on her device

Contributing

Fork the repository

Create a new branch (git checkout -b feature-name)

Make your changes

Commit (git commit -m "Add feature")

Push (git push origin feature-name)

Create a pull request

License

This project is for personal/business use by URBAN LUXE.
Do not redistribute without permission.

Contact

Project Owner / Developer: Jeff Muturi

Email: [optional]

Instagram / WhatsApp: [optional]
