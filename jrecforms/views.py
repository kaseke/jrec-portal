import os
from datetime import datetime

from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views.generic import TemplateView, ListView, DetailView, View, CreateView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, Http404
from django.template.loader import get_template
from django.views.decorators.csrf import csrf_exempt
from .forms import ReviewerForm  # <-- make sure you have this form
from .forms import AdministratorForm  # <-- make sure you have this form

from .models import CustomUser, Reviewer

import pdfkit
from project import settings

from users.decorators import allowed_roles_only, allowed_users
from .forms import UserSearchForm, ApplicationForm
from .models import (
    CustomUser, Country, Institution, DetailofProposedResearch, 
    Part3Form, Part4Form, Part5Form, Part6Form, ExecutiveSummary, SignatureAssurance
)

# ------------------------------
# LOGIN & REDIRECT
# ------------------------------

def login_success(request):
    """
    Redirect users to their respective dashboards after login.
    """
    if not request.user.is_authenticated:
        return redirect("account_login")  # Not logged in, go to login page

    roles = [g.name for g in request.user.groups.all()]

    if "Administrator" in roles:
        return redirect("admin-portal")
    elif "Reviewers" in roles:
        return redirect("reviewer-portal")
    elif "Researchers" in roles:
        return redirect("researcher-portal")

    # If user has no role
    return HttpResponse("You do not have a role assigned.", status=403)


# ------------------------------
# DASHBOARDS
# ------------------------------
@method_decorator(allowed_roles_only(['Researchers']), name='dispatch')
class IndexView(TemplateView):
    template_name = 'index.html'


# @method_decorator(allowed_roles_only(['Administrators']), name='dispatch')
# class AdminDashboard(TemplateView):
#     template_name = 'admin_dashboard.html'

#     def get_context_data(self, **kwargs):
#         context = super().get_context_data(**kwargs)
#         context["now"] = timezone.now()
#         return context

@method_decorator(allowed_roles_only(['Administrators']), name='dispatch')
class AdminDashboard(ListView):
    model = CustomUser
    context_object_name = "applications"
    template_name = "admin_dashboard.html"

    def get_queryset(self):
        return CustomUser.objects.all().order_by("-id")

@method_decorator(allowed_users(['Researchers'], allow_self=True, model=CustomUser, pk_url_kwarg='prop'), name='dispatch')
class ApplicationsListView(LoginRequiredMixin, ListView):
    model = CustomUser
    context_object_name = 'applications'
    template_name = 'pages/tables/applications_by_researcher.html'

    def get_queryset(self):
        # Filter by logged-in user
        return CustomUser.objects.filter(user=self.request.user).order_by("-id")

@method_decorator(allowed_roles_only(['Reviewers']), name='dispatch')
class Proposal2List(ListView):
    model = CustomUser
    context_object_name = "applications"
    template_name = "reviewer-dashboard.html"

    def get_queryset(self):
        return CustomUser.objects.all().order_by("-id")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Status categories
        statuses = ['Pending', 'Feedback', 'In Review', 'Approved', 'Rejected']
        status_dict = {}
        status_counts = {}

        for status in statuses:
            filtered = CustomUser.objects.filter(appstatus=status).order_by("-id")
            status_dict[status] = filtered
            status_counts[status] = filtered.count()

        context['status_dict'] = status_dict
        context['status_counts'] = status_counts
        return context


@method_decorator(allowed_roles_only(['Administrators']), name='dispatch')
class ProposalList(ListView):
    model = CustomUser
    context_object_name = "applications"
    template_name = "admin_dashboard.html"

    def get_queryset(self):
        return CustomUser.objects.all().order_by("-id")


class LandingPage(TemplateView):
    template_name = 'landing_page.html'


class TablesForms(TemplateView):
    template_name = 'pages/tables/admin_dashboard.html'

# ------------------------------
# APPLICATION FORM
# ------------------------------
@method_decorator(allowed_users(['Researchers'], allow_self=True, model=CustomUser, pk_url_kwarg='prop'), name='dispatch')
class ApplicationFormCreateView(LoginRequiredMixin, CreateView):
    model = CustomUser
    form_class = ApplicationForm
    template_name = 'pages/forms/application_form.html'

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('researchdetails', kwargs={'prop': self.object.pk})


@method_decorator(allowed_users(['Researchers'], allow_self=True, model=CustomUser, pk_url_kwarg='prop'), name='dispatch')
class ApplicationFormUpdateView(LoginRequiredMixin, UpdateView):
    model = CustomUser
    fields = ('Title', 'InvestigatorName', 'InvestigatorSurname', 'country', 'Institution', 'Faculty', 'Department',
              'Unit', 'Address', 'email', 'phone', 'phone2')
    template_name = 'pages/forms/application_form.html'

    def form_valid(self, form):
        form.instance.user = self.request.user
        form.instance.prop = get_object_or_404(CustomUser, pk=self.kwargs['prop'])
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('update2', kwargs={'prop': self.kwargs['prop']})


# ------------------------------
# AJAX: Load Institutions
# ------------------------------
@method_decorator(csrf_exempt, name='dispatch')
class LoadInstitutionsView(View):
    def get(self, request, *args, **kwargs):
        country_id = request.GET.get('country')
        institutions = Institution.objects.filter(country_id=country_id).order_by('name')
        data = {'institutions': [{'id': inst.id, 'name': inst.name} for inst in institutions]}
        return JsonResponse(data)


# ------------------------------
# DETAIL OF PROPOSED RESEARCH
# ------------------------------
@method_decorator(allowed_users(['Researchers'], allow_self=True, model=CustomUser, pk_url_kwarg='prop'), name='dispatch')
class DetailofProposedResearchView(LoginRequiredMixin, CreateView):
    model = DetailofProposedResearch
    fields = ('Title', 'date', 'Edate', 'site', 'sample', 'studypersonel', 'Budget', 'FA', 'AFA', 'funding',
              'RQ', 'Investigator', 'SInvestigator', 'ITitle', 'Qualifications', 'country', 'Institution')
    template_name = 'pages/forms/details_of_proposed_research.html'

    def form_valid(self, form):
        form.instance.user = self.request.user
        form.instance.prop = get_object_or_404(CustomUser, pk=self.kwargs['prop'])
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('part3', kwargs={'prop': self.kwargs['prop']})


@method_decorator(allowed_users(['Researchers'], allow_self=True, model=CustomUser, pk_url_kwarg='prop'), name='dispatch')
class DetailofProposedResearchUpdateView(LoginRequiredMixin, UpdateView):
    model = DetailofProposedResearch
    fields = ('Title', 'date', 'Edate', 'site', 'sample', 'studypersonel', 'Budget', 'FA', 'AFA', 'funding',
              'RQ', 'Investigator', 'SInvestigator', 'ITitle', 'Qualifications', 'country', 'Institution')
    template_name = 'pages/forms/details_of_proposed_research.html'

    def form_valid(self, form):
        form.instance.user = self.request.user
        form.instance.prop = get_object_or_404(CustomUser, pk=self.kwargs['prop'])
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('part3', kwargs={'prop': self.kwargs['prop']})


# ------------------------------
# BASE PART FORM & PART3-6/EXECUTIVE
# ------------------------------
class BasePartFormView(LoginRequiredMixin):
    success_view_name = None

    def form_valid(self, form):
        form.instance.user = self.request.user
        form.instance.prop = get_object_or_404(CustomUser, pk=self.kwargs['prop'])
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy(self.success_view_name, kwargs={'prop': self.kwargs['prop']})


def create_part_form_classes(model_cls, form_fields, tmpl_name, success_name):
    class Create(BasePartFormView, CreateView):
        model = model_cls
        fields = form_fields
        template_name = tmpl_name
        success_view_name = success_name

    class Update(BasePartFormView, UpdateView):
        model = model_cls
        fields = form_fields
        template_name = tmpl_name
        success_view_name = success_name

    return Create, Update


Part3FormView, Part3FormUpdateView = create_part_form_classes(
    Part3Form,
    ('male', 'female', 'adolescence', 'children', 'pregnantwoman', 'foetuses', 'elderly', 'cognitive', 'hospitalImpatients'),
    'pages/forms/part3.html',
    'part4'
)
Part4FormView, Part4FormUpdateView = create_part_form_classes(
    Part4Form,
    ('ClinicalTrial', 'Survey', 'Secdata', 'ProgProj', 'ClinTrial', 'CaseControl', 'Longstudy', 'RecReview', 'CourceActivity'),
    'pages/forms/part4.html',
    'part5'
)
Part5FormView, Part5FormUpdateView = create_part_form_classes(
    Part5Form,
    ('written', 'Oral', 'Languages'),
    'pages/forms/part5.html',
    'part6'
)
Part6FormView, Part6FormUpdateView = create_part_form_classes(
    Part6Form,
    ('HETIR', 'FTOA', 'IND', 'IND2', 'EDAVPA', 'EDNAVPA', 'OOPB', 'ITIGTBR', 'sensitiveAspects', 'CriminalProsecution', 'EReputaion', 'DER'),
    'pages/forms/part6.html',
    'executive'
)
ExecutiveSummaryView, ExecutiveSummaryUpdateView = create_part_form_classes(
    ExecutiveSummary,
    ('document', 'fproposal', 'consent', 'question', 'sites', 'cv', 'pof', 'other'),
    'pages/forms/executive.html',
    'signed'
)
SignatureAssuranceView, _ = create_part_form_classes(
    SignatureAssurance,
    ('aprove',),
    'pages/forms/assuarance.html',
    'success'
)

# ------------------------------
# PROPOSAL DETAIL VIEWS
# ------------------------------
@method_decorator(allowed_users(['Administrators', 'Reviewers', 'Researchers'], allow_self=True, model=CustomUser, pk_url_kwarg='pk'), name='dispatch')
class ProposalReviwerView(LoginRequiredMixin, DetailView):
    model = CustomUser
    context_object_name = "proposal"
    queryset = CustomUser.objects.all().order_by("-id")
    template_name = "pages/tables/reviewer_data.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        prop = self.get_object()
        context.update({
            'prop': prop,
            'dopr': get_object_or_404(DetailofProposedResearch, prop=prop),
            'part3': get_object_or_404(Part3Form, prop=prop),
            'part4': get_object_or_404(Part4Form, prop=prop),
            'part5': get_object_or_404(Part5Form, prop=prop),
            'part6': get_object_or_404(Part6Form, prop=prop),
            'executive': get_object_or_404(ExecutiveSummary, prop=prop),
            'signature': get_object_or_404(SignatureAssurance, prop=prop),
            'now': timezone.now()
        })
        return context


@method_decorator(
    allowed_users(['Administrators', 'Researchers'], allow_self=True, model=CustomUser, pk_url_kwarg='pk'),
    name='dispatch'
)
class ProposalView(LoginRequiredMixin, DetailView):
    model = CustomUser
    context_object_name = "prop"   # <--- keep consistent
    template_name = "pages/tables/data.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        prop = self.get_object()
        context.update({
            'dopr': get_object_or_404(DetailofProposedResearch, prop=prop),
            'part3': get_object_or_404(Part3Form, prop=prop),
            'part4': get_object_or_404(Part4Form, prop=prop),
            'part5': get_object_or_404(Part5Form, prop=prop),
            'part6': get_object_or_404(Part6Form, prop=prop),
            'executive': get_object_or_404(ExecutiveSummary, prop=prop),
            'signature': get_object_or_404(SignatureAssurance, prop=prop),
        })
        return context


@method_decorator(
    allowed_users(['Administrators',], allow_self=True, model=CustomUser, pk_url_kwarg='pk'),
    name='dispatch'
)
class AdminProposalView(LoginRequiredMixin, DetailView):
    model = CustomUser
    context_object_name = "prop"   # <--- keep consistent
    template_name = "pages/tables/adminfeedback.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        prop = self.get_object()
        context.update({
            'dopr': get_object_or_404(DetailofProposedResearch, prop=prop),
            'part3': get_object_or_404(Part3Form, prop=prop),
            'part4': get_object_or_404(Part4Form, prop=prop),
            'part5': get_object_or_404(Part5Form, prop=prop),
            'part6': get_object_or_404(Part6Form, prop=prop),
            'executive': get_object_or_404(ExecutiveSummary, prop=prop),
            'signature': get_object_or_404(SignatureAssurance, prop=prop),
        })
        return context


@method_decorator(
    allowed_roles_only(['Administrators']),
    name='dispatch'
)
class ResearchStatusView(LoginRequiredMixin, DetailView):
    model = CustomUser
    context_object_name = "prop"
    template_name = "pages/tables/finalstatus.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Use AdministratorForm with the instance of the current object
        context['form'] = AdministratorForm(instance=self.object)
        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = AdministratorForm(request.POST, instance=self.object)
        if form.is_valid():
            form.save()
            # Optionally redirect to the same page after saving
            return redirect('status', pk=self.object.pk)
        context = self.get_context_data()
        context['form'] = form
        return self.render_to_response(context)



# ------------------------------
# PDF GENERATION
# ------------------------------
def generate_pdf(request):
    prop = get_object_or_404(CustomUser, pk=request.GET['prop'])
    template = get_template('pages/tables/invoice.html')
    data = {
        'proposal': prop,
        'dopr': get_object_or_404(DetailofProposedResearch, prop=prop),
        'part3': get_object_or_404(Part3Form, prop=prop),
        'part4': get_object_or_404(Part4Form, prop=prop),
        'part5': get_object_or_404(Part5Form, prop=prop),
        'part6': get_object_or_404(Part6Form, prop=prop),
        'executive': get_object_or_404(ExecutiveSummary, prop=prop),
        'signature': get_object_or_404(SignatureAssurance, prop=prop),
    }
    html = template.render(data)
    proposal_dir_name = f"JREC-{prop.id}-{datetime.now().year}"
    PROPOSAL_DIR = os.path.join(settings.MEDIA_ROOT, proposal_dir_name)
    os.makedirs(os.path.join(PROPOSAL_DIR, 'Application Form'), exist_ok=True)
    filename = proposal_dir_name + '.pdf'
    dest = os.path.join(PROPOSAL_DIR, "Application Form", filename)
    pdfkit.from_string(html, dest)
    return JsonResponse("done", safe=False)

# ------------------------------
# Reviewer Form View
# ------------------------------
@method_decorator(allowed_roles_only(['Administrators', 'Reviewers']), name='dispatch')
class ReviewerFormView(LoginRequiredMixin, UpdateView):
    model = CustomUser  # we are updating the applicant
    form_class = ReviewerForm
    template_name = 'pages/tables/reviewerform.html'

    def get_object(self, queryset=None):
        """Return the CustomUser instance (applicant) linked to the proposal."""
        prop_id = self.kwargs.get('prop_id')
        proposal = get_object_or_404(DetailofProposedResearch, pk=prop_id)
        return proposal.prop  # <-- this is the applicant

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        prop_id = self.kwargs.get('prop_id')
        proposal = get_object_or_404(DetailofProposedResearch, pk=prop_id)
        context['item'] = proposal.prop  # applicant
        context['proposal'] = proposal  # optional for other proposal fields
        return context

    def form_valid(self, form):
        """Optionally log the reviewer making the changes."""
        form.instance.last_reviewed_by = self.request.user  # optional tracking field in CustomUser
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('reviewer-portal')


@method_decorator(allowed_roles_only(['Researchers','Administrators','Reviewers']), name='dispatch')
class ApplicantFeedbackView(LoginRequiredMixin, DetailView):
    model = CustomUser
    template_name = "pages/tables/applicant_feedback.html"
    context_object_name = "application"

    def get_object(self, queryset=None):
        user = self.request.user

        # Researchers: only their own latest submission
        if user.role == "Researcher":
            obj = CustomUser.objects.filter(user=user).order_by('-daterecieved').first()
            if not obj:
                raise Http404("No feedback available yet.")
            return obj

        # Admins/Reviewers: specify ?pk=<user_id> or URL pk
        pk = self.kwargs.get('pk') or self.request.GET.get('pk')
        if pk:
            obj = get_object_or_404(CustomUser, pk=pk)
            return obj

        raise Http404("Specify a user to view feedback")