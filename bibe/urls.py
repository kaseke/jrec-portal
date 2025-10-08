from django.urls import path
from . import views

urlpatterns = [
    # Demographics
    path('demographics/', views.demographics_list, name='demographics_list'),
    path('demographics/create/', views.demographics_create, name='demographics_create'),
    path('demographics/update/<int:pk>/', views.demographics_update, name='demographics_update'),
    path('demographics/delete/<int:pk>/', views.demographics_delete, name='demographics_delete'),

    # ProjectDetails
    path('projects/', views.project_list, name='project_list'),
    path('projects/create/', views.project_create, name='project_create'),
    path('projects/update/<int:pk>/', views.project_update, name='project_update'),
    path('projects/delete/<int:pk>/', views.project_delete, name='project_delete'),


    path('two-step-form/', views.two_step_form, name='two_step_form'),
    path('two-step-form/<int:demo_id>/', views.two_step_form_step2, name='two_step_form_step2'),
]
