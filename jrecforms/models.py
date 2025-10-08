# from typing_extensions import Required
import os
import shutil
from datetime import datetime
from django import forms
from django.contrib.auth.models import User
from django.db import models
from django.db.models.deletion import CASCADE
from django.db.models.fields import BooleanField
from django.utils.translation import gettext_lazy as _
from django.urls import reverse
from django.utils.text import slugify
from tinymce.models import HTMLField
import random

from project import settings
from users import models as CustomUser
import users
from django_countries.fields import CountryField
import json
from django.utils import timezone


# Create your models here.

class Country(models.Model):
    name = models.CharField(_("Name"), max_length=255, null=True)
    code = models.CharField(_("Country Code"), max_length=255, null=True)

    def __str__(self):
        return "%s" % self.name


class Institution(models.Model):
    name = models.CharField(_("Name"), max_length=255, null=True, unique=True)
    country = models.ForeignKey(Country, on_delete=models.CASCADE, null=True, )

    def __str__(self):
        return "%s" % self.name


class Faculty(models.Model):
    fname = models.CharField(_("Faculty Name"), max_length=100)

    def __str__(self):
        return self.fname


class Department(models.Model):
    fname = models.ForeignKey(Faculty, on_delete=models.CASCADE)
    dname = models.CharField(_("Department Name"), max_length=100)

    def __str__(self):
        return self.dname


class Unit(models.Model):
    dname = models.ForeignKey(Department, on_delete=models.CASCADE)
    uname = models.CharField(_("Unit"), max_length=100)

    def __str__(self):
        return self.uname


class Roles(models.Model):
    rolename = models.CharField(
        _("Title"), max_length=255, null=True, blank=True)

    def __str__(self):
        return "%s" % self.rolename


class Reviewer(models.Model):
    titles = {
        ('Sir.', 'Sir'),
        ('Mr.', 'Mr.'),
        ('Mrs', 'Mrs.'),
        ('Ms.', 'Ms.'),
        ('Miss.', 'Miss.'),
        ('Prof.', 'Prof.'),
        ('Dr.', 'Dr.'),

    }
    rtitle = models.CharField(
        _("Reviewer Title"), choices=titles, max_length=100)
    rname = models.CharField(_("Reviewer Name"), max_length=100)
    rsurname = models.CharField(_("Reviewer surname"), max_length=100)

    def __str__(self):
        return "{}-{}-{}".format(self.rtitle, self.rname, self.rsurname)


class CustomUser(models.Model):
    titles = {
        ('Sir.', 'Sir'),
        ('Mr.', 'Mr.'),
        ('Mrs', 'Mrs.'),
        ('Ms.', 'Ms.'),
        ('Miss.', 'Miss.'),
        ('Prof.', 'Prof.'),
        ('Dr.', 'Dr.'),

    }
    roles = {
        ('Administrators', 'Administrators'),
        ('Researcher', 'Researcher'),
        ('Supervisor', 'Supervisor'),
        ('Reviewer', 'Reviewer'),

    }
    decision = {
       ('Pending', 'Pending'),
        ('Feedback', 'Feedback'),
        ('In Review', 'In Review'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),


    }
    decisions = {
        ('Approved Research Proposal as Submitted', 'Approved Research Proposal as Submitted'),
        ('Approved Research Proposal after Minor Modifications', 'Approved Research Proposal after Minor Modifications'),
        ('Approved Research Proposal subject To Mentioned Revisions', 'Approved Research Proposal subject To Mentioned Revisions'),
        ('After Ammendments Return Proposal To Primary Reviewer for Further Review', 'After Ammendments Return Proposal To Primary Reviewer for Further Review'),

    }
    user = models.ForeignKey(
        'users.CustomUser', on_delete=models.CASCADE, null=True, blank=True)

    InvestigatorName = models.CharField(_("First Name of Principal Investigator"), null=True, blank=True,
                                        max_length=255)
    InvestigatorSurname = models.CharField(_("Last Name of Principal Investigator"), null=True, blank=True,
                                           max_length=255)
    Title = models.CharField(_("Title"), max_length=255,
                             choices=titles, null=True, blank=True)
    country = models.ForeignKey(
        Country, verbose_name="Country of Institute", on_delete=models.CASCADE, null=True)
    Institution = models.ForeignKey(
        Institution,verbose_name="Country of Institute", on_delete=models.CASCADE, null=True, blank=True)
    Faculty = models.CharField(
        ("Faculty"), null=True, blank=True, max_length=100)
    Department = models.CharField(
        ("Department"), null=True, blank=True, max_length=100)
    Unit = models.CharField(
        ("Unit"), max_length=100, null=True, blank=True)
    Address = models.CharField(
        _("Physical Address of Principal Investigator "), max_length=255, null=True, blank=True)
    email = models.EmailField(
        ("Email Address of Principal Investigator"), null=True, blank=True)
    phone = models.IntegerField(
        _("TelePhone Number of Principal Investigator"), null=True, blank=True, max_length=20)
    phone2 = models.IntegerField(
        _("Mobile Phone Number of Principal Investigator"), null=True, blank=True, max_length=20)
    role = models.CharField(_("Role"), choices=roles,
                            default="Researcher", max_length=50)
    daterecieved = models.DateTimeField(
        _("Date application recieved "), null=True, auto_now_add=True)
    appstatus = models.CharField(_("Research Status"), choices=decision,
                                 default="Pending", max_length=255)
    comments = models.TextField(_("Comment Section"),
                                default="", max_length=255)
    rcomments = models.TextField(_("Comment Section"),
                                 default="", max_length=255)
    rdecisions = models.CharField(_("Recommendations"), choices=decisions,
                                  default="Pending", max_length=255)
    # rdocument = models.Field(_("Upload File (If There is need) "), null=True, blank=True)
    reviewer = models.ForeignKey(
        'Reviewer', on_delete=models.CASCADE, null=True, blank=True)
    document = models.FileField(
        "Attach Any Document ", null=True, blank=True)

    # def save(self, *args, **kwargs):
    #     hash = random.getrandbits(48)
    #     value = "{}/{}/{}".format("JREC", self.pk, datetime.now().year)
    #     proposal_dir_name = "{}-{}-{}".format("JREC", self.pk, datetime.now().year)
    #     # value = "JREC" + "{}".format(self.id) + "-" + str(self.date) + '-' + str(hash)
    #     self.slug = slugify(value, allow_unicode=True)
    #     super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("researchdetails")

    @property
    def get_reference_number(self):
        dopr = DetailofProposedResearch.objects.get(prop=self.pk)
        return dopr.slug

    @property
    def get_title(self):
        dopr = DetailofProposedResearch.objects.get(prop=self.pk)
        return dopr.Title

    def __str__(self):
        return "{}-{}-{}".format(self.Title, self.InvestigatorName, self.InvestigatorSurname)


class DetailofProposedResearch(models.Model):
    titles = {
        ('Sir.', 'Sir'),
        ('Mr.', 'Mr.'),
        ('Mrs', 'Mrs.'),
        ('Ms.', 'Ms.'),
        ('Miss.', 'Miss.'),
        ('Prof.', 'Prof.'),
        ('Dr.', 'Dr.'),

    }

    decision = {('Yes', 'Yes'), ('No', 'No')}

    funding_choices = {
        ('Submitted for Funding', 'Submitted for funding'),
        ('Pending', 'Pending'),
        ('Funded', 'Funded'),
    }
    user = models.ForeignKey(
        'users.CustomUser', on_delete=models.CASCADE, null=True, blank=True)

    prop = models.OneToOneField(
        CustomUser, on_delete=models.CASCADE, null=True)
    Title = models.CharField(_("Title of Proposed Reserch"), max_length=255)
    date = models.DateField("Proposed Starting Date",
                             )
    Edate = models.DateField("Proposed Ending Date",
                             )
    site = models.CharField(_("Perfomance sites"), max_length=50)
    studypersonel = models.IntegerField(
        _("Total Number of study personnel"), max_length=50)
    sample = models.IntegerField(_("Proposed Sample Size"), max_length=50)
    Budget = models.CharField(
        "Budget (state currency)", max_length=255, null=True, blank=True)
    FA = models.CharField(_("Name of Funding Agency"), max_length=255)
    AFA = models.CharField(_("Address of Funding Agency"),
                           max_length=255, null=True, blank=True)

    funding = models.CharField(
        _("Status of funding"), choices=funding_choices, max_length=21)
    RQ = models.CharField(_("Is this research expected to lead to the award of a Higher Degree?"), max_length=10,
                          choices=decision, default='No')

    Investigator = models.CharField(
        _("Name of Supervisor/ CoInvestigator"), max_length=255, null=True, blank=True)
    SInvestigator = models.CharField(
        _("Surname of Supervisor/CoInvestigator"), max_length=255, null=True, blank=True)
    ITitle = models.CharField(
        _("Title"), max_length=255, choices=titles, null=True, blank=True)
    Qualifications = models.CharField(
        _("Qualifications"), max_length=255, null=True, blank=True)
    country = models.ForeignKey(Country, verbose_name="Country of Institute*", on_delete=models.CASCADE,
                                max_length=255, blank=True,
                                null=True)
    Institution =models.CharField(
        ("Institution"), max_length=255, null=True, blank=True)
    slug = models.SlugField(unique=True, max_length=40, null=True, blank=True)

    def get_absolute_url(self):
        return reverse("part3")

    class Meta:
        verbose_name = _("Proposal")
        verbose_name_plural = _("Proposals")

    def __str__(self):
        return "{}".format(self.Title)

    def save(self, *args, **kwargs):
        hash = random.getrandbits(48)
        value = "{}/{}/{}".format("JREC", self.prop.pk, datetime.now().year)
        proposal_dir_name = "{}-{}-{}".format("JREC",
                                              self.pk, datetime.now().year)
        # value = "JREC" + "{}".format(self.id) + "-" + str(self.date) + '-' + str(hash)
        self.slug = slugify(value, allow_unicode=True)

        super().save(*args, **kwargs)


class ResearchStatus(models.Model):
    decision = {('', ''),
                ('', ''),
                ('', ''),
                ('In Review', 'In Review'),
                ('Approved', 'Approved'),

                }
    rstatus = models.CharField(
        _("Research Status"), max_length=255, null=True, blank=True, choices=decision)
    propo = models.OneToOneField(
        CustomUser, on_delete=models.CASCADE, null=True)

    def __str__(self):
        return "%s" % self.propo


class Part3Form(models.Model):
    decision = {('Yes', 'Yes'), ('No', 'No')}

    prop = models.OneToOneField(
        CustomUser, on_delete=models.CASCADE, null=True)
    dec = models.CharField(_("Has this proposal received prior ethical review by another Research Ethics Board?"),
                           null=True, blank=True, choices=decision, max_length=10)
    male = models.CharField(_("Male"), null=True,
                            blank=True, choices=decision, max_length=10)
    female = models.CharField(_("Female"), null=True,
                              blank=True, choices=decision, max_length=10)
    adolescence = models.CharField(
        _("Adolescenes "), null=True, blank=True, choices=decision, max_length=10)
    children = models.CharField(
        _("Children"), null=True, blank=True, choices=decision, max_length=10)
    pregnantwoman = models.CharField(
        _("Pregnant Women"), null=True, blank=True, choices=decision, max_length=10)
    foetuses = models.CharField(
        _("Foetuses"), null=True, blank=True, choices=decision, max_length=10)
    elderly = models.CharField(
        _("Elderly Over 65 "), null=True, blank=True, choices=decision, max_length=10)
    cognitive = models.CharField(
        _("Cognitively Impaired"), null=True, blank=True, choices=decision, max_length=10)
    hospitalImpatients = models.CharField(_("Hospital Inpatients"), null=True, blank=True, choices=decision,
                                          max_length=10)

    def save(self, *args, **kwargs):
        self.slug = slugify(self.clean)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("part4")

    def __str__(self) -> str:
        return self.prop.Title


class Part4Form(models.Model):
    decision = {('Yes', 'Yes'), ('No', 'No')}
    prop = models.OneToOneField(
        CustomUser, on_delete=models.CASCADE, null=True)
    ClinicalTrial = models.CharField(
        ("Clinical Trial"), max_length=10, choices=decision)
    Survey = models.CharField(("Survey"), max_length=10, choices=decision)
    Secdata = models.CharField(
        ("Secondary data"), max_length=10, choices=decision)
    ProgProj = models.CharField(
        ("Program Project"), max_length=10, choices=decision)
    ClinTrial = models.CharField(
        ("Clinical Community Trial"), max_length=10, choices=decision)
    CaseControl = models.CharField(
        ("Case Control"), max_length=10, choices=decision)
    Longstudy = models.CharField(
        ("Longitudinal Study"), max_length=10, choices=decision)
    RecReview = models.CharField(
        ("Record review"), max_length=10, choices=decision)
    CourceActivity = models.CharField(
        ("Clinic Audit "), max_length=10, choices=decision)
    other = models.TextField(_("Other"), max_length=256, choices=decision)

    def save(self, *args, **kwargs):
        self.slug = slugify(self.clean)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("part5")

    def __str__(self) -> str:
        return self.prop.Title


class Part5Form(models.Model):
    decision = {('Yes', 'Yes'), ('No', 'No')}
    prop = models.OneToOneField(
        CustomUser, on_delete=models.CASCADE, null=True)

    written = models.CharField(("Written"), max_length=10, choices=decision)
    Oral = models.CharField(("Oral"), max_length=10, choices=decision)
    Languages = models.CharField(
        (" State Languages"), max_length=100, blank=True, null=True)
    # Onone = models.CharField(("None"), max_length=100, choices=decision)

    def save(self, *args, **kwargs):
        self.slug = slugify(self.clean)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("part6")


class Part6Form(models.Model):
    decision = {('Yes', 'Yes'), ('No', 'No')}
    decisions = {('greater than minimal risk', 'greater than minimal risk'),
                 ('minimal risk', 'minimal risk'),
                 ('minimal risk', 'minimal risk')
                 }
    prop = models.OneToOneField(
        CustomUser, on_delete=models.CASCADE, null=True)

    HETIR = models.CharField(
        _("Human Exposure to Ironizing radiation"), max_length=10, choices=decision)
    FTOA = models.CharField(_("Fetal tissue or abortus"),
                            max_length=10, choices=decision)
    IND = models.CharField(_("Investigational new drug"),
                           max_length=10, choices=decision)
    IND2 = models.CharField(_("Investigational new device"),
                            max_length=10, choices=decision)
    EDAVPA = models.CharField(
        _("Existing data available via public sources"), max_length=10, choices=decision)
    EDNAVPA = models.CharField(
        _("Existing data not available via public"), max_length=10, choices=decision)
    OOPB = models.CharField(
        _("Observation of public behavior"), max_length=10, choices=decision)
    ITIGTBR = models.CharField(_("Is the information going to be recoreded in such a that subjets cab be identified"),
                               max_length=10, choices=decision)
    sensitiveAspects = models.CharField(_(
        "Does the research deal with sensitive aspects of he subjects behavior, sexual behavior, alcohol use or illegal conduct such as drug use"),
        max_length=10, choices=decision)
    CriminalProsecution = models.CharField(_(
        "Could the information recorded about the individual if it became known outside of the research, place the subject at risk of criminal prosecution or civil liability"),
        max_length=10, choices=decision)
    EReputaion = models.CharField(_(
        "Could the information recorded about the individual if it became known outside of the research, damage the subjects financial standing, reputation and employability?"),
        max_length=10, choices=decision)
    DER = models.CharField(
        _("Risky Category"), max_length=100, choices=decisions)

    def save(self, *args, **kwargs):
        self.slug = slugify(self.clean)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("executive")


class ExecutiveSummary(models.Model):
    prop = models.OneToOneField(
        CustomUser, on_delete=models.CASCADE, null=True)

    document = models.FileField(
        "Attach your Research Proposal Summary ", null=True, blank=True)
    fproposal = models.FileField(
        ("Attach your Full Proposal "), null=True, blank=True)
    consent = models.FileField(
        ("Attach your Consent Form "), null=True, blank=True)
    question = models.FileField(
        ("Attach your Data Tool/ Questionnaire "), null=True, blank=True)
    sites = models.FileField(
        ("Attach your Site Approval document "), null=True, blank=True)
    cv = models.FileField(("Attach your CV "), null=True, blank=True)

    pof = models.FileField(
        ("Attach your Proof Of Payment "), null=True, blank=True)
    other = models.FileField(
        ("Attach Any other Documents not specified  "), null=True, blank=True)

    def save(self, *args, **kwargs):
        self.slug = slugify(self.clean)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("signed")


class SignatureAssurance(models.Model):
    decision = {('Yes', 'Yes'), ('No', 'No')}
    prop = models.OneToOneField(
        CustomUser, on_delete=models.CASCADE, null=True)
    aprove = models.BooleanField("I certify that the information given by me is correct to the best of my knowledge",
                                 max_length=10, default=False)

    def save(self, *args, **kwargs):
        proposal_dir_name = "{}-{}-{}".format("JREC",
                                              self.prop.pk, datetime.now().year)

        # PROPOSAL_DIR = os.path.join(settings.MEDIA_ROOT, proposal_dir_name)
        # proposal_documents = [self.prop.executivesummary.document, self.prop.executivesummary.cv,
        #                       self.prop.executivesummary.consent, self.prop.executivesummary.pof,
        #                       self.prop.executivesummary.sites, self.prop.executivesummary.other,
        #                       self.prop.executivesummary.question, self.prop.executivesummary.fproposal]
        # directory_name = ["Research Proposal Summary", "Curriculum Vitae", "Consent Form",
        #                   "Proof of Payment", "Site Approval",
        #                   "Other", "Data Tool-Questionnaire", "Full Proposal"]
        # #

        # if not os.path.exists(PROPOSAL_DIR):
        #     os.makedirs(os.path.join(PROPOSAL_DIR))
        # # create a combined list of directories and respective documents
        # for d, f in zip(directory_name, proposal_documents):
        #     if f.name is not "":
        #         # Create a subdirectory for each attached document if file is present
        #         os.makedirs(os.path.join(PROPOSAL_DIR, d))
        #         # Destination path (Sub directory and respective document)
        #         destination = "{}/{}".format(d, f)
        #         # current location of uploaded documents
        #         source = "{}{}".format(settings.MEDIA_ROOT, f.name)
        #         # Move each file to its corresponding destination
        #         shutil.move(source, "{}/{}".format(PROPOSAL_DIR, destination))
        #         shutil.make_archive(proposal_dir_name,
        #                             "zip", settings.MEDIA_ROOT)

        self.slug = slugify(self.clean)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("success")

# with open('/home/pchikumba/Projects/jrec/universities.json', 'r') as f:
#     universities = json.load(f)
#     us = list()
#     for u in universities:
#         name = "Zimbabwe"
#         i = Institution()
#         c = Country.objects.filter(name=name).first()

#         if u['country'] == name:
#             i.name =u['name']
#             i.country = c
#             i.save()

# with open('/home/pchikumba/Projects/jrec/africa.json', 'r') as f:
#     cs = json.load(f)
#     us = list()

#     countries=filter(lambda c: c['region']=="AF",cs)
#     institution = Institution()
#     for c in list(countries):
#         country = Country()
#         country.name= c['name']
#         country.code= c['code']
#         country.save()
#         print("Country: " ,country.name)
# for c in Country.objects.all():del c

   