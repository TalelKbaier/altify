# -*- coding: utf-8 -*-
# prompt_services.py - Service pour gérer les prompts personnalisés

import json
from typing import Dict, Union


class CustomPromptGenerator:
    """Générateur de prompts personnalisés pour l'ALT text"""
    
    # Nouveau prompt personnalisé avec variables - Version optimisée
    CUSTOM_PROMPT_TEMPLATE = (
        "🧠 Prompt final optimisé : Génération d'ALT text SEO à partir d'image\n\n"
        "Vous êtes un assistant IA expert en génération de textes alternatifs (balises ALT) "
        "optimisés pour le référencement (SEO), rédigés en français naturel et fluide.\n"
        "Votre mission est d'analyser l'image fournie et de produire des descriptions concis, "
        "informatives et pertinentes pour les moteurs de recherche.\n\n"
        "🎯 Objectif :\n"
        "Créer des balises ALT claires, naturelles et optimisées SEO, décrivant le sujet principal "
        "de l'image, l'action ou le contexte visible, tout élément visuel pertinent pour l'intention "
        "de recherche.\n\n"
        "📋 Instructions détaillées :\n"
        "- Langue : {language}\n"
        "- Sujet principal : {main_subject}\n"
        "- Action / Contexte : {action_context}\n"
        "- Localité : {locality}\n"
        "- Objectif SEO / mot-clé : {keyword_instruction}\n"
        "- Nombre de suggestions : {number_of_suggestions}\n"
        "- Longueur maximale par description : {max_length} caractères\n"
        "- Style : naturel, fluide, sans mot-clé forcé, ni répétition\n"
        "- Chaque ALT text doit contenir 8 à 12 mots\n\n"
        "🧩 Format de sortie JSON obligatoire :\n"
        '{{"1": "Description ALT 1", "2": "Description ALT 2", "3": "Description ALT 3"}}\n\n'
        "🔍 Tâche :\n"
        "Analysez attentivement l'image fournie et générez les balises ALT demandées, "
        "en respectant scrupuleusement les paramètres ci-dessus."
    )
    
    @staticmethod
    def build_custom_prompt(
        keyword: str = "",
        language: str = "français", 
        main_subject: str = "",
        action_context: str = "",
        locality: str = "",
        max_length: int = 75,
        number_of_suggestions: int = 3,
        custom_template: str = ""
    ) -> str:
        """Construit le prompt personnalisé avec les variables"""
        
        # Construire l'instruction du mot-clé seulement s'il est fourni
        if keyword and keyword.strip():
            keyword_instruction = f"Intègre le mot-clé [{keyword}] de manière fluide, sans répétition ni ton familier. "
        else:
            keyword_instruction = ""
        
        # Utiliser le template personnalisé s'il est fourni, sinon utiliser le template par défaut
        template = custom_template if custom_template and custom_template.strip() else CustomPromptGenerator.CUSTOM_PROMPT_TEMPLATE
        
        return template.format(
            keyword_instruction=keyword_instruction,
            language=language,
            main_subject=main_subject or "à déterminer d'après l'image",
            action_context=action_context or "à déterminer d'après l'image",
            locality=locality or "non spécifiée",
            max_length=max_length,
            number_of_suggestions=number_of_suggestions
        )
    
    @staticmethod
    def generate_custom_prompt(
        keyword: str = "",
        language: str = "français",
        main_subject: str = "",
        action_context: str = "",
        locality: str = "",
        max_length: int = 75,
        result_count: int = 3,
        custom_template: str = ""
    ) -> Dict[str, Union[str, int]]:
        """Génère les données de prompt personnalisé au format attendu par les vues"""
        
        return {
            "prompt_type": "custom_seo",
            "keyword": keyword or "image pertinente",
            "language": language,
            "main_subject": main_subject or "à déterminer d'après l'image",
            "action_context": action_context or "à déterminer d'après l'image",
            "locality": locality or "non spécifiée",
            "max_length": max_length,
            "number_of_suggestions": result_count,
            "prompt_text": CustomPromptGenerator.build_custom_prompt(
                keyword=keyword,
                language=language,
                main_subject=main_subject or "à déterminer d'après l'image",
                action_context=action_context or "à déterminer d'après l'image",
                locality=locality or "non spécifiée",
                max_length=max_length,
                number_of_suggestions=result_count,
                custom_template=custom_template
            )
        }
    
    @staticmethod
    def prepare_custom_input(
        keyword: str = "",
        language: str = "français",
        main_subject: str = "",
        action_context: str = "",
        activity: str = "",
        address: str = "",
        max_length: int = 75,
        number_of_suggestions: int = 3
    ) -> Dict[str, Union[str, int]]:
        """Prépare l'input pour les modèles IA avec le nouveau format"""
        
        return {
            "prompt_type": "custom_seo",
            "keyword": keyword,
            "language": language,
            "main_subject": main_subject,
            "action_context": action_context,
            "activity": activity,
            "address": address,
            "max_length": max_length,
            "number_of_suggestions": number_of_suggestions
        }


# Fonctions pour les modèles IA utilisant le prompt personnalisé
def gemini_flash_custom(base64_image_str: str, input_json: Dict) -> Dict[str, str]:
    """Gemini Flash avec prompt personnalisé"""
    from .gemini_services import GeminiAltTextGenerator
    import json
    
    print(f"🔍 DEBUG gemini_flash_custom appelé avec: {input_json}")
    
    # Utiliser directement le prompt_text s'il est déjà construit
    if "prompt_text" in input_json:
        custom_prompt = input_json["prompt_text"]
    else:
        # Construire le prompt personnalisé si pas déjà construit
        custom_prompt = CustomPromptGenerator.build_custom_prompt(
            keyword=input_json.get("keyword", ""),
            language=input_json.get("language", "français"),
            main_subject=input_json.get("main_subject", "à déterminer d'après l'image"),
            action_context=input_json.get("action_context", "à déterminer d'après l'image"),
            locality=input_json.get("locality", "non spécifiée"),
            max_length=input_json.get("max_length", 75),
            number_of_suggestions=input_json.get("number_of_suggestions", 3)
        )
    
    print(f"🔍 DEBUG Custom Prompt: {custom_prompt[:200]}...")
    
    # Créer un générateur Gemini avec le prompt personnalisé
    class CustomGeminiGenerator(GeminiAltTextGenerator):
        def __init__(self):
            # Utiliser le nom de modèle compatible avec l'API Gen AI v1beta
            # Les modèles disponibles sont: gemini-2.0-flash-exp, gemini-1.5-pro, gemini-1.5-flash-8b
            super().__init__("gemini-2.0-flash-exp")
            self.SYSTEM_INSTRUCTION = custom_prompt
    
    generator = CustomGeminiGenerator()
    
    # Passer un input simple - juste "Analyse cette image"
    simple_input = {"request": "Analyse cette image selon les instructions."}
    
    print(f"🔍 DEBUG Avant appel generate: simple_input = {simple_input}")
    
    try:
        result = generator.generate(base64_image_str, simple_input)
        print(f"🔍 DEBUG Résultat generate: {result}")
        return result
    except Exception as e:
        print(f"🔥 ERREUR dans gemini_flash_custom: {repr(e)}")
        import traceback
        print(f"🔥 TRACEBACK gemini_flash_custom: {traceback.format_exc()}")
        raise


def gpt_4o_custom(base64_image_str: str, input_json: Dict) -> Dict[str, str]:
    """GPT-4o avec prompt personnalisé via G4F"""
    from .g4f_services import G4FBaseAltTextGenerator
    from g4f import Provider
    
    # Construire le prompt personnalisé
    custom_prompt = CustomPromptGenerator.build_custom_prompt(
        keyword=input_json.get("keyword", ""),
        language=input_json.get("language", "français"),
        main_subject=input_json.get("main_subject", ""),
        action_context=input_json.get("action_context", ""),
        locality=input_json.get("locality", "non spécifiée"),
        max_length=input_json.get("max_length", 75),
        number_of_suggestions=input_json.get("number_of_suggestions", 3)
    )
    
    class CustomG4FGenerator(G4FBaseAltTextGenerator):
        def __init__(self):
            super().__init__("gpt-4o-mini", Provider.OIVSCodeSer2)
            self.SYSTEM_INSTRUCTION = custom_prompt
    
    generator = CustomG4FGenerator()
    return generator.generate(base64_image_str, input_json)