#!/bin/bash

# Script de démarrage du service de transcription

# Vérifier si un environnement virtuel existe
if [ ! -d "venv" ]; then
    echo "Création de l'environnement virtuel..."
    python3 -m venv venv
fi

# Activer l'environnement virtuel
echo "Activation de l'environnement virtuel..."
source venv/bin/activate

# Installer les dépendances si nécessaire
if [ ! -f "venv/.installed" ]; then
    echo "Installation des dépendances (cela peut prendre plusieurs minutes)..."
    pip install -r requirements.txt
    touch venv/.installed
fi

# Démarrer le service
echo "Démarrage du service de transcription..."
python main.py

