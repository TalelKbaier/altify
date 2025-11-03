# Altify Web - Application Django

Application web pour générer automatiquement du texte alternatif (alt text) pour les images en utilisant l'intelligence artificielle.

## 🎯 Fonctionnalités

- **Upload d'images** : Drag & drop ou sélection de fichiers
- **Génération IA** : Texte alternatif automatique avec plusieurs modèles IA
- **Recherche Sage Code** : Récupération automatique d'informations d'entreprise
- **Paramètres personnalisables** : Longueur, nombre de résultats, modèle IA
- **Interface moderne** : Design responsive avec mode sombre
- **Historique** : Sauvegarde de toutes les générations
- **Authentification** : Comptes utilisateur avec paramètres persistants

## 🚀 Installation

### Prérequis

- Python 3.8+
- pip
- Git

### Configuration

1. **Cloner le projet** (si depuis Git) ou naviguer vers le dossier
```bash
cd altify-web-django
```

2. **Créer l'environnement virtuel**
```bash
python -m venv venv
```

3. **Activer l'environnement virtuel**
```bash
# Windows
.\venv\Scripts\Activate.ps1

# Linux/Mac
source venv/bin/activate
```

4. **Installer les dépendances**
```bash
pip install django pillow python-dotenv requests google-genai
```

5. **Configurer les variables d'environnement**
```bash
# Copier le fichier d'exemple
cp .env.example .env

# Éditer le fichier .env avec vos clés API
```

6. **Appliquer les migrations**
```bash
python manage.py migrate
```

7. **Créer un superutilisateur** (optionnel)
```bash
python manage.py createsuperuser
```

8. **Lancer le serveur de développement**
```bash
python manage.py runserver
```

L'application sera accessible à l'adresse : http://127.0.0.1:8000

## 🔧 Configuration

### Variables d'environnement (.env)

```env
DEBUG=True
SECRET_KEY=your_secret_key_here
ALLOWED_HOSTS=localhost,127.0.0.1

# Clés API requises
GEMINI_API_KEY=your_gemini_api_key
HUGGINGFACE_API_KEY=your_huggingface_api_key

# API DP (optionnel)
DP_USERNAME=your_dp_username
DP_PASSWORD=your_dp_password
```

### Clés API

- **Gemini API** : Obtenez votre clé sur [Google AI Studio](https://makersuite.google.com/app/apikey)
- **Hugging Face** : Créez un compte sur [Hugging Face](https://huggingface.co/) et générez un token

## 📁 Structure du projet

```
altify-web-django/
├── altify_web/                 # Configuration Django
│   ├── settings.py            # Paramètres de l'application
│   ├── urls.py               # URLs principales
│   └── wsgi.py               # Configuration WSGI
├── altify_core/               # Application principale
│   ├── models.py             # Modèles de données
│   ├── views.py              # Vues et API endpoints
│   ├── urls.py               # URLs de l'application
│   ├── admin.py              # Interface d'administration
│   ├── services/             # Services IA et utilitaires
│   │   ├── gemini_services.py
│   │   ├── fetch_dp_services.py
│   │   ├── constants.py
│   │   └── utils.py
│   └── templates/            # Templates HTML
│       └── altify_core/
├── static/                   # Fichiers statiques
│   ├── css/
│   ├── js/
│   └── images/
├── media/                    # Fichiers uploadés
└── requirements.txt          # Dépendances Python
```

## 🎮 Utilisation

### Interface utilisateur

1. **Accueil** : Uploadez une image et configurez les paramètres de génération
2. **Paramètres** : Personnalisez vos préférences par défaut
3. **Historique** : Consultez vos générations précédentes
4. **Administration** : Gérez les utilisateurs et les données (superutilisateur uniquement)

### API Endpoints

- `POST /api/upload-image/` : Upload d'images
- `POST /api/generate-alt-text/` : Génération de texte alternatif
- `POST /api/search-sage-code/` : Recherche d'informations d'entreprise
- `POST /api/update-theme/` : Mise à jour du thème utilisateur
- `POST /api/save-settings/` : Sauvegarde des paramètres

## 🔐 Sécurité

- Authentification utilisateur obligatoire pour certaines fonctionnalités
- Upload sécurisé avec validation des fichiers
- Protection CSRF sur tous les formulaires
- Clés API stockées en variables d'environnement

## 🎨 Personnalisation

### Thèmes

L'application supporte le mode sombre/clair avec persistance des préférences utilisateur.

### Modèles IA

Ajoutez de nouveaux modèles IA en modifiant :
- `altify_core/services/constants.py` : Dictionnaire des modèles
- `altify_core/services/` : Nouveaux services IA

## 📊 Monitoring

### Logs

Les logs sont configurés dans `settings.py`. Les erreurs importantes sont logguées automatiquement.

### Base de données

Utilisez l'interface d'administration Django : http://127.0.0.1:8000/admin/

## 🐛 Dépannage

### Erreurs communes

1. **Import Error Pillow** : Installez Pillow avec `pip install Pillow`
2. **Clé API manquante** : Vérifiez vos variables d'environnement
3. **Erreur CORS** : Ajoutez votre domaine dans `ALLOWED_HOSTS`
4. **Migration Error** : Exécutez `python manage.py migrate`

### Performance

- Les images sont automatiquement redimensionnées et optimisées
- Les recherches Sage Code sont mises en cache
- Les fichiers statiques sont optimisés en production

## 🚀 Déploiement

### Production

1. **Configuration**
```env
DEBUG=False
ALLOWED_HOSTS=your-domain.com
SECRET_KEY=your-production-secret-key
```

2. **Collecte des fichiers statiques**
```bash
python manage.py collectstatic
```

3. **Serveur WSGI** (exemple avec Gunicorn)
```bash
pip install gunicorn
gunicorn altify_web.wsgi:application
```

### Docker (optionnel)

Un Dockerfile peut être créé pour containeriser l'application.

## 📝 Licence

Ce projet reprend les fonctionnalités de l'application desktop Altify et les adapte pour le web avec Django.

## 🤝 Contribution

Pour contribuer au projet :
1. Forkez le repository
2. Créez une branche feature
3. Committez vos changements
4. Créez une Pull Request

## 📞 Support

Pour le support technique, consultez la documentation ou créez une issue.

---

**Version Web Django** - Adaptée de l'application desktop Altify