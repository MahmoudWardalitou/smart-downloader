YT Downloader - Application Web Full-Stack
YT Downloader est une application web complète qui permet de télécharger des vidéos YouTube en format MP4 ou MP3. Le projet intègre un backend Python robuste, un frontend dynamique avec des mises à jour en temps réel, et est entièrement conteneurisé avec Docker pour un développement et un déploiement faciles.

(Pensez à remplacer ce lien par une capture d'écran de votre application)

🌐 Fonctionnalités Clés
Téléchargement de Vidéos Uniques : Collez simplement une URL YouTube pour télécharger une vidéo.

Téléchargement par Lots (Batch) : Uploadez un fichier .txt contenant plusieurs URLs pour télécharger toutes les vidéos en une seule fois dans une archive .zip.

Conversion de Format : Choisissez de sauvegarder les fichiers en format vidéo (MP4) avec différentes résolutions ou en format audio (MP3) avec différents débits.

Progression en Temps Réel : Suivez l'avancement de vos téléchargements en direct grâce à une interface dynamique mise à jour via WebSockets (Socket.IO).

Interface Moderne et Réactive : Un design épuré et professionnel avec un thème sombre, entièrement compatible sur mobile et ordinateur.

Historique des Téléchargements : Retrouvez facilement les derniers fichiers que vous avez téléchargés.

🛠️ Stack Technique
L'application est construite avec une architecture à deux services (backend et frontend) orchestrée par Docker Compose.

Backend

Langage : Python 3.10 


Framework : Flask & Flask-SocketIO 


Moteur de Téléchargement : yt-dlp 


Traitement Média : FFmpeg 

Frontend
Structure : HTML5

Style : Tailwind CSS

Logique : JavaScript ("vanilla") avec le client Socket.IO

Architecture & Infrastructure
Conteneurisation : Docker & Docker Compose


Serveur Web & Proxy Inversé : Nginx 

🚀 Installation et Lancement en Local
Pour lancer ce projet sur votre machine, vous devez avoir Docker et Docker Compose installés.

1. Cloner le dépôt

Bash

git clone https://github.com/VOTRE_NOM/VOTRE_DEPOT.git
cd VOTRE_DEPOT
2. Configurer les variables d'environnement
Créez un fichier nommé 

.env à la racine du projet et ajoutez vos clés API.


# Exemple de fichier .env
GEMINI_API_KEY=VOTRE_CLÉ_API_ICI
YOUTUBE_API_KEY=VOTRE_CLÉ_API_ICI
3. Lancer l'application avec Docker Compose
Exécutez la commande suivante à la racine de votre projet. Docker va construire les images et démarrer les conteneurs.

Bash

docker-compose up --build -d
4. Accéder à l'application
Ouvrez votre navigateur et allez à l'adresse :
http://localhost:8080

📂 Structure du Projet
youtube-downloader/
├── .dockerignore      # Fichiers à ignorer par Docker
├── .env               # Fichier pour les clés API (local)
├── docker-compose.yml # Orchestre les services backend et frontend
├── Dockerfile         # Recette pour construire l'image du backend Python
├── frontend.Dockerfile # Recette pour construire l'image du frontend Nginx
├── index.html         # Le fichier unique du frontend
├── main.py            # Le code du serveur backend Flask
├── requirements.txt   # Dépendances Python
└── nginx/
    └── nginx.conf     # Configuration du serveur Nginx
☁️ Déploiement
L'architecture de ce projet est conçue pour un déploiement facile sur des plateformes cloud modernes comme Render, qui supportent le déploiement direct à partir d'un Dockerfile. Des modifications ont été apportées pour assurer la compatibilité, comme le partage de volumes pour les fichiers téléchargés et la configuration de Nginx en tant que reverse proxy.