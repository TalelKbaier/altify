from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import uuid
import os


def image_upload_path(instance, filename):
    """Définit le chemin d'upload pour les images"""
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4()}.{ext}"
    user_id = str(instance.user.id) if instance.user else 'anonymous'
    return os.path.join('images', user_id, filename)


class UserSettings(models.Model):
    """Paramètres utilisateur pour l'application Altify"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='altify_settings')
    
    # Paramètres par défaut
    default_activity = models.CharField(max_length=255, blank=True, default='')
    default_address = models.CharField(max_length=255, blank=True, default='')
    default_keywords = models.CharField(max_length=500, blank=True, default='')
    
    # Paramètres de génération
    default_alt_length = models.IntegerField(default=75)
    default_result_count = models.IntegerField(default=3)
    include_address_by_default = models.BooleanField(default=True)
    default_ai_model = models.CharField(max_length=100, default='⭐ Gemini Flash (Personnalisé)')
    
    # Nouveaux paramètres pour la configuration
    default_language = models.CharField(max_length=50, default='français')
    
    # Thème
    dark_mode = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        username = self.user.username if self.user else "Anonyme"
        return f"Settings pour {username}"


class ImageUpload(models.Model):
    """Modèle pour stocker les images uploadées"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='uploaded_images', null=True, blank=True)
    
    # Fichier image
    image = models.ImageField(upload_to=image_upload_path)
    original_filename = models.CharField(max_length=255)
    file_size = models.IntegerField()  # en bytes
    
    # Métadonnées d'upload
    uploaded_at = models.DateTimeField(auto_now_add=True)
    processed = models.BooleanField(default=False)
    
    # Image encodée en base64 pour l'IA (optionnel, pour éviter de re-traiter)
    image_base64 = models.TextField(blank=True, null=True)
    
    def __str__(self):
        username = self.user.username if self.user else "Anonyme"
        return f"{self.original_filename} - {username}"
    
    @property
    def file_size_kb(self):
        return self.file_size / 1024
    
    class Meta:
        ordering = ['-uploaded_at']


class AltTextGeneration(models.Model):
    """Modèle pour stocker les générations d'alt text"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='alt_generations', null=True, blank=True)
    image = models.ForeignKey(ImageUpload, on_delete=models.CASCADE, related_name='alt_generations')
    
    # Paramètres de génération
    activity = models.CharField(max_length=255, blank=True)
    address = models.CharField(max_length=255, blank=True)
    keywords = models.CharField(max_length=500, blank=True)
    sage_code = models.CharField(max_length=50, blank=True)
    
    # Paramètres IA
    ai_model = models.CharField(max_length=100)
    max_length = models.IntegerField()
    result_count = models.IntegerField()
    include_address = models.BooleanField(default=True)
    
    # Prompt utilisé
    prompt_used = models.TextField()
    
    # Statut
    status = models.CharField(max_length=20, choices=[
        ('pending', 'En attente'),
        ('processing', 'En cours'),
        ('completed', 'Terminé'),
        ('failed', 'Échec'),
    ], default='pending')
    
    # Résultats
    generated_texts = models.JSONField(default=dict)  # {1: "text1", 2: "text2", ...}
    error_message = models.TextField(blank=True, null=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    
    def __str__(self):
        return f"Génération {self.id} - {self.image.original_filename}"
    
    def mark_completed(self, results):
        """Marquer la génération comme terminée avec les résultats"""
        self.status = 'completed'
        self.generated_texts = results
        self.completed_at = timezone.now()
        self.save()
    
    def mark_failed(self, error):
        """Marquer la génération comme échouée"""
        self.status = 'failed'
        self.error_message = str(error)
        self.completed_at = timezone.now()
        self.save()
    
    class Meta:
        ordering = ['-created_at']


class SageCodeCache(models.Model):
    """Cache pour les recherches de codes Sage"""
    sage_code = models.CharField(max_length=50, unique=True)
    
    # Données récupérées
    name = models.CharField(max_length=255)
    main_locality = models.CharField(max_length=255, blank=True)
    billing_city = models.CharField(max_length=255, blank=True)
    industry = models.CharField(max_length=255, blank=True)
    code_ape = models.CharField(max_length=255, blank=True)
    seo_keywords = models.CharField(max_length=500, blank=True)
    
    # Statut du cache
    is_valid = models.BooleanField(default=True)
    last_updated = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Sage {self.sage_code} - {self.name}"
    
    class Meta:
        ordering = ['-created_at']


class ActivityType(models.Model):
    """Types d'activités prédéfinis"""
    name = models.CharField(max_length=255, unique=True)
    category = models.CharField(max_length=100, blank=True)
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['name']
