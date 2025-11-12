import os
import numpy as np
import json

# Django Core Imports
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.conf import settings

# CRITICAL FIX: Import custom Forms and Models
from .forms import ImageUploadForm, CustomSignUpForm, CustomLoginForm
from .models import Disease, UserHistory 

# AI Model Imports
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
from PIL import Image

# --- Global AI Model Loading (Do this once!) ---
# Variables initialized for safety
CNN_MODEL = None
CLASS_LABELS = {}
IMG_SIZE = (224, 224) 

try:
    # Ensure the 'ai_model' directory is in the project root
    MODEL_PATH = os.path.join(settings.BASE_DIR, 'ai_model', 'cnn_model.h5')
    LABEL_MAP_PATH = os.path.join(settings.BASE_DIR, 'ai_model', 'labels.json')
    
    print(f"[DEBUG] MODEL_PATH: {MODEL_PATH}")
    print(f"[DEBUG] LABEL_MAP_PATH: {LABEL_MAP_PATH}")
    print(f"[DEBUG] Model exists: {os.path.exists(MODEL_PATH)}")
    print(f"[DEBUG] Labels exist: {os.path.exists(LABEL_MAP_PATH)}")
    
    # Load the pre-trained Keras model
    if os.path.exists(MODEL_PATH):
        CNN_MODEL = load_model(MODEL_PATH)
        print(f"[DEBUG] Model loaded successfully")
    else:
        print(f"[ERROR] Model file not found at: {MODEL_PATH}")
    
    # Load the class labels
    if os.path.exists(LABEL_MAP_PATH):
        with open(LABEL_MAP_PATH, 'r') as f:
            CLASS_LABELS = json.load(f)
        print(f"[DEBUG] Labels loaded successfully: {CLASS_LABELS}")
    else:
        print(f"[ERROR] Labels file not found at: {LABEL_MAP_PATH}")

except Exception as e:
    print(f"[ERROR] Error loading AI model: {e}")
    import traceback
    traceback.print_exc()


# Helper Functions for AI (No change) ---

def preprocess_image(img_path):
    """
    Handles image preprocessing for the CNN model.
    """
    img = Image.open(img_path)
    img = img.resize(IMG_SIZE)
    img_array = image.img_to_array(img)
    img_array = np.expand_dims(img_array, axis=0)
    img_array = img_array / 255.0 
    return img_array

def predict_disease(processed_image_array):
    """
    Passes the image array to the loaded CNN model for prediction.
    """
    if not CNN_MODEL:
        print("[ERROR] CNN Model is not loaded!")
        return 'Model Not Loaded', 0.0, None
    
    predictions = CNN_MODEL.predict(processed_image_array)
    predicted_class_index = np.argmax(predictions[0])
    confidence = np.max(predictions[0]) * 100
    predicted_disease_name = CLASS_LABELS.get(str(predicted_class_index), 'Unknown Disease')
    
    print(f"[PREDICTION] Predicted class index: {predicted_class_index}")
    print(f"[PREDICTION] Confidence: {confidence:.2f}%")
    print(f"[PREDICTION] Disease name: {predicted_disease_name}")
    print(f"[PREDICTION] Available classes: {list(CLASS_LABELS.keys())[:10]}... (showing first 10)")
    
    return predicted_disease_name, confidence, predictions.tolist()

# --- Core User Views ---

@login_required
def upload_and_predict_view(request):
    """Handles image upload, runs prediction, and saves history."""
    if request.method == 'POST':
        form = ImageUploadForm(request.POST, request.FILES)
        if form.is_valid():
            history_entry = form.save(commit=False)
            history_entry.user = request.user
            history_entry.save()
            
            image_path = history_entry.uploaded_image.path
            processed_img = preprocess_image(image_path)
            
            disease_name, confidence, raw_results = predict_disease(processed_img)
            
            try:
                detected_disease_obj = Disease.objects.get(name__iexact=disease_name)
            except Disease.DoesNotExist:
                detected_disease_obj = None

            history_entry.detected_disease = detected_disease_obj
            history_entry.confidence_score = confidence
            history_entry.raw_prediction_result = raw_results
            history_entry.save()
            
            return redirect('detection_result', history_id=history_entry.id)
    else:
        form = ImageUploadForm()

    return render(request, 'detector_app/upload.html', {'form': form})

@login_required
def detection_result_view(request, history_id):
    """Displays the detection result and remedies for a specific history entry."""
    history_entry = get_object_or_404(UserHistory, id=history_id, user=request.user)
    
    context = {
        'entry': history_entry,
        'remedies': history_entry.detected_disease.remedies.all() if history_entry.detected_disease else [],
    }
    return render(request, 'detector_app/result.html', context)

@login_required
def user_history_view(request):
    """Displays a list of the user's past uploads and prediction results."""
    history = UserHistory.objects.filter(user=request.user).order_by('-prediction_time')
    return render(request, 'detector_app/history.html', {'history': history})


@login_required
def delete_history_view(request, history_id):
    """Handles the deletion of a specific history entry."""
    # Ensure the user can only delete their own history entry
    history_entry = get_object_or_404(UserHistory, id=history_id, user=request.user)

    if request.method == 'POST':
        # Delete the entry
        history_entry.delete()
        # Optionally, delete the uploaded file from the media storage as well
        if history_entry.uploaded_image:
            if os.path.exists(history_entry.uploaded_image.path):
                os.remove(history_entry.uploaded_image.path)
        
        # Redirect back to the history list
        return redirect('history_page')
    
    # For a GET request, render a confirmation template (optional, but good practice)
    # We will skip the confirmation template for simplicity and rely on the button confirmation
    return redirect('history_page') # Redirect back if accessed via GET

def login_view(request):
    """Handles user login with email and password."""
    if request.method == 'POST':
        form = CustomLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            next_url = request.POST.get('next', '').strip() or 'upload_page'
            return redirect(next_url)
    else:
        form = CustomLoginForm()
    
    return render(request, 'registration/login.html', {'form': form})


def logout_view(request):
    """Handles user logout."""
    logout(request)
    return redirect('login')


def signup_view(request):
    """Handles user registration with email, username, and password."""
    if request.method == 'POST':
        form = CustomSignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Automatically log the user in after signup
            login(request, user)
            return redirect('upload_page')  # Redirect to upload page after signup
    else:
        form = CustomSignUpForm()
        
    return render(request, 'registration/signup.html', {'form': form})