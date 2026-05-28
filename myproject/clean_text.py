from myapp.models import Parts
import re


def clean_excel_text(value):
    value = str(value)
    value = value.replace('\xa0', ' ')
    value = re.sub(r'\s+', ' ', value)
    return value.strip()
for part in Parts.objects.all():
    cleaned = clean_excel_text(part.part_name)
    part.part_name = cleaned
    part.save()
print("cleaned")