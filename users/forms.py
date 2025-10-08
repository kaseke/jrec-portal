# users/forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import Group
from django_countries.fields import CountryField
from django_countries.widgets import CountrySelectWidget
from allauth.account.forms import SignupForm
from users.models import CustomUser

# =============================
# Extended Signup Form (allauth)
# =============================
class ExtendedSignupForm(SignupForm):
    first_name = forms.CharField(max_length=60, required=True)
    last_name = forms.CharField(max_length=60, required=True)
    phone = forms.CharField(required=True)
    role = forms.ModelChoiceField(
        queryset=Group.objects.all(),
        required=True,
        empty_label="Select Role"
    )

    def save(self, request):
        # Save the user using Allauth's method
        user = super().save(request)

        # Assign selected role/group
        role = self.cleaned_data.get("role")
        if role:
            user.groups.add(role)

            # Activation logic
            if role.name == "Researchers":
                user.is_active = True  # Researchers active immediately
            else:
                user.is_active = False  # Admin/Reviewer inactive
        else:
            # Default fallback
            try:
                default_group = Group.objects.get(name="Researchers")
                user.groups.add(default_group)
                user.is_active = True
            except Group.DoesNotExist:
                user.is_active = True

        # Save additional fields
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.phone = self.cleaned_data['phone']
        user.save()
        return user



# =============================
# Applicant Signup Form
# =============================
class ApplicantSignup(UserCreationForm):
    first_name = forms.CharField(max_length=60, required=True)
    last_name = forms.CharField(max_length=60, required=True)
    email = forms.EmailField(required=True)

    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ('username', 'first_name', 'last_name', 'email')

    def save(self, commit=True):
        user = super().save(commit=False)
        try:
            group = Group.objects.get(name="Researchers")
            user.groups.add(group)
        except Group.DoesNotExist:
            pass

        if commit:
            user.save()
        return user


# =============================
# Edit Profile Form
# =============================
class EditProfileForm(forms.ModelForm):
    country = CountryField(blank_label='(Select country)').formfield(
        required=False,
        widget=CountrySelectWidget()
    )

    class Meta:
        model = CustomUser
        fields = [
            'Title',
            'InvestigatorName',
            'InvestigatorSurname',
            'country',
            'Institution',
            'Faculty',
            'Department',
            'Unit',
            'Address',
            'email',
            'phone',
            'phone2',
            'role',
            'is_active',
        ]
