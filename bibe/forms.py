# forms.py
from django import forms
from .models import Demographics, ProjectDetails

class DemographicsForm(forms.ModelForm):
    class Meta:
        model = Demographics
        fields = '__all__'

class ProjectDetailsForm(forms.ModelForm):
    class Meta:
        model = ProjectDetails
        exclude = ('demographics',)  # demographics will be assigned after step 1
