from django.db import models

class Demographics(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(
        max_length=10,
        choices=[('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')],
        null=True,
        blank=True
    )
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, null=True, blank=True)
    address = models.TextField(null=True, blank=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class ProjectDetails(models.Model):
    demographics = models.ForeignKey(
        Demographics,
        on_delete=models.CASCADE,
        related_name="projects"
    )
    PROGRAM_CHOICES = [
        ('BioMedical Informatics', 'BioMedical Informatics'),
        ('BioMedical Engineering', 'BioMedical Engineering'),
    ]

    program = models.CharField(
        max_length=100,
        choices=PROGRAM_CHOICES,
        default='BI',  # optional: default value
    )

    level = models.CharField(max_length=50)
    year = models.PositiveIntegerField()
    title = models.CharField(max_length=200)
    project_documentation = models.FileField(upload_to='project_docs/')
    supervisor = models.CharField(max_length=100)
    start_date = models.DateField()
    expected_end_date = models.DateField()

    def __str__(self):
        return f"{self.title} ({self.program} - {self.level})"
