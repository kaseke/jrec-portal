# users/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.models import Group
from django_countries.widgets import CountrySelectWidget

from users.models import CustomUser, ContactDetails, Country, Institution, Faculty, Address

# ================================
# Register other models
# ================================
admin.site.register(ContactDetails)
admin.site.register(Country)
admin.site.register(Institution)
admin.site.register(Faculty)
admin.site.register(Address)

# ================================
# Custom admin for CustomUser
# ================================
@admin.register(CustomUser)
class CustomUserAdmin(BaseUserAdmin):
    list_display = ('username', 'InvestigatorName', 'InvestigatorSurname', 'email', 'role', 'is_staff', 'is_active')
    list_filter = ('role', 'is_staff', 'is_active', 'groups')
    search_fields = ('username', 'InvestigatorName', 'InvestigatorSurname', 'email')
    ordering = ('username',)
    actions = ['promote_to_supervisors', 'promote_to_reviewers', 'activate_users']

    # Fieldsets for viewing/editing users
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        (_('Personal info'), {
            'fields': (
                'InvestigatorName', 'InvestigatorSurname', 'email', 'phone',
                'country', 'Institution', 'Faculty', 'Department', 'Unit', 'Address'
            ),
        }),
        (_('Permissions'), {'fields': ('role', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        (_('Important dates'), {'fields': ('last_login',)}),
    )

    # Fieldsets when adding new users
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'username', 'InvestigatorName', 'InvestigatorSurname', 'email',
                'password1', 'password2', 'role', 'is_active', 'is_staff'
            )
        }),
    )

    def save_model(self, request, obj, form, change):
        # Default new users to 'Researchers' if no role is set
        if not obj.pk and not obj.role:
            obj.role = 'Researchers'
        super().save_model(request, obj, form, change)

    # ================================
    # Admin actions
    # ================================
    def promote_to_supervisors(self, request, queryset):
        updated = queryset.update(role='Administrators')
        self.message_user(request, f"{updated} user(s) promoted to Administrator.")
    promote_to_supervisors.short_description = "Promote selected users to Administrator"

    def promote_to_reviewers(self, request, queryset):
        updated = queryset.update(role='Reviewers')
        self.message_user(request, f"{updated} user(s) promoted to Reviewers.")
    promote_to_reviewers.short_description = "Promote selected users to Reviewers"

    def activate_users(self, request, queryset):
        updated = queryset.filter(is_active=False).update(is_active=True)
        self.message_user(request, f"{updated} user(s) activated successfully.")
    activate_users.short_description = "Activate selected inactive users"
