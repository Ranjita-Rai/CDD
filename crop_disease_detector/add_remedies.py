import json
from detector_app.models import Disease, Remedy

# Read labels from the JSON file
with open('ai_model/labels.json', 'r') as f:
    labels = json.load(f)

# Remedies specific to each disease
DISEASE_REMEDIES = {
    "Apple Black Rot": {
        "chemical": "Apply copper sulfate or mancozeb fungicide every 7-10 days during growing season",
        "organic": "Prune affected branches and apply sulfur dust; remove fallen fruits",
        "preventive": "Maintain proper tree spacing for airflow; avoid overhead watering"
    },
    "Apple Healthy": {
        "chemical": "Maintain regular preventive spray schedule",
        "organic": "Use integrated pest management practices",
        "preventive": "Monitor trees regularly for early disease signs"
    },
    "Apple Scab": {
        "chemical": "Apply fungicides like captan, mancozeb, or sulfur every 7-10 days",
        "organic": "Use sulfur dust or lime-sulfur spray",
        "preventive": "Remove infected leaves; ensure good air circulation; prune properly"
    },
    "Cedar Apple Rust": {
        "chemical": "Spray with cyproconazole or triforine at first sign of rust",
        "organic": "Remove juniper plants (alternate host) and apply sulfur",
        "preventive": "Plant resistant varieties; ensure good air circulation"
    },
    "Citrus Black Spot": {
        "chemical": "Apply copper fungicide or mancozeb every 10-14 days",
        "organic": "Use copper sulfate solution; remove infected leaves",
        "preventive": "Maintain good canopy airflow; avoid overhead watering"
    },
    "Citrus Healthy": {
        "chemical": "Maintain regular monitoring and preventive care",
        "organic": "Organic citrus management",
        "preventive": "Regular inspections and proper sanitation"
    },
    "Citrus Canker": {
        "chemical": "Apply copper-based bactericides regularly",
        "organic": "Remove infected branches; sterilize tools",
        "preventive": "Use disease-free nursery stock; quarantine infected trees"
    },
    "Citrus Greening": {
        "chemical": "No cure; control psyllid vectors with insecticides",
        "organic": "Remove affected trees; control insect vectors",
        "preventive": "Use certified disease-free nursery stock; control Asian citrus psyllid"
    },
    "Corn Common Rust": {
        "chemical": "Apply strobilurin or triazole fungicides early",
        "organic": "Remove infected plant parts; use resistant varieties",
        "preventive": "Monitor for early symptoms; plant resistant hybrids"
    },
    "Corn Gray Leaf Spot": {
        "chemical": "Apply triazole fungicides like propiconazole or azoxystrobin",
        "organic": "Remove affected leaves; use resistant varieties",
        "preventive": "Crop rotation; remove crop residues after harvest"
    },
    "Corn Healthy": {
        "chemical": "Maintain regular monitoring and preventive care",
        "organic": "Organic farming practices",
        "preventive": "Proper spacing and water management"
    },
    "Corn Northern Leaf Blight": {
        "chemical": "Spray with azoxystrobin, propiconazole, or chlorothalonil",
        "organic": "Remove infected leaves; plant resistant hybrids",
        "preventive": "Crop rotation; avoid planting in same location yearly"
    },
    "Grape Black Measles": {
        "chemical": "Prune out infected wood; no chemical cure exists",
        "organic": "Remove affected vines; sterilize pruning tools",
        "preventive": "Plant disease-free vines; avoid wounding vines during pruning"
    },
    "Grape Black Rot": {
        "chemical": "Apply mancozeb or sulfur fungicides every 7-10 days",
        "organic": "Use sulfur dust; remove affected parts",
        "preventive": "Proper pruning for airflow; remove fallen grapes"
    },
    "Grape Healthy": {
        "chemical": "Maintain regular preventive monitoring",
        "organic": "Organic vineyard management",
        "preventive": "Good cultural practices and sanitation"
    },
    "Grape Isariopsis Leaf Spot": {
        "chemical": "Apply mancozeb or captan fungicides every 10-14 days",
        "organic": "Remove infected leaves; apply sulfur",
        "preventive": "Improve canopy airflow; remove fallen leaves in autumn"
    },
    "Healthy": {
        "chemical": "Maintain regular monitoring",
        "organic": "Continue organic practices",
        "preventive": "Regular health checks and good sanitation"
    },
    "Potato Early Blight": {
        "chemical": "Apply chlorothalonil, mancozeb, or azoxystrobin every 7-10 days",
        "organic": "Remove infected leaves; use resistant varieties",
        "preventive": "Crop rotation; proper spacing for airflow; avoid overhead watering"
    },
    "Potato Healthy": {
        "chemical": "Maintain preventive spray schedule",
        "organic": "Organic cultivation practices",
        "preventive": "Regular field monitoring and sanitation"
    },
    "Potato Late Blight": {
        "chemical": "Apply mefenoxam or chlorothalonil at first sign of disease",
        "organic": "Use copper sulfate; remove infected plants immediately",
        "preventive": "Plant resistant varieties; improve drainage; avoid overhead watering"
    },
    "Strawberry Healthy": {
        "chemical": "Maintain preventive care protocols",
        "organic": "Organic berry cultivation",
        "preventive": "Proper plant spacing and hygiene"
    },
    "Strawberry Leaf Scorch": {
        "chemical": "Apply fungicide; remove infected leaves",
        "organic": "Remove affected plant parts; use resistant varieties",
        "preventive": "Avoid overhead watering; maintain plant spacing for airflow"
    },
    "Tomato Bacterial Spot": {
        "chemical": "Apply copper sulfate or chlorothalonil every 7-10 days",
        "organic": "Use copper fungicide; remove infected leaves",
        "preventive": "Use disease-free seeds; avoid overhead watering; provide airflow"
    },
    "Tomato Early Blight": {
        "chemical": "Apply chlorothalonil, mancozeb, or azoxystrobin weekly",
        "organic": "Remove infected leaves; use sulfur-based fungicides",
        "preventive": "Mulch soil; prune lower leaves; ensure good spacing and airflow"
    },
    "Tomato Healthy": {
        "chemical": "Regular monitoring and preventive sprays",
        "organic": "Organic pest management",
        "preventive": "Proper cultivation and sanitation practices"
    },
    "Tomato Late Blight": {
        "chemical": "Apply mefenoxam or chlorothalonil at first sign",
        "organic": "Use copper fungicide; remove infected parts",
        "preventive": "Avoid overhead watering; improve air circulation; plant resistant varieties"
    },
    "Tomato Leaf Mold": {
        "chemical": "Apply chlorothalonil or azoxystrobin every 7-10 days",
        "organic": "Improve ventilation; use sulfur-based fungicides",
        "preventive": "Avoid overhead watering; maintain good air circulation"
    },
    "Tomato Mosaic Virus": {
        "chemical": "No cure; use resistant varieties",
        "organic": "Remove infected plants; use virus-free seeds",
        "preventive": "Control aphids; use certified disease-free seeds; sanitize tools"
    },
    "Tomato Septoria Leaf Spot": {
        "chemical": "Apply mancozeb or chlorothalonil every 7-10 days",
        "organic": "Remove infected leaves; use sulfur dust",
        "preventive": "Stake plants for airflow; mulch soil; avoid overhead watering"
    },
    "Tomato Spider Mites": {
        "chemical": "Apply miticides or horticultural oils every 7 days",
        "organic": "Use neem oil or insecticidal soap; increase humidity",
        "preventive": "Monitor regularly; maintain adequate humidity; remove weeds"
    },
    "Tomato Target Spot": {
        "chemical": "Apply azoxystrobin, mancozeb, or chlorothalonil",
        "organic": "Remove infected leaves; use sulfur dust",
        "preventive": "Improve air circulation; avoid overhead watering; crop rotation"
    },
    "Tomato Yellow Leaf Curl Virus": {
        "chemical": "No cure; control whitefly vectors with insecticides",
        "organic": "Remove infected plants; control whitefly populations",
        "preventive": "Use resistant varieties; control whitefly; use reflective mulches"
    },
    "Wheat Healthy": {
        "chemical": "Maintain regular monitoring and preventive care",
        "organic": "Organic farming practices",
        "preventive": "Regular field checks and proper sanitation"
    },
    "Wheat Septoria": {
        "chemical": "Apply triazole fungicides like propiconazole every 10-14 days",
        "organic": "Remove infected leaf debris; use resistant varieties",
        "preventive": "Crop rotation; plow under infected crop residue"
    },
    "Wheat Stripe Rust": {
        "chemical": "Apply strobilurin or triazole fungicides",
        "organic": "Use resistant varieties; remove infected plant parts",
        "preventive": "Plant resistant varieties; monitor weather conditions"
    }
}

# Clear existing remedies
Remedy.objects.all().delete()
print("Cleared old remedies\n")

# Add remedies to each disease
for class_id, disease_name in labels.items():
    try:
        disease = Disease.objects.get(name=disease_name)
        
        # Get remedies for this disease
        if disease_name in DISEASE_REMEDIES:
            remedies = DISEASE_REMEDIES[disease_name]
            for remedy_type in ['chemical', 'organic', 'preventive']:
                remedy_text = remedies[remedy_type]
                remedy = Remedy.objects.create(
                    disease=disease,
                    remedy_text=remedy_text,
                    remedy_type=remedy_type
                )
                print(f"✓ {disease_name} - {remedy_type.title()}")
        else:
            print(f"⚠ {disease_name} - No remedies found (using defaults)")
            # Add default remedies if not found
            for remedy_type in ['chemical', 'organic', 'preventive']:
                remedy = Remedy.objects.create(
                    disease=disease,
                    remedy_text=f"Please consult agricultural expert for {disease_name}",
                    remedy_type=remedy_type
                )
    except Disease.DoesNotExist:
        print(f"Disease '{disease_name}' not found in database")

print(f"\nTotal remedies added: {Remedy.objects.count()}")

