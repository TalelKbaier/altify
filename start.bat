@echo off
echo Démarrage de l'application Altify Web...
echo.

REM Activer l'environnement virtuel
call venv\Scripts\activate.bat

REM Créer les migrations si nécessaire
echo Création des migrations...
python manage.py makemigrations
echo.

REM Appliquer les migrations
echo Application des migrations...
python manage.py migrate
echo.

REM Collecter les fichiers statiques
echo Collection des fichiers statiques...
python manage.py collectstatic --noinput
echo.

REM Démarrer le serveur
echo Démarrage du serveur de développement...
echo L'application sera accessible sur http://127.0.0.1:8000/
echo.
echo Appuyez sur Ctrl+C pour arrêter le serveur
echo.
python manage.py runserver

pause