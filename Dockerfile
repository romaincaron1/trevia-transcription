# Image Python officielle
FROM python:3.11-slim

# Installer les dépendances système nécessaires pour Whisper et FFmpeg
RUN apt-get update && apt-get install -y \
    ffmpeg \
    git \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Définir le répertoire de travail
WORKDIR /app

# Copier les fichiers de requirements en premier (cache des layers Docker)
COPY requirements.txt .

# Installer les dépendances Python
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copier le code de l'application
COPY main.py .

# Créer un utilisateur non-root pour la sécurité
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Exposer le port (Render utilisera la variable d'environnement PORT)
EXPOSE 8001

# Variable d'environnement pour le modèle Whisper (peut être surchargée)
ENV WHISPER_MODEL=base
ENV HOST=0.0.0.0

# Commande par défaut - Render utilisera automatiquement la variable PORT
CMD ["python", "main.py"]
