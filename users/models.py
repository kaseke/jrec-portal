from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _
from django.db import models
from django_countries.fields import CountryField


# =============================
# Base Entities
# =============================
class BaseEntity(models.Model):
    created_date = models.DateTimeField(auto_now=True)
    updated_date = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class BaseEntityWithName(BaseEntity):
    name = models.CharField(max_length=255, blank=False, null=True)

    class Meta:
        abstract = True


# =============================
# Address & Contact Details
# =============================
class Address(models.Model):
    line_1 = models.CharField(_("Street"), max_length=255, null=True, blank=True)
    line_2 = models.CharField(_("Line 2"), max_length=255, null=True, blank=True)
    line_3 = models.CharField(_("Line 3"), max_length=255, null=True, blank=True)

    def __str__(self):
        return f"{self.line_1 or ''} {self.line_2 or ''} {self.line_3 or ''}".strip()


class ContactDetails(models.Model):
    address = models.OneToOneField(to=Address, on_delete=models.CASCADE, null=True, blank=True)
    telephone_number = models.CharField(_("Telephone Number"), max_length=20, null=True, blank=True)
    mobile_number = models.CharField(_("Mobile Phone Number"), max_length=20, null=True, blank=True)

    def __str__(self):
        return f"{self.mobile_number or self.telephone_number or 'No Contact'}"


# =============================
# Country, Institution, Faculty, Department
# =============================
class Country(BaseEntityWithName):
    code = models.CharField(_("Country Code"), max_length=10, null=True, blank=True)

    def __str__(self):
        return self.name or ""


class Institution(BaseEntity):
    name = models.CharField(_("Name"), max_length=255, null=True, unique=True)
    country = models.ForeignKey(Country, on_delete=models.CASCADE, null=True, blank=True)

    def __str__(self):
        return self.name or ""


class Faculty(BaseEntityWithName):
    def __str__(self):
        return self.name or ""


class Department(BaseEntityWithName):
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE, null=True, blank=True)

    def __str__(self):
        return self.name or ""


# =============================
# Custom User
# =============================
class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ('Researcher', 'Researcher'),
        ('Administrators', 'Administrators'),
        ('Reviewers', 'Reviewers'),
    ]

    contact_details = models.ForeignKey(ContactDetails, on_delete=models.CASCADE, null=True, blank=True)

    # Extra fields expected by forms
    Title = models.CharField(max_length=50, blank=True, null=True)
    InvestigatorName = models.CharField(max_length=50, blank=True, null=True)
    InvestigatorSurname = models.CharField(max_length=50, blank=True, null=True)

    Faculty = models.CharField(max_length=100, blank=True, null=True)
    Department = models.CharField(max_length=100, blank=True, null=True)
    Unit = models.CharField(max_length=100, blank=True, null=True)

    Address = models.TextField(blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    phone2 = models.CharField(max_length=20, blank=True, null=True)

    country = CountryField(blank_label="(select country)", blank=True, null=True)
    Institution = models.ForeignKey(Institution, on_delete=models.SET_NULL, null=True, blank=True)

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='Researcher')
    is_approved = models.BooleanField(default=False)  # Admin must confirm promotion

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

    
