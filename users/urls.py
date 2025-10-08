#from django.urls import path, re_path
from django.urls import path
from users import views

urlpatterns = [
    # # path('edit/', views.edit_profile, name="edit_profile"),
    # # path('applicationform/<pk>',
    # #      views.ApplicationFormUpdateView.as_view(), name="update"),
    # path('application-form/',
    #      views.ApplicationFormCreateView.as_view(), name="create"),
    # path('application-forms/<user>',
    #      views.ApplicationsListView.as_view(), name="applications"),
    # re_path(r"application-form/users/institutions?", views.get_institutions_by_country),
    # path('appform',views.UpdatesFormView.as_view(),name="profiles"),
    # path('signup/admin/', views.AdminSignupView, name='adminsignup'),
    # path('signup/applicat/', views.ApplicantSignupView.as_view(),
    #      name='applicant-signup'),

]
