# Configuration de l'Application Altify Web

## 🆓 UTILISATION GRATUITE (Recommandée)

**Bonne nouvelle !** L'application Altify Web inclut des modèles IA **100% GRATUITS** via G4F (GPT4Free) :

- 🆓 **GPT-4o-mini (Gratuit)** - Recommandé
- 🆓 **GPT-4 Turbo (Gratuit)** - Très performant
- 🆓 **Claude 3 (Gratuit)** - Excellent pour le français
- 🆓 **Gemini Pro (Gratuit)** - Alternative à Gemini payant
- 🆓 **Llama Vision (Gratuit)** - Open source

### 🚀 Démarrage Immédiat (Aucune configuration requise)

```powershell
cd .\altify-web-django\
.\venv\Scripts\Activate.ps1
python manage.py runserver
```

1. Allez sur http://127.0.0.1:8000/
2. Choisissez un modèle **🆓 (Gratuit)**
3. Uploadez votre image
4. Générez vos alt text **sans limite !**

---

## 🔑 Configuration Avancée (Optionnel)

Si vous voulez utiliser les modèles officiels avec vos propres clés API :

### 1. Clé API Google Gemini

#### Étapes pour obtenir votre clé API :

1. **Rendez-vous sur Google AI Studio** : https://aistudio.google.com/
2. **Connectez-vous** avec votre compte Google
3. **Cliquez sur "Get API Key"** dans le menu de gauche
4. **Créez un nouveau projet** ou sélectionnez un existant
5. **Génerer une nouvelle clé API**
6. **Copiez la clé** (elle commence par `AIza...`)

#### Configuration dans l'application :

1. **Ouvrez le fichier `.env`** dans le dossier `altify-web-django`
2. **Remplacez** `your_gemini_api_key_here` par votre vraie clé API :

```env
GEMINI_API_KEY=AIzaSyChVBNXXXXXXXXXXXXXXXXXXXXXXXXXX
```

3. **Sauvegardez** le fichier
4. **Redémarrez** le serveur Django

## ✅ Vérification de la Configuration

- Allez sur http://127.0.0.1:8000/
- Uploadez une image
- Cliquez sur "Générer"
- Si vous voyez une erreur de clé API, vérifiez votre configuration

## 🆘 Résolution des Problèmes

### Erreur : "Clé API Gemini non configurée"
- Vérifiez que votre clé API est bien dans le fichier `.env`
- Redémarrez le serveur après modification

### Erreur : "Clé API Gemini invalide"
- Vérifiez que votre clé API est correcte
- Assurez-vous que l'API Gemini est activée dans votre projet Google Cloud

### Erreur : "Quota API dépassé"
- Vérifiez votre usage sur Google AI Studio
- Attendez la réinitialisation du quota ou augmentez vos limites

## 📝 Configuration Optionnelle

### HuggingFace (Pour d'autres modèles - Optionnel)
```env
HUGGINGFACE_API_KEY=hf_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

### Base de Données (Optionnel - SQLite par défaut)
```env
DATABASE_URL=postgresql://user:password@localhost:5432/altify_db
```