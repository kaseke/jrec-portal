import os
import django
import json

# --------------------------
# Set up Django environment
# --------------------------
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "project.settings")  # replace with your settings module
django.setup()

from jrecforms.models import Country, Institution

# --------------------------
# Load universities JSON
# --------------------------
with open('universities.json', 'r', encoding='utf-8') as f:
    universities = json.load(f)

for uni in universities:
    country_name = uni.get('country')
    country_code = uni.get('alpha_two_code')

    if not country_name:
        continue  # skip if country is missing

    # Create or get the country
    country, created = Country.objects.get_or_create(
        name=country_name,
        defaults={'code': country_code}
    )

    # Create institution if it doesn't already exist
    inst, created = Institution.objects.get_or_create(
        name=uni['name'],
        defaults={'country': country}
    )

print("Countries and institutions populated successfully!")
