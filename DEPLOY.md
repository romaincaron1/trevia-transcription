# Guide de déploiement sur Render

## 🚀 Déploiement rapide

### 1. Préparer le repository Git

Assurez-vous que tous les fichiers suivants sont commités dans votre repository :
- `Dockerfile`
- `.dockerignore`
- `requirements.txt`
- `main.py`
- `render.yaml` (optionnel)

### 2. Créer un service sur Render

1. Allez sur https://dashboard.render.com
2. Cliquez sur **"New +"** → **"Web Service"**
3. Connectez votre repository Git (GitHub, GitLab, Bitbucket)
4. Sélectionnez le repository contenant le service de transcription

### 3. Configuration du service

**Informations de base :**
- **Name**: `transcription-service` (ou votre choix)
- **Environment**: `Docker` (Render détectera automatiquement le Dockerfile)
- **Region**: Choisissez la région la plus proche de vos utilisateurs
- **Branch**: `main` (ou la branche que vous utilisez)

**Plan :**
- Pour le modèle `tiny`: **Starter** (512MB RAM) - recommandé pour le plan gratuit
- Pour le modèle `base`: **Starter** (512MB RAM) - peut fonctionner mais limite
- Pour le modèle `small` ou plus: **Standard** (2GB RAM) ou plus - payant

**Variables d'environnement :**
- `WHISPER_MODEL`: `tiny` (par défaut, optimisé pour 512MB RAM)
  - `tiny`: ~75MB, ~256-512MB RAM (recommandé pour plan gratuit)
  - `base`: ~150MB, ~512MB-1GB RAM (peut dépasser 512MB)
  - `small`: ~500MB, ~1-2GB RAM (nécessite plan payant)
- `HOST`: `0.0.0.0` (déjà défini dans le Dockerfile)
- `PORT`: Automatiquement défini par Render (ne pas modifier)
- `PYTHONHASHSEED`: `0` (optimisation mémoire)
- `MALLOC_ARENA_MAX`: `2` (limite l'utilisation mémoire)

**Health Check :**
- Render détectera automatiquement `/health` depuis le `render.yaml`
- Ou configurez manuellement : `GET /health`

### 4. Déploiement

1. Cliquez sur **"Create Web Service"**
2. Render va :
   - Cloner votre repository
   - Construire l'image Docker
   - Installer les dépendances
   - Démarrer le service
3. Le premier déploiement peut prendre 5-10 minutes (téléchargement du modèle Whisper)

### 5. Obtenir l'URL du service

Une fois déployé, Render vous donnera une URL comme :
```
https://transcription-service-xxxx.onrender.com
```

### 6. Mettre à jour le backend Spring Boot

Dans votre backend, mettez à jour la configuration :

**Via `application.yml` :**
```yaml
transcription:
  service:
    url: https://transcription-service-xxxx.onrender.com
```

**Ou via variable d'environnement :**
```bash
TRANSCRIPTION_SERVICE_URL=https://transcription-service-xxxx.onrender.com
```

## 🔧 Test du service déployé

```bash
# Health check
curl https://transcription-service-xxxx.onrender.com/health

# Devrait retourner :
# {"status":"healthy","model":"base"}
```

## 📊 Monitoring

- Les logs sont disponibles dans le dashboard Render
- Le service redémarre automatiquement en cas de crash
- Render surveille automatiquement l'endpoint `/health`

## 💰 Coûts

- **Starter Plan** (gratuit) : Service peut s'endormir après 15 min d'inactivité
- **Standard Plan** (payant) : Service toujours actif, meilleures performances

Pour éviter l'endormissement sur le plan gratuit, vous pouvez configurer un cron job qui appelle `/health` toutes les 10 minutes.

## 🐛 Dépannage

### Le service ne démarre pas
- Vérifiez les logs dans Render
- Vérifiez que FFmpeg est bien installé (déjà dans le Dockerfile)
- Vérifiez que le port est correctement configuré

### Erreur de mémoire (Out of memory)
- **Solution immédiate** : Utilisez le modèle `tiny` au lieu de `base`
  - Définissez `WHISPER_MODEL=tiny` dans les variables d'environnement Render
  - Le modèle `tiny` fonctionne avec 512MB RAM (plan Starter gratuit)
- Si vous avez besoin de plus de précision :
  - Passez au plan **Standard** (2GB RAM) sur Render (payant)
  - Vous pourrez alors utiliser `base` ou `small`
- Le modèle `base` nécessite ~1GB RAM, ce qui dépasse le plan Starter (512MB)

### Service lent
- Le modèle `base` est recommandé pour un bon équilibre
- Vérifiez les ressources allouées sur Render

### Le service s'endort (plan gratuit)
- Configurez un service externe pour appeler `/health` régulièrement
- Ou passez au plan Standard

## 🔄 Mise à jour

Pour mettre à jour le service :
1. Poussez vos modifications sur Git
2. Render détectera automatiquement les changements
3. Un nouveau déploiement sera lancé automatiquement

Ou manuellement :
1. Allez dans le dashboard Render
2. Cliquez sur **"Manual Deploy"** → **"Deploy latest commit"**

