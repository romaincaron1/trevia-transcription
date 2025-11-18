"""
Microservice de transcription vocale utilisant Whisper
Expose une API REST pour transcrire des fichiers audio
"""
import os
import tempfile
import base64
import logging
import ssl
from pathlib import Path
from typing import Optional
from contextlib import asynccontextmanager

# IMPORTANT: Désactiver la vérification SSL AVANT l'import de whisper
# Cette ligne doit être ici, avant que whisper ne soit importé
ssl._create_default_https_context = ssl._create_unverified_context

import whisper
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Modèle Whisper (chargé une seule fois au démarrage)
whisper_model = None
MODEL_NAME = os.getenv("WHISPER_MODEL", "tiny")  # tiny, base, small, medium, large
# Par défaut: "tiny" (optimisé pour 512MB RAM, plan Starter Render)


def load_whisper_model():
    """Charge le modèle Whisper au démarrage"""
    global whisper_model
    if whisper_model is None:
        logger.info(f"Chargement du modèle Whisper: {MODEL_NAME}")
        try:
            whisper_model = whisper.load_model(MODEL_NAME)
            logger.info(f"Modèle Whisper {MODEL_NAME} chargé avec succès")
        except Exception as e:
            logger.error(f"Erreur lors du chargement du modèle Whisper: {e}")
            raise
    return whisper_model


# Lifespan handler pour remplacer @app.on_event (déprécié)
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    load_whisper_model()
    yield
    # Shutdown (optionnel)
    pass


# Initialisation de FastAPI avec lifespan
app = FastAPI(
    title="Transcription Service",
    description="Microservice de transcription vocale avec Whisper",
    version="1.0.0",
    lifespan=lifespan
)

# Configuration CORS pour permettre les appels depuis le backend Spring Boot
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En production, spécifier les origines autorisées
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Modèles Pydantic pour les requêtes/réponses
class TranscriptionRequest(BaseModel):
    audioBase64: str
    language: Optional[str] = "fr"


class TranscriptionResponse(BaseModel):
    transcription: str
    message: str


class HealthResponse(BaseModel):
    status: str
    model: str


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Vérifie l'état du service"""
    return HealthResponse(
        status="healthy",
        model=MODEL_NAME
    )


@app.post("/transcribe/file", response_model=TranscriptionResponse)
async def transcribe_file(
    file: UploadFile = File(...),
    language: str = Form(default="fr")
):
    """
    Transcrit un fichier audio uploadé
    
    Args:
        file: Fichier audio (wav, mp3, m4a, etc.)
        language: Code langue ISO (ex: fr, en, es). Par défaut: fr
    
    Returns:
        TranscriptionResponse avec le texte transcrit
    """
    if whisper_model is None:
        raise HTTPException(status_code=503, detail="Modèle Whisper non chargé")
    
    # Créer un fichier temporaire pour stocker l'audio
    temp_file = None
    try:
        # Lire le contenu du fichier
        contents = await file.read()
        
        # Créer un fichier temporaire
        suffix = Path(file.filename).suffix if file.filename else ".wav"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
            temp_file.write(contents)
            temp_path = temp_file.name
        
        logger.info(f"Transcription du fichier: {file.filename}, langue: {language}")
        
        # Transcrire avec Whisper avec paramètres optimisés
        result = whisper_model.transcribe(
            temp_path,
            language=language if language != "auto" else None,
            task="transcribe",
            temperature=0.0,  # Plus déterministe et précis (0.0 = plus précis, 1.0 = plus créatif)
            beam_size=5,  # Plus de candidats évalués (améliore la précision)
            best_of=5,  # Nombre de candidats à générer
            patience=1.0,  # Patience pour le beam search
            condition_on_previous_text=True,  # Utilise le contexte précédent
            initial_prompt="Rendez-vous médical, rendez-vous professionnel, rendez-vous personnel, rendez-vous chez le médecin, rendez-vous chez le dentiste, rendez-vous avec un client"
        )
        
        transcription = result["text"].strip()
        logger.info(f"Transcription réussie: {transcription[:50]}...")
        
        return TranscriptionResponse(
            transcription=transcription,
            message="Transcription réussie"
        )
        
    except Exception as e:
        logger.error(f"Erreur lors de la transcription: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la transcription: {str(e)}"
        )
    finally:
        # Nettoyer le fichier temporaire
        if temp_file and os.path.exists(temp_path):
            try:
                os.unlink(temp_path)
            except Exception as e:
                logger.warning(f"Impossible de supprimer le fichier temporaire: {e}")


@app.post("/transcribe/base64", response_model=TranscriptionResponse)
async def transcribe_base64(request: TranscriptionRequest):
    """
    Transcrit un audio envoyé en base64
    
    Args:
        request: TranscriptionRequest contenant l'audio en base64 et la langue
    
    Returns:
        TranscriptionResponse avec le texte transcrit
    """
    if whisper_model is None:
        raise HTTPException(status_code=503, detail="Modèle Whisper non chargé")
    
    temp_file = None
    try:
        # Décoder le base64
        try:
            audio_bytes = base64.b64decode(request.audioBase64)
        except Exception as e:
            raise HTTPException(
                status_code=400,
                detail=f"Erreur lors du décodage base64: {str(e)}"
            )
        
        # Créer un fichier temporaire
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_file:
            temp_file.write(audio_bytes)
            temp_path = temp_file.name
        
        logger.info(f"Transcription depuis base64, langue: {request.language}")
        
        # Transcrire avec Whisper avec paramètres optimisés
        language = request.language if request.language and request.language != "auto" else None
        result = whisper_model.transcribe(
            temp_path,
            language=language,
            task="transcribe",
            temperature=0.0,  # Plus déterministe et précis (0.0 = plus précis, 1.0 = plus créatif)
            beam_size=5,  # Plus de candidats évalués (améliore la précision)
            best_of=5,  # Nombre de candidats à générer
            patience=1.0,  # Patience pour le beam search
            condition_on_previous_text=True,  # Utilise le contexte précédent
            initial_prompt="Rendez-vous médical, rendez-vous professionnel, rendez-vous personnel, rendez-vous chez le médecin, rendez-vous chez le dentiste, rendez-vous avec un client"
        )
        
        transcription = result["text"].strip()
        logger.info(f"Transcription réussie: {transcription[:50]}...")
        
        return TranscriptionResponse(
            transcription=transcription,
            message="Transcription réussie"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erreur lors de la transcription: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la transcription: {str(e)}"
        )
    finally:
        # Nettoyer le fichier temporaire
        if temp_file and os.path.exists(temp_path):
            try:
                os.unlink(temp_path)
            except Exception as e:
                logger.warning(f"Impossible de supprimer le fichier temporaire: {e}")


if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("PORT", 8001))
    host = os.getenv("HOST", "0.0.0.0")
    
    logger.info(f"Démarrage du service de transcription sur {host}:{port}")
    uvicorn.run(app, host=host, port=port)

