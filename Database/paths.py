#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
paths.py — Résolution de chemins compatible dev + Nuitka (standalone/onefile).
==============================================================================
"""
import sys
from pathlib import Path


def get_app_dir() -> Path:
    """
    Retourne la racine du projet.
    - Dev via Main.py       : racine du projet
    - Dev via tools/*.py    : racine du projet (remonte)
    - Binaire Nuitka        : dossier du binaire
    """
    try:
        p = Path(sys.argv[0]).resolve().parent

        # Mode binaire compilé (Nuitka) : dossier du binaire directement
        if getattr(sys, "frozen", False) or getattr(sys, "__compiled__", False):
            return p

        # Mode dev : cherche Main.py en remontant (max 5 niveaux)
        current = p
        for _ in range(5):
            if (current / "Main.py").exists():
                return current
            if current.parent == current:
                break
            current = current.parent

        return p
    except Exception:
        return Path.cwd()


def is_onefile() -> bool:
    """Détecte le mode Nuitka --onefile."""
    # En onefile, sys.executable pointe vers le binaire,
    # et sys.argv[0] aussi, mais __compiled__ existe dans les 2 cas.
    # Le moyen fiable : présence d'un dossier temporaire _MEI ou similaire.
    s = str(sys.argv[0])
    return "_MEI" in s or getattr(sys, "nuitka_onefile", False)


def get_data_dir() -> Path:
    """
    Dossier racine des DONNÉES persistantes :
      - Dev        : dossier du projet
      - Standalone : dossier du binaire (persistant)
      - Onefile    : ~/.novapharma/ (car le temporaire est effacé)
    """
    if is_onefile():
        base = Path.home() / ".novapharma"
        base.mkdir(parents=True, exist_ok=True)
        return base
    return get_app_dir()


def get_db_path() -> Path:
    """Chemin de la base SQLite (persistant, jamais dans le temporaire)."""
    return get_data_dir() / "Database" / "NovaPharma.db"


def get_schema_path() -> Path:
    """Chemin de schema.sql (toujours à côté du binaire ou du projet)."""
    return get_app_dir() / "Database" / "schema.sql"


def get_public_key_path() -> Path:
    """Chemin de Core/public.pem (à côté du binaire ou du projet)."""
    return get_app_dir() / "Core" / "public.pem"