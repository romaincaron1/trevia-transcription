# Service de Transcription Vocale

Microservice de transcription vocale utilisant OpenAI Whisper pour transcrire des fichiers audio en texte.

## 🚀 Déploiement sur Render

### Prérequis

- Un compte Render (https://render.com)
- Un repository Git (GitHub, GitLab, etc.)

### Étapes de déploiement

1. **Connecter votre repository Git à Render**
   - Allez sur https://dashboard.render.com
   - Cliquez sur "New +" → "Web Service"
   - Connectez votre repository Git
   - Sélectionnez le repository contenant ce service

2. **Configuration du service**
   - **Name**: `transcription-service` (ou le nom de votre choix)
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python main.py`
   - **Plan**: Choisissez un plan adapté (le modèle Whisper nécessite de la mémoire)

3. **Variables d'environnement**
   - `WHISPER_MODEL`: Modèle Whisper à utiliser (`base`, `small`, `medium`, `large`)
     - Par défaut: `base` (recommandé pour un bon équilibre vitesse/précision)
   - `PORT`: Automatiquement défini par Render (ne pas modifier)
   - `HOST`: `0.0.0.0` (par défaut)

4. **Health Check**
   - Render utilisera automatiquement l'endpoint `/health` pour vérifier que le service est opérationnel

5. **Déploiement**
   - Cliquez sur "Create Web Service"
   - Render va automatiquement :
     - Cloner votre repository
     - Construire l'image Docker (si Dockerfile présent)
     - Installer les dépendances
     - Démarrer le service

### Configuration du backend Spring Boot

Une fois le service déployé sur Render, mettez à jour la variable d'environnement dans votre backend :

```yaml
transcription:
  service:
    url: https://votre-service.onrender.com
```

Ou via variable d'environnement :
```bash
TRANSCRIPTION_SERVICE_URL=https://votre-service.onrender.com
```

## 📦 Structure du projet

```
transcription-service/
├── Dockerfile          # Configuration Docker pour le déploiement
├── .dockerignore       # Fichiers à exclure de l'image Docker
├── render.yaml         # Configuration Render (optionnel)
├── requirements.txt    # Dépendances Python
├── main.py            # Code principal du service
└── README.md          # Ce fichier
```

## 🔧 Développement local

### Installation

```bash
# Créer un environnement virtuel
python -m venv venv
source venv/bin/activate  # Sur Windows: venv\Scripts\activate

# Installer les dépendances
pip install -r requirements.txt

# Installer FFmpeg (requis pour Whisper)
# macOS
brew install ffmpeg

# Ubuntu/Debian
sudo apt-get install ffmpeg
```

### Lancer le service

```bash
python main.py
```

Le service sera accessible sur `http://localhost:8001`

### Tests

```bash
# Health check
curl http://localhost:8001/health

# Transcription (exemple avec un fichier audio en base64)
curl -X POST http://localhost:8001/transcribe/base64 \
  -H "Content-Type: application/json" \
  -d '{"audioBase64": "...", "language": "fr"}'
```

## 📝 API Endpoints

- `GET /health` - Vérifie l'état du service
- `POST /transcribe/file` - Transcription depuis un fichier multipart
- `POST /transcribe/base64` - Transcription depuis un audio encodé en base64

## ⚙️ Modèles Whisper disponibles

- `tiny` - Le plus rapide, moins précis
- `base` - Bon équilibre (recommandé par défaut)
- `small` - Plus précis, plus lent
- `medium` - Très précis, lent
- `large` - Le plus précis, très lent

Pour changer le modèle, définissez la variable d'environnement `WHISPER_MODEL`.

## 🐳 Build Docker local

```bash
# Construire l'image
docker build -t transcription-service .

# Lancer le conteneur
docker run -p 8001:8001 -e WHISPER_MODEL=base transcription-service
```

## 📊 Performance

- Le modèle `base` nécessite environ 1GB de RAM
- Le chargement initial du modèle peut prendre 10-30 secondes
- La transcription d'un fichier de 1 minute prend environ 2-5 secondes avec le modèle `base`

## 🔒 Sécurité

- Le service accepte les requêtes depuis toutes les origines (CORS configuré)
- En production, limitez les origines autorisées dans `main.py`
- Le service utilise un utilisateur non-root dans le conteneur Docker

## 🐛 Dépannage

### Le service ne démarre pas
- Vérifiez que FFmpeg est installé
- Vérifiez les logs dans Render
- Vérifiez que le port est correctement configuré

### Erreur de mémoire
- Utilisez un modèle plus petit (`tiny` ou `base`)
- Augmentez la mémoire allouée sur Render

### Transcription lente
- Utilisez un modèle plus petit
- Vérifiez les ressources allouées sur Render
