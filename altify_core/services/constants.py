"""
Constants pour l'application Altify Web Django
"""

from .gemini_services import gemini_flash, learnlm_2_0, gemma_3, gemma_3_4b
from .g4f_services import (
    qwen_vision_72b, gpt_4o, gpt_4_1_mini, gpt_o4_mini,
    gpt_4o_mini_free, gpt_4_turbo_free, claude_3_free, gemini_pro_free, llama_vision_free
)
from .huggingface_services import Qwen2, aya_vision_8, aya_vision_32, llama_4_12
from .prompt_services import gemini_flash_custom, gpt_4o_custom


class Constants:
    """Constantes de l'application Altify"""
    
    ACTIVITY_TYPES = [
        "Motorcycle Mechanic",
        "Car Mechanic", 
        "Gardener",
        "Electrician",
        "Plumber",
        "Carpenter",
        "House Painter",
        "Blacksmith",
        "Welder",
        "Bricklayer",
        "Tiler",
        "Air Conditioning Technician",
        "Refrigeration Technician",
        "Truck Driver",
        "Bus Driver",
        "Taxi Driver",
        "Baker",
        "Butcher",
        "Fisherman",
        "Farmer",
        "Tailor",
        "Shoemaker",
        "Glass Installer",
        "Furniture Assembler",
        "Building Guard",
        "Cleaning Worker",
        "Construction Worker",
        "Heavy Machinery Operator",
        "Mechanic Assistant",
    ]

    # Paramètres de longueur du texte alternatif (NOUVEAUX DÉFAUTS)
    ALT_MAX_LENGTH_MIN = 15
    ALT_MAX_LENGTH_MAX = 100
    ALT_MAX_LENGTH_DEFAULT = 75  # Nouveau défaut: 75 caractères
    
    # Paramètres de nombre de résultats (NOUVEAU DÉFAUT)
    RESULT_NUMBER_MIN = 1
    RESULT_NUMBER_MAX = 5
    RESULT_NUMBER_DEFAULT = 3  # Nouveau défaut: 3 résultats

    # Constantes de traitement d'image
    MAX_DIMENSION = 700
    MAX_FILE_SIZE_KB = 10240  # 10 MB
    SUPPORTED_FORMATS = ['png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp']

    # Dictionnaire des modèles IA - GEMINI PAR DÉFAUT EN PREMIER
    AI_MODELS_DICT = {
        # ⭐ MODÈLES RECOMMANDÉS AVEC PROMPT PERSONNALISÉ
        "⭐ Gemini Flash (Personnalisé)": gemini_flash_custom,
        "⭐ GPT-4o (Personnalisé)": gpt_4o_custom,
        
        # 💳 MODÈLES GEMINI (Clés API configurées)
        "Gemini 1.5 Flash": gemini_flash,
        "learnlm 2.0": learnlm_2_0,
        "gemma 3 27b (Beta)": gemma_3,
        "gemma 3 4b (Beta)": gemma_3_4b,
        
        # 🆓 MODÈLES G4F GRATUITS (Recommandés)
        "🆓 GPT-4o-mini (Gratuit)": gpt_4o_mini_free,
        "🆓 GPT-4 Turbo (Gratuit)": gpt_4_turbo_free,
        "🆓 Claude 3 (Gratuit)": claude_3_free,
        "🆓 Gemini Pro (Gratuit)": gemini_pro_free,
        "🆓 Llama Vision (Gratuit)": llama_vision_free,
        
        # 📱 MODÈLES IDENTIQUES À L'APP DESKTOP
        "Gpt 4o": gpt_4o,
        "Gpt 4.1 Mini": gpt_4_1_mini,
        "Qwen 2.5 Vision 72b": qwen_vision_72b,
        "Gpt O4 (Slow)": gpt_o4_mini,
        "llama 4 12b": llama_4_12,
        "Qwen 2": Qwen2,
        "aya vision 32b (Beta)": aya_vision_32,
        "aya vision 8b (Beta)": aya_vision_8,
    }
    
    # Messages d'erreur
    ERROR_MESSAGES = {
        'INVALID_IMAGE': 'Format d\'image non supporté',
        'IMAGE_TOO_LARGE': f'L\'image dépasse la taille maximum de {MAX_FILE_SIZE_KB}KB',
        'PROCESSING_ERROR': 'Erreur lors du traitement de l\'image',
        'API_ERROR': 'Erreur lors de la communication avec l\'API',
        'NO_API_KEY': 'Clé API non configurée',
    }