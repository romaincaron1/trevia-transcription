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
- Pour le modèle `base`: **Starter** (512MB RAM) minimum
- Pour le modèle `small`: **Starter** (512MB RAM) recommandé
- Pour les modèles plus grands: **Standard** (2GB RAM) ou plus

**Variables d'environnement :**
- `WHISPER_MODEL`: `base` (recommandé pour commencer)
- `HOST`: `0.0.0.0` (déjà défini dans le Dockerfile)
- `PORT`: Automatiquement défini par Render (ne pas modifier)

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

### Erreur de mémoire
- Utilisez un modèle plus petit (`base` au lieu de `small` ou `medium`)
- Augmentez le plan sur Render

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

