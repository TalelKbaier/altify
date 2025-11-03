# -*- coding: utf-8 -*-
# g4f_services.py - Services G4F pour Django (IDENTIQUE À L'APP DESKTOP)

import base64
import json
from typing import Dict, Union
import g4f
from g4f import Provider
import logging

logger = logging.getLogger(__name__)


class G4FBaseAltTextGenerator:
    # Prompt IDENTIQUE à l'application desktop
    SYSTEM_INSTRUCTION = (
        "You are an expert AI assistant specialized in generating concise and descriptive image alternative texts "
        "(ALT TEXT) in French. Your primary role is to create high-quality, SEO-friendly, and informative descriptions "
        "for images, adhering to specific user-provided parameters.\n\n"
        "For every image you receive, you will also be provided with a JSON object containing the following keys:\n"
        "- \"activity\": (e.g., \"joiner\", \"software developer\", \"doctor\")\n"
        "- \"adress\": (mandatory location that MUST be included in every generated description)\n"
        "- \"keywords\": (optional, e.g., \"art, culture, history\")\n"
        "- \"max_length\": (character limit per suggestion)\n"
        "- \"number_of_suggestions\": (how many ALT text suggestions to generate)\n\n"
        "Your task is to return a JSON object like:\n"
        "{\n  \"1\": \"Description 1\",\n  \"2\": \"Description 2\"\n}\n\n"
        "Guidelines:\n"
        "1. Respect 'max_length'.\n"
        "2. Always include the 'adress'.\n"
        "3. Write in French.\n"
        "4. Match the image context.\n"
        "5. Use 'keywords' only if they fit.\n"
        "6. Ensure number of keys == 'number_of_suggestions'.\n"
        "7. IMPORTANT: Each description MUST strictly adhere to the 'max_length' limit. If necessary, shorten sentences without losing the meaning."
    )

    def __init__(self, model: str, provider: Provider):
        self.model = model
        self.provider = provider

    @staticmethod
    def _normalize_json(input_json: Union[str, Dict]) -> str:
        if input_json is None:
            raise ValueError("input_json cannot be None.")
        return input_json if isinstance(input_json, str) else json.dumps(input_json, ensure_ascii=False, indent=2)

    @staticmethod
    def _decode_image(base64_image_str: Union[str, Dict]) -> str:
        if isinstance(base64_image_str, dict):
            # Try to extract value if user passed {'image': base64_str}
            base64_image_str = base64_image_str.get("image")

        if not isinstance(base64_image_str, str):
            raise ValueError("Image must be a base64 string.")

        try:
            base64.b64decode(base64_image_str) 
            return base64_image_str
        except base64.binascii.Error as e:
            raise ValueError("Invalid base64 image data.") from e

    def generate(self, base64_image_str: str, input_json: Union[str, Dict]) -> Dict[str, str]:
        input_json_str = self._normalize_json(input_json)
        image_base64 = self._decode_image(base64_image_str)

        try:
            logger.info(f"🚀 G4F: {self.model} via {self.provider}")
            
            response = g4f.ChatCompletion.create(
                model=self.model,
                provider=self.provider,
                messages=[
                    {"role": "system", "content": self.SYSTEM_INSTRUCTION},
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": f"Voici les paramètres utilisateur :\n{input_json_str}"},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{image_base64}"
                                }
                            }
                        ]
                    }
                ]
            )
        except Exception as e:
            logger.error(f"Erreur G4F: {str(e)}")
            raise RuntimeError(f"🔥 Erreur G4F: {str(e)}")

        logger.info(f"✅ Réponse G4F: {response}")
        try:
            cleaned = str(response).replace("```json", "").replace("```", "").strip()
            return json.loads(cleaned)
        except json.JSONDecodeError as e:
            logger.error(f"Erreur JSON: {response}")
            raise ValueError(f"❌ Erreur: Réponse invalide")


# FONCTIONS IDENTIQUES À L'APP DESKTOP
def qwen_vision_72b(base64_image_str: str, input_json: Union[str, Dict]):
    """Qwen 2.5 Vision 72b - Provider Together"""
    generator = G4FBaseAltTextGenerator(
        model="qwen-2.5-vl-72b",
        provider=Provider.Together
    )
    return generator.generate(base64_image_str, input_json)


def gpt_4o(base64_image_str: str, input_json: Union[str, Dict]):
    """GPT-4o - Provider OIVSCodeSer2"""
    generator = G4FBaseAltTextGenerator(
        model="gpt-4o-mini",
        provider=Provider.OIVSCodeSer2
    )
    return generator.generate(base64_image_str, input_json)


def gpt_4_1_mini(base64_image_str: str, input_json: Union[str, Dict]):
    """GPT-4.1 Mini - Provider OIVSCodeSer0501"""
    generator = G4FBaseAltTextGenerator(
        model="gpt-4.1-mini",
        provider=Provider.OIVSCodeSer0501
    )
    return generator.generate(base64_image_str, input_json)


def gpt_o4_mini(base64_image_str: str, input_json: Union[str, Dict]):
    """GPT O4 Mini - Provider PollinationsAI"""
    generator = G4FBaseAltTextGenerator(
        model="o4-mini",
        provider=Provider.PollinationsAI
    )
    return generator.generate(base64_image_str, input_json)


# MODÈLES G4F GRATUITS SUPPLÉMENTAIRES (utilisant le provider automatique)
def gpt_4o_mini_free(base64_image_str: str, input_json: Union[str, Dict]):
    """GPT-4o-mini GRATUIT via G4F (provider automatique)"""
    try:
        response = g4f.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": G4FBaseAltTextGenerator.SYSTEM_INSTRUCTION},
                {
                    "role": "user", 
                    "content": f"Voici les paramètres utilisateur :\n{json.dumps(input_json, ensure_ascii=False) if isinstance(input_json, dict) else input_json}\n\nAnalysez cette image et générez les textes alternatifs demandés."
                }
            ]
        )
        cleaned = str(response).replace("```json", "").replace("```", "").strip()
        if "{" in cleaned and "}" in cleaned:
            start = cleaned.find("{")
            end = cleaned.rfind("}") + 1
            json_part = cleaned[start:end]
            return json.loads(json_part)
        return json.loads(cleaned)
    except Exception as e:
        raise RuntimeError(f"🔥 Erreur GPT-4o-mini gratuit: {str(e)}")


def gpt_4_turbo_free(base64_image_str: str, input_json: Union[str, Dict]):
    """GPT-4 Turbo GRATUIT via G4F (provider automatique)"""
    try:
        response = g4f.ChatCompletion.create(
            model="gpt-4-turbo",
            messages=[
                {"role": "system", "content": G4FBaseAltTextGenerator.SYSTEM_INSTRUCTION},
                {
                    "role": "user", 
                    "content": f"Voici les paramètres utilisateur :\n{json.dumps(input_json, ensure_ascii=False) if isinstance(input_json, dict) else input_json}\n\nAnalysez cette image et générez les textes alternatifs demandés."
                }
            ]
        )
        cleaned = str(response).replace("```json", "").replace("```", "").strip()
        if "{" in cleaned and "}" in cleaned:
            start = cleaned.find("{")
            end = cleaned.rfind("}") + 1
            json_part = cleaned[start:end]
            return json.loads(json_part)
        return json.loads(cleaned)
    except Exception as e:
        raise RuntimeError(f"🔥 Erreur GPT-4 Turbo gratuit: {str(e)}")


def claude_3_free(base64_image_str: str, input_json: Union[str, Dict]):
    """Claude 3 GRATUIT via G4F (provider automatique)"""
    try:
        response = g4f.ChatCompletion.create(
            model="claude-3-haiku",  # Utilisons claude-3-haiku au lieu de sonnet
            messages=[
                {"role": "system", "content": G4FBaseAltTextGenerator.SYSTEM_INSTRUCTION},
                {
                    "role": "user", 
                    "content": f"Voici les paramètres utilisateur :\n{json.dumps(input_json, ensure_ascii=False) if isinstance(input_json, dict) else input_json}\n\nAnalysez cette image et générez les textes alternatifs demandés."
                }
            ]
        )
        cleaned = str(response).replace("```json", "").replace("```", "").strip()
        if "{" in cleaned and "}" in cleaned:
            start = cleaned.find("{")
            end = cleaned.rfind("}") + 1
            json_part = cleaned[start:end]
            return json.loads(json_part)
        return json.loads(cleaned)
    except Exception as e:
        raise RuntimeError(f"🔥 Erreur Claude 3 gratuit: {str(e)}")


def gemini_pro_free(base64_image_str: str, input_json: Union[str, Dict]):
    """Gemini Pro GRATUIT via G4F (provider automatique)"""
    try:
        response = g4f.ChatCompletion.create(
            model="gemini",  # Nom simplifié
            messages=[
                {"role": "system", "content": G4FBaseAltTextGenerator.SYSTEM_INSTRUCTION},
                {
                    "role": "user", 
                    "content": f"Voici les paramètres utilisateur :\n{json.dumps(input_json, ensure_ascii=False) if isinstance(input_json, dict) else input_json}\n\nAnalysez cette image et générez les textes alternatifs demandés."
                }
            ]
        )
        cleaned = str(response).replace("```json", "").replace("```", "").strip()
        if "{" in cleaned and "}" in cleaned:
            start = cleaned.find("{")
            end = cleaned.rfind("}") + 1
            json_part = cleaned[start:end]
            return json.loads(json_part)
        return json.loads(cleaned)
    except Exception as e:
        raise RuntimeError(f"🔥 Erreur Gemini Pro gratuit: {str(e)}")


def llama_vision_free(base64_image_str: str, input_json: Union[str, Dict]):
    """Llama Vision GRATUIT via G4F (provider automatique)"""
    try:
        response = g4f.ChatCompletion.create(
            model="llama-3.2-90b-vision",  # Version plus récente
            messages=[
                {"role": "system", "content": G4FBaseAltTextGenerator.SYSTEM_INSTRUCTION},
                {
                    "role": "user", 
                    "content": f"Voici les paramètres utilisateur :\n{json.dumps(input_json, ensure_ascii=False) if isinstance(input_json, dict) else input_json}\n\nAnalysez cette image et générez les textes alternatifs demandés."
                }
            ]
        )
        cleaned = str(response).replace("```json", "").replace("```", "").strip()
        if "{" in cleaned and "}" in cleaned:
            start = cleaned.find("{")
            end = cleaned.rfind("}") + 1
            json_part = cleaned[start:end]
            return json.loads(json_part)
        return json.loads(cleaned)
    except Exception as e:
        raise RuntimeError(f"🔥 Erreur Llama Vision gratuit: {str(e)}")