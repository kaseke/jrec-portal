from django import forms
from .models import CustomUser, Country, Institution
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Field

# === Your search form ===
class UserSearchForm(forms.Form):
    search_text = forms.CharField(
        required=False,
        label='Search name or surname!',
        widget=forms.TextInput(attrs={'placeholder': 'search here!'})
    )
    search_jrecnumber_exact = forms.CharField(
        required=False,
        label='Search jrec number (exact match)!'
    )
    search_proposal_title = forms.CharField(
        required=False,
        label='Search Application Title',
        widget=forms.TextInput(attrs={'placeholder': 'search here'})
    )


# === Your application form with country/institution logic ===
class ApplicationForm(forms.ModelForm):
    country = forms.ModelChoiceField(queryset=Country.objects.all(), empty_label="Select Country")
    Institution = forms.ModelChoiceField(queryset=Institution.objects.none(), empty_label="Select Institution")

    class Meta:
        model = CustomUser
        fields = ('Title', 'InvestigatorName', 'InvestigatorSurname', 'country', 'Institution',
                  'Faculty', 'Department', 'Unit', 'Address', 'email', 'phone', 'phone2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Prepopulate institutions if a country is selected
        if 'country' in self.data:
            try:
                country_id = int(self.data.get('country'))
                self.fields['Institution'].queryset = Institution.objects.filter(country_id=country_id).order_by('name')
            except (ValueError, TypeError):
                pass
        elif self.instance.pk and self.instance.country:
            self.fields['Institution'].queryset = Institution.objects.filter(country=self.instance.country).order_by('name')

class ReviewerForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['rcomments', 'rdecisions']  # example fields for reviewer input

class AdministratorForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['comments', 'appstatus']  # example fields for reviewer input