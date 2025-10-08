import json
from django.contrib.auth.models import User, Group
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect
from django.utils.decorators import method_decorator
from django.views.generic.edit import CreateView
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.views import generic
from django.views.generic import UpdateView
from .forms import ApplicantSignup, EditProfileForm

from jrecforms.models import Institution, Country
from users.models import CustomUser
from .decorators import allowed_users


decorators = [login_required, allowed_users(['Researchers'])]


@method_decorator(decorators, name='dispatch')
class ApplicationFormUpdateView(generic.UpdateView):
    model = CustomUser
    # ✅ Use only real fields on CustomUser
    fields = ('first_name', 'last_name', 'email', 'contact_details')
    template_name = 'pages/forms/application_form.html'

    @method_decorator(decorators)
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)


@method_decorator(decorators, name='dispatch')
class ApplicationFormCreateView(CreateView):
    model = CustomUser
    fields = ('first_name', 'last_name', 'email', 'contact_details')
    template_name = 'pages/forms/application_form.html'


class ApplicantSignupView(CreateView):
    model = CustomUser
    form_class = ApplicantSignup
    template_name = 'account/signup.html'

    def form_valid(self, form):
        user = form.save()
        if user.is_active:
            login(self.request, user)
            return redirect('researcher_dashboard')  # Researchers go straight to dashboard
        else:
            messages.info(
                self.request,
                "Your account is pending approval by the administrator."
            )
            return redirect('account_login')

def get_institutions_by_country(request) -> HttpResponse:
    """Return all institutions in a given country"""
    country_id = request.GET.get('country')
    qs = Institution.objects.filter(country_id=country_id).values()
    return JsonResponse(list(qs), safe=False)
