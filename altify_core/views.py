import json
import logging
import os
from typing import Dict, Any

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.views.generic import TemplateView, View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.http import JsonResponse, HttpResponse, Http404
from django.conf import settings
from django.core.files.storage import default_storage
from django.core.exceptions import ValidationError

from .models import UserSettings, ImageUpload, AltTextGeneration, SageCodeCache, ActivityType
from .services.constants import Constants
from .services.utils import process_image_for_ai, validate_image_file, construct_ai_prompt
from .services.fetch_dp_services import DPClient

logger = logging.getLogger(__name__)


class HomeView(TemplateView):
    """Vue principale de l'application"""
    template_name = 'altify_core/home.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({
            'activity_types': Constants.ACTIVITY_TYPES,
            'ai_models': list(Constants.AI_MODELS_DICT.keys()),
        })
        return context


class HistoryView(TemplateView):
    """Vue de l'historique des générations"""
    template_name = 'altify_core/history.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.user.is_authenticated:
            context['generations'] = AltTextGeneration.objects.filter(
                user=self.request.user
            ).select_related('image')[:50]
        return context


class ConfigView(TemplateView):
    """Vue de configuration de l'application"""
    template_name = 'altify_core/config.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Lire les clés API actuelles depuis .env
        env_path = os.path.join(settings.BASE_DIR, '.env')
        current_gemini_key = os.getenv('GEMINI_API_KEY', '')
        current_huggingface_key = os.getenv('HUGGINGFACE_API_KEY', '')
        
        # Masquer partiellement les clés pour la sécurité
        if current_gemini_key:
            current_gemini_key = current_gemini_key[:10] + '...' + current_gemini_key[-6:]
        if current_huggingface_key:
            current_huggingface_key = current_huggingface_key[:8] + '...' + current_huggingface_key[-6:]
        
        context.update({
            'current_gemini_key': current_gemini_key,
            'current_huggingface_key': current_huggingface_key,
            'ai_models': list(Constants.AI_MODELS_DICT.keys())
        })
        return context


class SaveApiConfigView(View):
    """API pour sauvegarder la configuration des clés API"""
    
    def post(self, request):
        try:
            data = json.loads(request.body)
            gemini_key = data.get('gemini_key', '').strip()
            huggingface_key = data.get('huggingface_key', '').strip()
            
            if not gemini_key or not huggingface_key:
                return JsonResponse({'success': False, 'error': 'Toutes les clés sont requises'})
            
            # Mettre à jour le fichier .env
            env_path = os.path.join(settings.BASE_DIR, '.env')
            env_content = []
            
            # Lire le fichier existant
            if os.path.exists(env_path):
                with open(env_path, 'r', encoding='utf-8') as f:
                    env_content = f.readlines()
            
            # Mettre à jour ou ajouter les clés
            gemini_updated = False
            huggingface_updated = False
            
            for i, line in enumerate(env_content):
                if line.startswith('GEMINI_API_KEY='):
                    env_content[i] = f'GEMINI_API_KEY={gemini_key}\n'
                    gemini_updated = True
                elif line.startswith('HUGGINGFACE_API_KEY='):
                    env_content[i] = f'HUGGINGFACE_API_KEY={huggingface_key}\n'
                    huggingface_updated = True
            
            # Ajouter les clés si elles n'existaient pas
            if not gemini_updated:
                env_content.append(f'GEMINI_API_KEY={gemini_key}\n')
            if not huggingface_updated:
                env_content.append(f'HUGGINGFACE_API_KEY={huggingface_key}\n')
            
            # Écrire le fichier
            with open(env_path, 'w', encoding='utf-8') as f:
                f.writelines(env_content)
            
            # Mettre à jour les variables d'environnement en cours
            os.environ['GEMINI_API_KEY'] = gemini_key
            os.environ['HUGGINGFACE_API_KEY'] = huggingface_key
            
            return JsonResponse({'success': True})
            
        except Exception as e:
            logger.error(f"Erreur sauvegarde API config: {str(e)}")
            return JsonResponse({'success': False, 'error': 'Erreur serveur'})


class SaveDefaultsView(View):
    """API pour sauvegarder les paramètres par défaut"""
    
    def post(self, request):
        try:
            data = json.loads(request.body)
            
            # Sauvegarder dans les paramètres utilisateur si connecté
            if request.user.is_authenticated:
                settings_obj, created = UserSettings.objects.get_or_create(
                    user=request.user
                )
                
                settings_obj.default_language = data.get('default_language', 'français')
                settings_obj.default_alt_length = data.get('default_length', 75)
                settings_obj.default_result_count = data.get('default_results', 3)
                settings_obj.default_keywords = data.get('default_keyword', '')
                settings_obj.default_ai_model = data.get('default_model', '⭐ Gemini Flash (Personnalisé)')
                settings_obj.save()
            
            # Mettre à jour également les constantes de l'application
            try:
                constants_path = os.path.join(settings.BASE_DIR, 'altify_core', 'services', 'constants.py')
                
                with open(constants_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Mettre à jour les valeurs par défaut
                new_length = data.get('default_length', 75)
                new_results = data.get('default_results', 3)
                
                # Remplacer les valeurs
                import re
                content = re.sub(
                    r'ALT_MAX_LENGTH_DEFAULT\s*=\s*\d+',
                    f'ALT_MAX_LENGTH_DEFAULT = {new_length}',
                    content
                )
                content = re.sub(
                    r'RESULT_NUMBER_DEFAULT\s*=\s*\d+',
                    f'RESULT_NUMBER_DEFAULT = {new_results}',
                    content
                )
                
                with open(constants_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                
            except Exception as e:
                logger.warning(f"Impossible de mettre à jour constants.py: {str(e)}")
            
            return JsonResponse({'success': True})
            
        except Exception as e:
            logger.error(f"Erreur sauvegarde defaults: {str(e)}")
            return JsonResponse({'success': False, 'error': 'Erreur serveur'})


class SettingsView(TemplateView):
    """Vue des paramètres utilisateur"""
    template_name = 'altify_core/settings.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.user.is_authenticated:
            settings_obj, created = UserSettings.objects.get_or_create(
                user=self.request.user
            )
            context['user_settings'] = settings_obj
        return context


class UploadImageView(View):
    """API pour uploader une image"""
    
    def post(self, request):
        try:
            # Créer un utilisateur anonyme si pas connecté
            user = request.user if request.user.is_authenticated else None
            
            files = request.FILES.getlist('images')
            if not files:
                return JsonResponse({'success': False, 'error': 'Aucun fichier fourni'})
            
            uploaded_images = []
            
            for file in files:
                # Valider le fichier
                is_valid, message = validate_image_file(file)
                if not is_valid:
                    return JsonResponse({'success': False, 'error': message})
                
                # Traiter l'image pour l'IA
                success, result, file_size = process_image_for_ai(file)
                if not success:
                    return JsonResponse({'success': False, 'error': f'Erreur de traitement: {result}'})
                
                # Sauvegarder l'image
                image_upload = ImageUpload.objects.create(
                    user=user,
                    image=file,
                    original_filename=file.name,
                    file_size=file.size,
                    image_base64=result,
                    processed=True
                )
                
                uploaded_images.append({
                    'id': image_upload.id,
                    'filename': image_upload.original_filename,
                    'size': image_upload.file_size_kb,
                    'url': image_upload.image.url if image_upload.image else None
                })
            
            return JsonResponse({
                'success': True,
                'images': uploaded_images
            })
            
        except Exception as e:
            logger.error(f"Erreur upload image: {str(e)}")
            return JsonResponse({'success': False, 'error': 'Erreur serveur'})


class GenerateAltTextView(View):
    """API pour générer du texte alternatif"""
    
    def post(self, request):
        try:
            # Permettre l'utilisation sans authentification
            user = request.user if request.user.is_authenticated else None
            
            data = json.loads(request.body)
            image_id = data.get('image_id')
            
            # Récupérer l'image
            try:
                if user:
                    image = ImageUpload.objects.get(id=image_id, user=user)
                else:
                    image = ImageUpload.objects.get(id=image_id)
            except ImageUpload.DoesNotExist:
                return JsonResponse({'success': False, 'error': 'Image non trouvée'})
            
            # Vérifier si c'est un modèle avec prompt personnalisé
            ai_model = data.get('ai_model', '⭐ Gemini Flash (Personnalisé)')
            is_custom_prompt = '(Personnalisé)' in ai_model
            
            if is_custom_prompt:
                # Utiliser les paramètres de prompt personnalisé
                from .services.prompt_services import CustomPromptGenerator
                
                prompt_data = CustomPromptGenerator.generate_custom_prompt(
                    keyword=data.get('prompt_keyword', ''),
                    language=data.get('prompt_language', 'français'),
                    main_subject=data.get('prompt_main_subject', ''),
                    action_context=data.get('prompt_action_context', ''),
                    locality=data.get('prompt_locality', ''),
                    max_length=data.get('max_length', 75),
                    result_count=data.get('result_count', 3),
                    custom_template=data.get('prompt_template', '')  # Template personnalisé par l'utilisateur
                )
            else:
                # Utiliser le prompt classique
                prompt_data = construct_ai_prompt(
                    activity=data.get('activity', ''),
                    address=data.get('address', ''),
                    keywords=data.get('keywords', ''),
                    max_length=data.get('max_length', 75),
                    result_count=data.get('result_count', 3),
                    include_address=data.get('include_address', True)
                )
            
            # Créer l'entrée de génération
            generation = AltTextGeneration.objects.create(
                user=user,
                image=image,
                activity=data.get('activity', ''),
                address=data.get('address', ''),
                keywords=data.get('keywords', ''),
                sage_code=data.get('sage_code', ''),
                ai_model=ai_model,
                max_length=data.get('max_length', 75),
                result_count=data.get('result_count', 3),
                include_address=data.get('include_address', True),
                prompt_used=json.dumps(prompt_data),
                status='processing'
            )
            
            try:
                # Ajouter des logs de débogage
                print(f"🔍 DEBUG: Modèle IA sélectionné: {ai_model}")
                print(f"🔍 DEBUG: Prompt personnalisé: {is_custom_prompt}")
                print(f"🔍 DEBUG: Données prompt: {prompt_data}")
                
                # Appeler l'IA
                ai_function = Constants.AI_MODELS_DICT.get(ai_model)
                if not ai_function:
                    raise ValueError("Modèle IA non supporté")
                
                if not image.image_base64:
                    raise ValueError("Image non traitée")
                
                print(f"🔍 DEBUG: Fonction IA trouvée: {ai_function}")
                print(f"🔍 DEBUG: Taille image base64: {len(image.image_base64)} caractères")
                
                results = ai_function(
                    base64_image_str=image.image_base64,
                    input_json=prompt_data
                )
                
                print(f"🔍 DEBUG: Résultats obtenus: {results}")
                
                # Sauvegarder les résultats
                generation.mark_completed(results)
                
                return JsonResponse({
                    'success': True,
                    'generation_id': generation.id,
                    'results': results
                })
                
            except Exception as e:
                logger.error(f"Erreur génération IA: {str(e)}")
                generation.mark_failed(str(e))
                return JsonResponse({'success': False, 'error': f'Erreur IA: {str(e)}'})
            
        except Exception as e:
            logger.error(f"Erreur génération alt text: {str(e)}")
            print(f"🔥 ERREUR COMPLÈTE: {repr(e)}")
            print(f"🔥 TYPE ERREUR: {type(e)}")
            import traceback
            print(f"🔥 TRACEBACK: {traceback.format_exc()}")
            return JsonResponse({'success': False, 'error': 'Erreur serveur'})


class SearchSageCodeView(View):
    """API pour rechercher un code Sage"""
    
    def post(self, request):
        try:
            data = json.loads(request.body)
            sage_code = data.get('sage_code', '').strip()
            
            if not sage_code:
                return JsonResponse({'success': False, 'error': 'Code Sage requis'})
            
            # Vérifier le cache d'abord
            try:
                cached = SageCodeCache.objects.get(sage_code=sage_code, is_valid=True)
                return JsonResponse({
                    'success': True,
                    'data': {
                        'name': cached.name,
                        'mainLocality': cached.main_locality,
                        'billingCity': cached.billing_city,
                        'industry': cached.industry,
                        'Libell_code_APE__c': cached.code_ape,
                        'seoKeywords': cached.seo_keywords,
                    }
                })
            except SageCodeCache.DoesNotExist:
                pass
            
            # Rechercher via l'API
            client = DPClient()
            success, result = client.get_info(sage_code)
            
            if success:
                # Mettre en cache
                SageCodeCache.objects.update_or_create(
                    sage_code=sage_code,
                    defaults={
                        'name': result.get('name', ''),
                        'main_locality': result.get('mainLocality', ''),
                        'billing_city': result.get('billingCity', ''),
                        'industry': result.get('industry', ''),
                        'code_ape': result.get('Libell_code_APE__c', ''),
                        'seo_keywords': result.get('seoKeywords', ''),
                        'is_valid': True
                    }
                )
                
                return JsonResponse({
                    'success': True,
                    'data': result
                })
            else:
                return JsonResponse({'success': False, 'error': result})
                
        except Exception as e:
            logger.error(f"Erreur recherche Sage: {str(e)}")
            return JsonResponse({'success': False, 'error': 'Erreur serveur'})


class UpdateThemeView(View):
    """API pour mettre à jour le thème utilisateur"""
    
    def post(self, request):
        try:
            # Permettre sans authentification (stockage local côté client)
            data = json.loads(request.body)
            dark_mode = data.get('darkMode', False)
            
            if request.user.is_authenticated:
                settings_obj, created = UserSettings.objects.get_or_create(
                    user=request.user
                )
                settings_obj.dark_mode = dark_mode
                settings_obj.save()
            
            return JsonResponse({'success': True})
            
        except Exception as e:
            logger.error(f"Erreur mise à jour thème: {str(e)}")
            return JsonResponse({'success': False, 'error': 'Erreur serveur'})


class SaveSettingsView(View):
    """API pour sauvegarder les paramètres utilisateur"""
    
    def post(self, request):
        try:
            # Permettre sans authentification
            data = json.loads(request.body)
            
            if request.user.is_authenticated:
                settings_obj, created = UserSettings.objects.get_or_create(
                    user=request.user
                )
                
                # Mettre à jour les paramètres
                settings_obj.default_activity = data.get('default_activity', '')
                settings_obj.default_address = data.get('default_address', '')
                settings_obj.default_keywords = data.get('default_keywords', '')
                settings_obj.default_alt_length = data.get('default_alt_length', 25)
                settings_obj.default_result_count = data.get('default_result_count', 2)
                settings_obj.include_address_by_default = data.get('include_address_by_default', True)
                settings_obj.default_ai_model = data.get('default_ai_model', 'Gemini 1.5 Flash')
                settings_obj.save()
            
            return JsonResponse({'success': True})
            
        except Exception as e:
            logger.error(f"Erreur sauvegarde paramètres: {str(e)}")
            return JsonResponse({'success': False, 'error': 'Erreur serveur'})


class LoginView(View):
    """Vue de connexion"""
    
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('altify_core:home')
        return render(request, 'altify_core/auth/login.html')
    
    def post(self, request):
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, 'Connexion réussie!')
            return redirect('altify_core:home')
        else:
            messages.error(request, 'Nom d\'utilisateur ou mot de passe incorrect.')
            return render(request, 'altify_core/auth/login.html')


class LogoutView(View):
    """Vue de déconnexion"""
    
    def get(self, request):
        logout(request)
        messages.info(request, 'Vous avez été déconnecté.')
        return redirect('altify_core:home')


class RegisterView(View):
    """Vue d'inscription"""
    
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('altify_core:home')
        return render(request, 'altify_core/auth/register.html')
    
    def post(self, request):
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')
        
        # Validation
        if password != password_confirm:
            messages.error(request, 'Les mots de passe ne correspondent pas.')
            return render(request, 'altify_core/auth/register.html')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Ce nom d\'utilisateur existe déjà.')
            return render(request, 'altify_core/auth/register.html')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Cette adresse email est déjà utilisée.')
            return render(request, 'altify_core/auth/register.html')
        
        # Créer l'utilisateur
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )
        
        # Créer les paramètres par défaut
        UserSettings.objects.create(user=user)
        
        login(request, user)
        messages.success(request, 'Compte créé avec succès!')
        return redirect('altify_core:home')


class DownloadAltTextView(View):
    """Vue pour télécharger les résultats d'alt text"""
    
    def get(self, request, generation_id):
        if not request.user.is_authenticated:
            raise Http404
        
        try:
            generation = get_object_or_404(
                AltTextGeneration,
                id=generation_id,
                user=request.user
            )
            
            # Créer le contenu du fichier
            content = f"Alt Text Results - {generation.image.original_filename}\n"
            content += "=" * 50 + "\n\n"
            content += f"Image: {generation.image.original_filename}\n"
            content += f"Generated: {generation.created_at.strftime('%Y-%m-%d %H:%M:%S')}\n"
            content += f"AI Model: {generation.ai_model}\n"
            
            if generation.activity:
                content += f"Activity: {generation.activity}\n"
            if generation.address:
                content += f"Address: {generation.address}\n"
            if generation.keywords:
                content += f"Keywords: {generation.keywords}\n"
            
            content += "\nGenerated Alt Texts:\n"
            content += "-" * 20 + "\n"
            
            for key, value in generation.generated_texts.items():
                content += f"{key}. {value}\n\n"
            
            response = HttpResponse(content, content_type='text/plain')
            response['Content-Disposition'] = f'attachment; filename="alttext_{generation.id}.txt"'
            return response
            
        except Exception as e:
            logger.error(f"Erreur téléchargement: {str(e)}")
            raise Http404
