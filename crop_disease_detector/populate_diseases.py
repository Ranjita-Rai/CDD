import json
from detector_app.models import Disease

# Read labels from the JSON file
with open('ai_model/labels.json', 'r') as f:
    labels = json.load(f)

# Clear old diseases first
Disease.objects.all().delete()
print("Cleared old diseases")

# Create Disease objects for each label
for class_id, disease_name in labels.items():
    disease = Disease.objects.create(
        name=disease_name,
        description=f'Crop disease: {disease_name}',
        is_active=True
    )
    print(f"Created: {disease_name}")

print(f"\nTotal diseases in DB: {Disease.objects.count()}")
