// JavaScript spécifique à Altify - Drag & Drop et génération d'alt text
(function() {
    'use strict';

    class AltifyApp {
        constructor() {
            this.currentImage = null;
            this.isGenerating = false;
            this.init();
        }

        init() {
            this.setupDragDrop();
            this.setupFormControls();
            this.setupEventListeners();
            this.loadUserSettings();
        }

        setupDragDrop() {
            const dragDropArea = document.getElementById('drag-drop-area');
            const imageInput = document.getElementById('image-input');
            const selectFileBtn = document.getElementById('select-file-btn');
            const generateBtnTop = document.getElementById('generate-btn-top');

            if (!dragDropArea || !imageInput || !selectFileBtn) return;
            
            // Sync top generate button with main one
            if (generateBtnTop) {
                generateBtnTop.addEventListener('click', () => {
                    this.generateAltText();
                });
            }

            // Prévenir les comportements par défaut
            ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
                dragDropArea.addEventListener(eventName, this.preventDefaults, false);
                document.body.addEventListener(eventName, this.preventDefaults, false);
            });

            // Ajouter les effets visuels
            ['dragenter', 'dragover'].forEach(eventName => {
                dragDropArea.addEventListener(eventName, () => {
                    dragDropArea.classList.add('drag-over');
                }, false);
            });

            ['dragleave', 'drop'].forEach(eventName => {
                dragDropArea.addEventListener(eventName, () => {
                    dragDropArea.classList.remove('drag-over');
                }, false);
            });

            // Gérer le drop
            dragDropArea.addEventListener('drop', (e) => {
                const files = e.dataTransfer.files;
                this.handleFiles(files);
            }, false);

            // Gérer le clic pour sélectionner
            selectFileBtn.addEventListener('click', () => {
                imageInput.click();
            });

            dragDropArea.addEventListener('click', (e) => {
                if (e.target === dragDropArea || e.target.closest('#upload-content')) {
                    imageInput.click();
                }
            });

            // Gérer la sélection de fichier
            imageInput.addEventListener('change', (e) => {
                this.handleFiles(e.target.files);
            });
        }

        preventDefaults(e) {
            e.preventDefault();
            e.stopPropagation();
        }

        handleFiles(files) {
            if (files.length === 0) return;

            const file = files[0];
            
            // Validation côté client
            if (!this.validateFile(file)) {
                return;
            }

            this.showLoading('Traitement de l\'image...');
            this.uploadImage(file);
        }

        validateFile(file) {
            const validTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/bmp', 'image/webp'];
            const maxSize = 10240 * 1024; // 10MB

            if (!validTypes.includes(file.type)) {
                window.altifyUtils.showToast('Erreur', 'Format de fichier non supporté.', 'error');
                return false;
            }

            if (file.size > maxSize) {
                window.altifyUtils.showToast('Erreur', 'Fichier trop volumineux (max 10MB).', 'error');
                return false;
            }

            return true;
        }

        uploadImage(file) {
            const formData = new FormData();
            formData.append('images', file);

            fetch('/api/upload-image/', {
                method: 'POST',
                headers: {
                    'X-CSRFToken': window.altifyUtils.getCsrfToken()
                },
                body: formData
            })
            .then(response => response.json())
            .then(data => {
                this.hideLoading();
                
                if (data.success) {
                    this.currentImage = data.images[0];
                    this.showImagePreview(this.currentImage);
                    this.enableGeneration();
                    window.altifyUtils.showToast('Succès', 'Image uploadée avec succès!', 'success');
                } else {
                    window.altifyUtils.showToast('Erreur', data.error, 'error');
                }
            })
            .catch(error => {
                this.hideLoading();
                console.error('Erreur upload:', error);
                window.altifyUtils.showToast('Erreur', 'Erreur lors de l\'upload.', 'error');
            });
        }

        showImagePreview(imageData) {
            const uploadContent = document.getElementById('upload-content');
            const imagePreview = document.getElementById('image-preview');
            const previewImg = document.getElementById('preview-img');
            const imageName = document.getElementById('image-name');
            const imageInfo = document.getElementById('image-info');

            if (uploadContent) uploadContent.classList.add('d-none');
            if (imagePreview) imagePreview.classList.remove('d-none');
            
            if (previewImg && imageData.url) {
                previewImg.src = imageData.url;
                previewImg.alt = imageData.filename;
            }
            
            if (imageName) {
                imageName.textContent = imageData.filename;
            }
            
            if (imageInfo) {
                imageInfo.textContent = `Taille: ${Math.round(imageData.size)}KB`;
            }

            // Gérer la suppression d'image
            const removeBtn = document.getElementById('remove-image');
            if (removeBtn) {
                removeBtn.addEventListener('click', () => {
                    this.removeImage();
                });
            }
        }

        removeImage() {
            const uploadContent = document.getElementById('upload-content');
            const imagePreview = document.getElementById('image-preview');
            
            if (uploadContent) uploadContent.classList.remove('d-none');
            if (imagePreview) imagePreview.classList.add('d-none');
            
            this.currentImage = null;
            this.disableGeneration();
            this.clearResults();
            
            // Reset file input
            const imageInput = document.getElementById('image-input');
            if (imageInput) imageInput.value = '';
        }

        setupFormControls() {
            // Sliders
            const altLengthSlider = document.getElementById('alt-length');
            const altLengthValue = document.getElementById('alt-length-value');
            const resultCountSlider = document.getElementById('result-count');
            const resultCountValue = document.getElementById('result-count-value');

            if (altLengthSlider && altLengthValue) {
                altLengthSlider.addEventListener('input', (e) => {
                    altLengthValue.textContent = e.target.value;
                });
            }

            if (resultCountSlider && resultCountValue) {
                resultCountSlider.addEventListener('input', (e) => {
                    resultCountValue.textContent = e.target.value;
                });
            }

            // Gérer l'affichage des champs de prompt personnalisé
            const aiModelSelect = document.getElementById('ai-model');
            const customPromptFields = document.getElementById('custom-prompt-fields');

            if (aiModelSelect && customPromptFields) {
                const toggleCustomFields = () => {
                    const selectedModel = aiModelSelect.value;
                    if (selectedModel.includes('(Personnalisé)')) {
                        customPromptFields.style.display = 'block';
                    } else {
                        customPromptFields.style.display = 'none';
                    }
                };

                // Initial check
                toggleCustomFields();
                
                // Listen for changes
                aiModelSelect.addEventListener('change', toggleCustomFields);
            }

            // Gérer le bouton de réinitialisation du prompt
            const resetPromptBtn = document.getElementById('reset-prompt-btn');
            const promptTemplate = document.getElementById('prompt-template');
            
            if (resetPromptBtn && promptTemplate) {
                const defaultPrompt = `Génération d'ALT text SEO à partir d'image

Vous êtes un assistant IA expert en génération de textes alternatifs (balises ALT) optimisés pour le référencement (SEO), rédigés en français naturel et fluide.
Votre mission est d'analyser l'image fournie et de produire des descriptions concis, informatives et pertinentes pour les moteurs de recherche.

🎯 Objectif :
Créer des balises ALT claires, naturelles et optimisées SEO, décrivant le sujet principal de l'image, l'action ou le contexte visible, tout élément visuel pertinent pour l'intention de recherche.

📋 Instructions détaillées :
- Langue : {language}
- Sujet principal : {main_subject}
- Action / Contexte : {action_context}
- Localité : {locality}
- Objectif SEO / mot-clé : {keyword_instruction}
- Nombre de suggestions : {number_of_suggestions}
- Longueur maximale par description : {max_length} caractères
- Style : naturel, fluide, sans mot-clé forcé, ni répétition
- Chaque ALT text doit contenir 8 à 12 mots

🧩 Format de sortie JSON obligatoire :
{"1": "Description ALT 1", "2": "Description ALT 2", "3": "Description ALT 3"}

🔍 Tâche :
Analysez attentivement l'image fournie et générez les balises ALT demandées.`;

                resetPromptBtn.addEventListener('click', () => {
                    if (confirm('Réinitialiser le prompt au template par défaut ?')) {
                        promptTemplate.value = defaultPrompt;
                        window.altifyUtils.showToast('Succès', 'Prompt réinitialisé!', 'success');
                    }
                });
            }

            // Recherche Sage Code
            const searchSageBtn = document.getElementById('search-sage');
            if (searchSageBtn) {
                searchSageBtn.addEventListener('click', () => {
                    this.searchSageCode();
                });
            }

            const sageCodeInput = document.getElementById('sage-code');
            if (sageCodeInput) {
                sageCodeInput.addEventListener('keypress', (e) => {
                    if (e.key === 'Enter') {
                        this.searchSageCode();
                    }
                });
            }
        }

        setupEventListeners() {
            const generateBtn = document.getElementById('generate-btn');
            if (generateBtn) {
                generateBtn.addEventListener('click', () => {
                    this.generateAltText();
                });
            }
        }

        searchSageCode() {
            const sageCodeInput = document.getElementById('sage-code');
            if (!sageCodeInput) return;

            const sageCode = sageCodeInput.value.trim();
            if (!sageCode) {
                window.altifyUtils.showToast('Erreur', 'Veuillez entrer un code Sage.', 'warning');
                return;
            }

            // Afficher le loading sur le bouton
            const searchBtn = document.getElementById('search-sage');
            if (searchBtn) {
                searchBtn.disabled = true;
                searchBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';
            }

            fetch('/api/search-sage-code/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': window.altifyUtils.getCsrfToken()
                },
                body: JSON.stringify({ sage_code: sageCode })
            })
            .then(response => response.json())
            .then(data => {
                if (searchBtn) {
                    searchBtn.disabled = false;
                    searchBtn.innerHTML = '<i class="fas fa-search"></i>';
                }

                if (data.success) {
                    this.fillFormFromSageData(data.data);
                    window.altifyUtils.showToast('Succès', `Entreprise trouvée: ${data.data.name}`, 'success');
                } else {
                    window.altifyUtils.showToast('Erreur', data.error, 'error');
                }
            })
            .catch(error => {
                if (searchBtn) {
                    searchBtn.disabled = false;
                    searchBtn.innerHTML = '<i class="fas fa-search"></i>';
                }
                console.error('Erreur recherche Sage:', error);
                window.altifyUtils.showToast('Erreur', 'Erreur lors de la recherche.', 'error');
            });
        }

        fillFormFromSageData(data) {
            const activityInput = document.getElementById('activity');
            const addressInput = document.getElementById('address');
            const keywordsInput = document.getElementById('keywords');

            if (activityInput && data.industry && data.Libell_code_APE__c) {
                activityInput.value = `${data.industry} - ${data.Libell_code_APE__c}`;
            }

            if (addressInput) {
                const address = data.mainLocality || data.billingCity || '';
                addressInput.value = address;
            }

            if (keywordsInput && data.seoKeywords) {
                keywordsInput.value = data.seoKeywords;
            }
        }

        generateAltText() {
            if (this.isGenerating || !this.currentImage) return;

            const formData = this.getFormData();
            if (!formData) return;

            this.isGenerating = true;
            this.showLoading('Génération en cours...');
            this.disableGeneration();

            const requestData = {
                image_id: this.currentImage.id,
                ...formData
            };

            fetch('/api/generate-alt-text/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': window.altifyUtils.getCsrfToken()
                },
                body: JSON.stringify(requestData)
            })
            .then(response => response.json())
            .then(data => {
                this.hideLoading();
                this.isGenerating = false;
                this.enableGeneration();

                if (data.success) {
                    this.displayResults(data.results, data.generation_id);
                    window.altifyUtils.showToast('Succès', 'Alt text généré avec succès!', 'success');
                } else {
                    window.altifyUtils.showToast('Erreur', data.error, 'error');
                }
            })
            .catch(error => {
                this.hideLoading();
                this.isGenerating = false;
                this.enableGeneration();
                console.error('Erreur génération:', error);
                window.altifyUtils.showToast('Erreur', 'Erreur lors de la génération.', 'error');
            });
        }

        getFormData() {
            const activity = document.getElementById('activity')?.value || '';
            const locality = document.getElementById('address')?.value || '';
            const keywords = document.getElementById('keywords')?.value || '';
            const sageCode = document.getElementById('sage-code')?.value || '';
            const altLength = parseInt(document.getElementById('alt-length')?.value) || 75;
            const resultCount = parseInt(document.getElementById('result-count')?.value) || 3;
            const aiModel = document.getElementById('ai-model')?.value || '⭐ Gemini Flash (Personnalisé)';

            // Récupérer les paramètres de prompt personnalisé
            const promptKeyword = document.getElementById('prompt-keyword')?.value || '';
            const promptLanguage = document.getElementById('prompt-language')?.value || 'français';
            const promptMainSubject = document.getElementById('prompt-main-subject')?.value || '';
            const promptActionContext = document.getElementById('prompt-action-context')?.value || '';
            let promptTemplate = document.getElementById('prompt-template')?.value || '';
            
            // Échapper les accolades pour Python's .format() - doubler les { et } sauf ceux des variables
            // Les variables sont : {keyword_instruction}, {language}, {main_subject}, {action_context}, {locality}, {max_length}, {number_of_suggestions}
            if (promptTemplate) {
                // D'abord, protéger les variables existantes
                const variables = [
                    'keyword_instruction', 'language', 'main_subject', 
                    'action_context', 'locality', 'max_length', 'number_of_suggestions'
                ];
                const placeholders = [];
                
                variables.forEach((varName, index) => {
                    const placeholder = `__VAR_${index}__`;
                    promptTemplate = promptTemplate.replace(new RegExp(`\\{${varName}\\}`, 'g'), placeholder);
                    placeholders.push({ placeholder, original: `{${varName}}` });
                });
                
                // Ensuite, doubler toutes les accolades restantes
                promptTemplate = promptTemplate.replace(/\{/g, '{{').replace(/\}/g, '}}');
                
                // Enfin, restaurer les variables
                placeholders.forEach(({ placeholder, original }) => {
                    promptTemplate = promptTemplate.replace(new RegExp(placeholder, 'g'), original);
                });
            }

            return {
                activity,
                address: locality,
                locality: locality,
                keywords,
                sage_code: sageCode,
                max_length: altLength,
                result_count: resultCount,
                ai_model: aiModel,
                // Paramètres de prompt personnalisé
                prompt_keyword: promptKeyword,
                prompt_language: promptLanguage,
                prompt_main_subject: promptMainSubject,
                prompt_action_context: promptActionContext,
                prompt_locality: locality,
                prompt_template: promptTemplate  // Template complet personnalisé avec accolades échappées
            };
        }

        displayResults(results, generationId) {
            const container = document.getElementById('results-container');
            if (!container) return;

            container.innerHTML = '';

            // Normalize results into an array of [key, text] entries
            let entries = [];

            // Case: results is a JSON-like string possibly prefixed with explanatory text
            if (typeof results === 'string') {
                const raw = results.trim();
                // Try to extract JSON object substring from the string
                const jsonStart = raw.indexOf('{');
                const jsonEnd = raw.lastIndexOf('}');
                if (jsonStart !== -1 && jsonEnd !== -1 && jsonEnd > jsonStart) {
                    const jsonStr = raw.substring(jsonStart, jsonEnd + 1);
                    try {
                        const parsed = JSON.parse(jsonStr);
                        if (parsed && typeof parsed === 'object') {
                            entries = Object.entries(parsed);
                        } else {
                            entries = [["1", raw]];
                        }
                    } catch (e) {
                        // If JSON.parse fails, fallback to show the full string as one result
                        entries = [["1", raw]];
                    }
                } else {
                    // No JSON detected, show as single result
                    entries = [["1", raw]];
                }
            } else if (Array.isArray(results)) {
                entries = results.map((t, i) => [String(i + 1), t]);
            } else if (results && typeof results === 'object') {
                entries = Object.entries(results);
            } else {
                entries = [["1", String(results)]];
            }

            // Render entries
            entries.forEach(([key, text]) => {
                const resultItem = this.createResultItem(text, key, generationId);
                container.appendChild(resultItem);
            });
        }

        createResultItem(text, index, generationId) {
            const item = document.createElement('div');
            item.className = 'result-item';
            // store index for easy lookup
            item.setAttribute('data-index', index);

            item.innerHTML = `
                <div class="result-text"></div>
                <div class="action-buttons">
                    <button type="button" class="btn btn-action btn-copy" title="Copier dans le presse-papiers">
                        <i class="fas fa-copy"></i>
                    </button>
                    <button type="button" class="btn btn-action btn-edit" title="Modifier la description">
                        <i class="fas fa-pen"></i>
                
                </div>
            `;

            // fill text safely (avoid injecting unescaped HTML)
            const textEl = item.querySelector('.result-text');
            if (textEl) textEl.textContent = text;

            // wire up buttons
            const copyBtn = item.querySelector('.btn-copy');
            if (copyBtn) {
                copyBtn.addEventListener('click', () => {
                    this.copyToClipboard(text);
                });
            }

            const editBtn = item.querySelector('.btn-edit');
            if (editBtn) {
                editBtn.addEventListener('click', () => {
                    this.editResult(index, generationId);
                });
            }

            const renameBtn = item.querySelector('.btn-rename');
            if (renameBtn) {
                renameBtn.addEventListener('click', () => {
                    this.renameImageFile(text);
                });
            }

            return item;
        }

        copyToClipboard(text) {
            if (navigator.clipboard) {
                navigator.clipboard.writeText(text).then(() => {
                    window.altifyUtils.showToast('Copié', 'Texte copié dans le presse-papiers!', 'success');
                }).catch(err => {
                    console.error('Erreur copie:', err);
                    this.fallbackCopyToClipboard(text);
                });
            } else {
                this.fallbackCopyToClipboard(text);
            }
        }

        fallbackCopyToClipboard(text) {
            const textArea = document.createElement('textarea');
            textArea.value = text;
            document.body.appendChild(textArea);
            textArea.focus();
            textArea.select();
            
            try {
                document.execCommand('copy');
                window.altifyUtils.showToast('Copié', 'Texte copié dans le presse-papiers!', 'success');
            } catch (err) {
                window.altifyUtils.showToast('Erreur', 'Impossible de copier le texte.', 'error');
            }
            
            document.body.removeChild(textArea);
        }

        renameImageFile(altText) {
            // Cette fonctionnalité est plus complexe en web
            // On peut proposer de télécharger le fichier avec le nouveau nom
            window.altifyUtils.showToast('Information', 
                'Fonctionnalité de renommage à implémenter selon vos besoins.', 'info');
        }

        editResult(index, generationId) {
            const container = document.getElementById('results-container');
            if (!container) return;

            const item = container.querySelector(`.result-item[data-index="${index}"]`);
            if (!item) return;

            const textEl = item.querySelector('.result-text');
            const current = textEl ? textEl.textContent : '';

            const newText = window.prompt('Modifier le texte ALT :', current);
            if (newText === null) return; // cancel

            if (textEl) textEl.textContent = newText;
            window.altifyUtils.showToast('Modifié', 'ALT text modifié localement.', 'success');

            // Optional: send update to backend to persist the edited ALT text (not implemented by default)
            // fetch('/api/update-generated-alt/', { method:'POST', ... })
        }

        showLoading(message = 'Chargement...') {
            const overlay = document.getElementById('loading-overlay');
            const text = document.getElementById('loading-text');
            
            if (overlay) {
                overlay.classList.remove('d-none');
            }
            if (text) {
                text.textContent = message;
            }
        }

        hideLoading() {
            const overlay = document.getElementById('loading-overlay');
            if (overlay) {
                overlay.classList.add('d-none');
            }
        }

        enableGeneration() {
            const generateBtn = document.getElementById('generate-btn');
            const generateBtnTop = document.getElementById('generate-btn-top');
            
            if (generateBtn && this.currentImage) {
                generateBtn.disabled = false;
                generateBtn.classList.remove('loading');
            }
            if (generateBtnTop && this.currentImage) {
                generateBtnTop.disabled = false;
                generateBtnTop.classList.remove('loading');
            }
        }

        disableGeneration() {
            const generateBtn = document.getElementById('generate-btn');
            const generateBtnTop = document.getElementById('generate-btn-top');
            
            if (generateBtn) {
                generateBtn.disabled = true;
                if (this.isGenerating) {
                    generateBtn.classList.add('loading');
                }
            }
            if (generateBtnTop) {
                generateBtnTop.disabled = true;
                if (this.isGenerating) {
                    generateBtnTop.classList.add('loading');
                }
            }
        }

        clearResults() {
            const container = document.getElementById('results-container');
            if (container) {
                container.innerHTML = `
                    <div class="text-center text-muted py-5">
                        <i class="fas fa-image fa-3x mb-3"></i>
                        <p>Uploadez une image pour commencer la génération d'alt text</p>
                    </div>
                `;
            }
        }

        loadUserSettings() {
            // Charger les paramètres utilisateur si connecté
            // Cette fonction peut être étendue pour récupérer les paramètres depuis le serveur
        }

        saveUserSettings() {
            // Sauvegarder les paramètres utilisateur
            if (!window.userAuthenticated) return;

            const settings = this.getFormData();
            
            fetch('/api/save-settings/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': window.altifyUtils.getCsrfToken()
                },
                body: JSON.stringify(settings)
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    window.altifyUtils.showToast('Succès', 'Paramètres sauvegardés!', 'success');
                }
            })
            .catch(error => {
                console.error('Erreur sauvegarde:', error);
            });
        }
    }

    // Initialiser l'application quand le DOM est prêt
    document.addEventListener('DOMContentLoaded', function() {
        window.altifyApp = new AltifyApp();
        
        // Exposer certaines méthodes globalement pour les onclick
        window.altifyApp.copyToClipboard = window.altifyApp.copyToClipboard.bind(window.altifyApp);
        window.altifyApp.renameImageFile = window.altifyApp.renameImageFile.bind(window.altifyApp);
    });

})();