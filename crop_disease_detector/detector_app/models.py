from django.db import models
from django.contrib.auth.models import User # Use Django's built-in User model

class Disease(models.Model):
    # Represents a specific crop disease
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField()
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class Remedy(models.Model):
    # Recommended treatments for a disease
    disease = models.ForeignKey(Disease, on_delete=models.CASCADE, related_name='remedies')
    remedy_text = models.TextField()
    remedy_type = models.CharField(max_length=50, choices=[
        ('chemical', 'Chemical'),
        ('organic', 'Organic'),
        ('preventive', 'Preventive'),
    ])

    def __str__(self):
        return f"{self.disease.name} - {self.remedy_type}"

class UserHistory(models.Model):
    # Stores the record of each prediction
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='detection_history')
    uploaded_image = models.ImageField(upload_to='user_uploads/%Y/%m/%d/')
    detected_disease = models.ForeignKey(Disease, on_delete=models.SET_NULL, null=True, blank=True)
    confidence_score = models.FloatField(null=True, blank=True)
    prediction_time = models.DateTimeField(auto_now_add=True)
    raw_prediction_result = models.JSONField(null=True, blank=True) # Store full model output if needed

    def __str__(self):
        return f"{self.user.username} - {self.detected_disease.name if self.detected_disease else 'Undetected'}"