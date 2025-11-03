"""
Utilitaires pour le traitement d'images et autres fonctions communes
"""

import base64
import io
from PIL import Image
from django.core.files.uploadedfile import InMemoryUploadedFile
from .constants import Constants


def process_image_for_ai(image_file):
    """
    Traite une image uploadée pour l'IA:
    - Redimensionne si nécessaire
    - Convertit en base64
    - Vérifie la taille
    """
    try:
        # Ouvrir l'image avec Pillow
        image = Image.open(image_file)
        
        # Convertir en RGB si nécessaire
        if image.mode in ('RGBA', 'P'):
            image = image.convert('RGB')
        
        # Redimensionner si l'image est trop grande
        max_dim = Constants.MAX_DIMENSION
        if image.width > max_dim or image.height > max_dim:
            image.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
        
        # Convertir en bytes
        output = io.BytesIO()
        image.save(output, format='PNG', quality=85, optimize=True)
        image_bytes = output.getvalue()
        
        # Vérifier la taille
        if len(image_bytes) > Constants.MAX_FILE_SIZE_KB * 1024:
            # Réduire la qualité si trop gros
            output = io.BytesIO()
            image.save(output, format='JPEG', quality=60, optimize=True)
            image_bytes = output.getvalue()
        
        # Encoder en base64
        base64_string = base64.b64encode(image_bytes).decode('utf-8')
        
        return True, base64_string, len(image_bytes)
        
    except Exception as e:
        return False, str(e), 0


def validate_image_file(file):
    """
    Valide un fichier image uploadé
    """
    if not file:
        return False, "Aucun fichier fourni"
    
    # Vérifier l'extension
    file_extension = file.name.split('.')[-1].lower()
    if file_extension not in Constants.SUPPORTED_FORMATS:
        return False, f"Format non supporté. Formats acceptés: {', '.join(Constants.SUPPORTED_FORMATS)}"
    
    # Vérifier la taille du fichier
    if file.size > Constants.MAX_FILE_SIZE_KB * 1024 * 2:  # 2x la limite pour le processing
        return False, f"Fichier trop volumineux. Taille maximum: {Constants.MAX_FILE_SIZE_KB}KB"
    
    try:
        # Vérifier que c'est bien une image
        image = Image.open(file)
        image.verify()
        file.seek(0)  # Reset file pointer après verify()
        return True, "Fichier valide"
    except Exception as e:
        return False, f"Fichier image invalide: {str(e)}"


def construct_ai_prompt(activity, address, keywords, max_length, result_count, include_address=True):
    """
    Construit le prompt JSON pour l'IA
    """
    prompt_parts = {}
    
    if activity:
        prompt_parts["activity"] = activity
    
    if include_address and address:
        prompt_parts["adress"] = address  # Note: "adress" avec un seul 'd' comme dans l'original
    
    if keywords:
        prompt_parts["keywords"] = keywords
    
    prompt_parts["max_length"] = max_length
    prompt_parts["number_of_suggestions"] = result_count
    
    return prompt_parts


def copy_text_to_clipboard(text):
    """
    Prépare le texte pour être copié dans le presse-papiers côté client
    Cette fonction retourne le texte formaté pour JavaScript
    """
    return text.replace('"', '\\"').replace('\n', '\\n')


def sanitize_filename(text, max_length=100):
    """
    Nettoie un texte pour en faire un nom de fichier valide
    """
    import re
    
    # Supprimer les caractères non autorisés
    sanitized = re.sub(r'[<>:"/\\|?*]', ' ', text)
    
    # Supprimer les espaces multiples
    sanitized = ' '.join(sanitized.split())
    
    # Limiter la longueur
    if len(sanitized) > max_length:
        sanitized = sanitized[:max_length].rsplit(' ', 1)[0]
    
    return sanitized.strip() or "untitled"