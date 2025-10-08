from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from jrecforms import views
from .views import ReviewerFormView  # <-- make sure this line exists

from jrecforms.views import LoadInstitutionsView

urlpatterns = [
    # Landing & login
    path('', views.LandingPage.as_view(), name="home"),
    path('login_success', views.login_success, name="login_success"),

    # Dashboards
    path('dashboard', views.IndexView.as_view(), name="researcher-portal"),
    path('admin-dashboard', views.AdminDashboard.as_view(), name="admin-portal"),
    path('reviewer-dashboard', views.Proposal2List.as_view(), name="reviewer-portal"),

    # Applications
    path('application-forms/<prop>', views.ApplicationsListView.as_view(), name="applications"),
    path('application-form/', views.ApplicationFormCreateView.as_view(), name="creates"),
    path('ajax/load-institutions/', LoadInstitutionsView.as_view(), name='ajax_load_institutions'),


    path('proposal/<pk>', views.ProposalView.as_view(), name="proposal"),
    path('adminproposalupdate/<pk>', views.AdminProposalView.as_view(), name="admin_proposalupdate"),

    path('status/<pk>', views.ResearchStatusView.as_view(), name="status"),
    # path('application-form/', views.ApplicationFormView.as_view(), name="application-form"),  


    # For researchers (no pk needed)
    path('feedback/', views.ApplicantFeedbackView.as_view(), name='applicant_feedback'),

    # For admin/reviewer (with pk)
    path('feedback/<int:pk>/', views.ApplicantFeedbackView.as_view(), name='applicant_feedback_detail'),



    path('reviewproposal/<pk>', views.ProposalReviwerView.as_view(), name="reviewproposal"),
    path('generaltable', views.TablesForms.as_view(), name="table"),
    path('detailsofproposedresearch/<prop>', views.DetailofProposedResearchView.as_view(), name="researchdetails"),
    path('reviewerproposal/<int:prop_id>/', ReviewerFormView.as_view(), name='reviewerform'),

    # Part forms
    path('part3/<prop>', views.Part3FormView.as_view(), name="part3"),
    path('part4/<prop>', views.Part4FormView.as_view(), name="part4"),
    path('part4details', views.Part4FormView.as_view(), name="part4details"),
    path('part5/<prop>', views.Part5FormView.as_view(), name="part5"),
    path('part5details', views.Part5FormView.as_view(), name="part5details"),
    path('part6/<prop>', views.Part6FormView.as_view(), name="part6"),
    path('part6details', views.Part6FormView.as_view(), name="part6details"),

    # Signatures & executive summaries
    path('assuarance/<prop>', views.SignatureAssuranceView.as_view(), name="signed"),
    path('executive/<prop>', views.ExecutiveSummaryView.as_view(), name="executive"),
    path('executive', views.ExecutiveSummaryView.as_view(), name="executive"),
    path('success/<prop>', views.SignatureAssuranceView.as_view(), name="success"),

    # PDFs
    path('generate_pdf', views.generate_pdf, name="generate"),

    # Update forms
    path('appform/<prop>', views.ApplicationFormUpdateView.as_view(), name="update1"),
    path('app-update/<prop>', views.DetailofProposedResearchUpdateView.as_view(), name="update2"),
    path('part3-update/<prop>', views.Part3FormUpdateView.as_view(), name="update3"),
    path('part4-update/<prop>', views.Part4FormUpdateView.as_view(), name="update4"),
    path('part5-update/<prop>', views.Part5FormUpdateView.as_view(), name="update5"),
    path('part6-update/<prop>', views.Part6FormUpdateView.as_view(), name="update6"),
    path('part7-update/<prop>', views.ExecutiveSummaryUpdateView.as_view(), name="update7"),




    path('bibe/', include('bibe.urls')),

]

# Serve static & media in DEBUG mode
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
