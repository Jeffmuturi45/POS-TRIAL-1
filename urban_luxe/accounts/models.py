from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils.translation import gettext_lazy as _


class UserManager(BaseUserManager):
    """Custom manager for User model with role-based creation methods"""

    def create_user(self, username, email=None, password=None, **extra_fields):
        """Create a regular user"""
        if not username:
            raise ValueError('The Username field must be set')
        email = self.normalize_email(email) if email else None
        user = self.model(username=username, email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, email=None, password=None, **extra_fields):
        """Create a superuser (admin)"""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('role', 'admin')

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(username, email, password, **extra_fields)

    def create_cashier(self, username, email=None, password=None, **extra_fields):
        """Create a cashier user"""
        extra_fields.setdefault('role', 'cashier')
        extra_fields.setdefault('is_staff', True)  # Cashiers are staff
        extra_fields.setdefault('is_superuser', False)

        user = self.create_user(username, email, password, **extra_fields)
        return user


class User(AbstractUser):
    """Custom User model with additional fields for URBAN LUXE POS"""

    ROLE_CHOICES = [
        ('admin', 'Administrator'),
        ('cashier', 'Cashier'),
    ]

    avatar = models.ImageField(
        upload_to='avatars/',
        blank=True,
        null=True,
        help_text='User profile picture'
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='admin',  # Default to admin for safety
        help_text='User role in the system'
    )

    phone_number = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        help_text='Contact phone number'
    )

    address = models.TextField(
        blank=True,
        null=True,
        help_text='User address'
    )

    # Cashier specific permissions (can be managed by admin)
    can_view_reports = models.BooleanField(
        default=True, help_text='Can view sales reports')
    can_manage_products = models.BooleanField(
        default=False, help_text='Can add/edit products')
    can_manage_stock = models.BooleanField(
        default=False, help_text='Can update stock levels')
    can_manage_users = models.BooleanField(
        default=False, help_text='Can manage other users')
    can_view_analytics = models.BooleanField(
        default=False, help_text='Can view detailed analytics')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    # Add related_name to avoid clashes
    groups = models.ManyToManyField(
        'auth.Group',
        verbose_name=_('groups'),
        blank=True,
        help_text=_(
            'The groups this user belongs to. A user will get all permissions '
            'granted to each of their groups.'
        ),
        related_name="urban_luxe_user_set",
        related_query_name="user",
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name=_('user permissions'),
        blank=True,
        help_text=_('Specific permissions for this user.'),
        related_name="urban_luxe_user_set",
        related_query_name="user",
    )

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

    @property
    def full_name(self):
        """Return full name or username if name fields are empty"""
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.username

    @property
    def is_admin(self):
        """Check if user is admin"""
        return self.role == 'admin' or self.is_superuser

    @property
    def is_cashier(self):
        """Check if user is cashier"""
        return self.role == 'cashier'

    def save(self, *args, **kwargs):
        # Ensure admins have all permissions
        if self.is_admin:
            self.is_staff = True
            self.is_superuser = True
            self.can_view_reports = True
            self.can_manage_products = True
            self.can_manage_stock = True
            self.can_manage_users = True
            self.can_view_analytics = True
        elif self.is_cashier:
            self.is_staff = True  # Cashiers can access admin interface
            self.is_superuser = False

        super().save(*args, **kwargs)

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-date_joined']
