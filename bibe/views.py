from django.shortcuts import render, get_object_or_404, redirect
from .models import Demographics, ProjectDetails
from .forms import DemographicsForm, ProjectDetailsForm
from django.db.models import Q

# ------------------------------
# Demographics CRUD
# ------------------------------

def demographics_list(request):
    people = Demographics.objects.all()
    return render(request, 'demographics_list.html', {'people': people})


def demographics_create(request):
    form = DemographicsForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect('demographics_list')
    return render(request, 'demographics_form.html', {'form': form})


def demographics_update(request, pk):
    person = get_object_or_404(Demographics, pk=pk)
    form = DemographicsForm(request.POST or None, instance=person)
    if form.is_valid():
        form.save()
        return redirect('demographics_list')
    return render(request, 'demographics_form.html', {'form': form})


def demographics_delete(request, pk):
    person = get_object_or_404(Demographics, pk=pk)
    if request.method == 'POST':
        person.delete()
        return redirect('demographics_list')
    return render(request, 'demographics_confirm_delete.html', {'person': person})

# ------------------------------
# ProjectDetails CRUD
# ------------------------------

def project_list(request):
    projects = ProjectDetails.objects.select_related('demographics').all()
    return render(request, 'project_list.html', {'projects': projects})


def project_create(request):
    form = ProjectDetailsForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        form.save()
        return redirect('project_list')
    return render(request, 'project_form.html', {'form': form})


def project_update(request, pk):
    project = get_object_or_404(ProjectDetails, pk=pk)
    form = ProjectDetailsForm(request.POST or None, request.FILES or None, instance=project)
    if form.is_valid():
        form.save()
        return redirect('project_list')
    return render(request, 'project_form.html', {'form': form})


def project_delete(request, pk):
    project = get_object_or_404(ProjectDetails, pk=pk)
    if request.method == 'POST':
        project.delete()
        return redirect('project_list')
    return render(request, 'project_confirm_delete.html', {'project': project})

# ------------------------------
# Two-Step Form (Demographics → ProjectDetails)
# ------------------------------

def two_step_form(request):
    """
    Step 1: Create Demographics and redirect to Step 2
    """
    demo_form = DemographicsForm(request.POST or None)
    
    if request.method == "POST" and request.POST.get("step") == "1":
        if demo_form.is_valid():
            demographics = demo_form.save()
            return redirect('two_step_form_step2', demo_id=demographics.id)

    return render(request, 'two_step_form.html', {
        'demo_form': demo_form,
        'step': 1
    })


def two_step_form_step2(request, demo_id):
    """
    Step 2: Create ProjectDetails linked to Demographics
    """
    demographics = get_object_or_404(Demographics, id=demo_id)
    project_form = ProjectDetailsForm(request.POST or None, request.FILES or None)
    
    if request.method == "POST" and project_form.is_valid():
        project = project_form.save(commit=False)
        project.demographics = demographics
        project.save()
        return redirect('project_list')
    
    return render(request, 'two_step_form.html', {
        'project_form': project_form,
        'demographics': demographics,
        'step': 2
    })


def project_list(request):
    projects = ProjectDetails.objects.select_related('demographics').all()

    # Get search parameters
    search_name = request.GET.get('name', '')
    search_name = request.GET.get('surname', '')
    search_title = request.GET.get('title', '')
    search_year = request.GET.get('year', '')
    search_supervisor = request.GET.get('supervisor', '')

    # Apply filters
    if search_name:
        projects = projects.filter(
            Q(demographics__first_name__icontains=search_name) |
            Q(demographics__last_name__icontains=search_name)
        )
    if search_title:
        projects = projects.filter(title__icontains=search_title)
    if search_year:
        projects = projects.filter(year__icontains=search_year)
    if search_supervisor:
        projects = projects.filter(supervisor__icontains=search_supervisor)

    return render(request, 'project_list.html', {'projects': projects})
