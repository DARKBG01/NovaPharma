#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/test_trial.py — Test de l'essai gratuit (dev only).
==========================================================
Corrige le bug : --expire modifie maintenant `start` dans le fichier
trial (au lieu de poser un flag DB ignoré).

Usage :
    python tools/test_trial.py --status
    python tools/test_trial.py --expire
    python tools/test_trial.py --corrupt
    python tools/test_trial.py --reset
    python tools/test_trial.py --show-files
"""
import argparse
import hashlib
import hmac
import json
import sys
import time
from pathlib import Path

# ⚠️ IMPORTANT : fixer sys.argv[0] AVANT d'importer license_manager
# (sinon Database.paths cherche la DB au mauvais endroit)
_PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.argv[0] = str(_PROJECT_ROOT / "Main.py")
sys.path.insert(0, str(_PROJECT_ROOT))

from Core.license_manager import (  # noqa: E402
    TRIAL_FILE_MAIN,
    TRIAL_FILE_BAK,
    TRIAL_DAYS,
    _read_trial,
    _write_trial,
    _get_stored_license,
    get_trial_days_left,
)

DAY = 86400


# ══════════════════════════════════════════════════════════════════
# Commandes
# ══════════════════════════════════════════════════════════════════
def status():
    """Affiche l'état actuel du trial."""
    print("=" * 55)
    print("ÉTAT DU TRIAL")
    print("=" * 55)

    lic = _get_stored_license()
    print(f"license_key présente : {'Oui' if lic else 'Non'}")

    print(f"\nFichier principal  : {TRIAL_FILE_MAIN}")
    print(f"  {'✓ existe' if TRIAL_FILE_MAIN.exists() else '❌ absent'}")
    print(f"Fichier backup     : {TRIAL_FILE_BAK}")
    print(f"  {'✓ existe' if TRIAL_FILE_BAK.exists() else '❌ absent'}")

    stamp = _read_trial()
    if not stamp:
        print("\n❌ Aucun stamp trial valide (MAC invalide ou absent)")
        return

    print(f"\nStamp :")
    print(f"  start     : {stamp.get('start')}")
    print(f"  last_seen : {stamp.get('last_seen')}")
    print(f"  install   : {stamp.get('install_id')}")

    start = stamp.get("start", 0)
    if start:
        elapsed = time.time() - start
        print(f"  Écoulé    : {int(elapsed // DAY)} jour(s)")

    days_left = get_trial_days_left()
    print()
    if days_left == -1:
        print("✅ Licence valide (pas d'essai en cours)")
    elif days_left == -2:
        print("⚠️  Horloge reculée détectée")
    elif days_left == 0:
        print("🔴 Essai EXPIRÉ")
    else:
        print(f"⏱  Essai : {days_left} jour(s) restant(s)")
    print("=" * 55)


def expire():
    """Force l'expiration : modifie `start` → il y a 31 jours."""
    stamp = _read_trial()
    if not stamp:
        print("❌ Aucun stamp trial valide. Lance --reset d'abord.")
        return

    old_start = stamp.get("start")
    stamp["start"] = time.time() - (31 * DAY)
    stamp["last_seen"] = time.time()
    _write_trial(stamp)

    print("✅ Essai expiré (start modifié)")
    print(f"   start : {old_start} → {stamp['start']}")
    print(f"   Écoulé : 31 jour(s) → days_left devrait être 0")
    print(f"\n   Vérifie avec : python tools/test_trial.py --status")


def corrupt():
    """Corrompt les fichiers trial (test anti-falsification)."""
    count = 0
    for path in (TRIAL_FILE_MAIN, TRIAL_FILE_BAK):
        if path.exists():
            blob = path.read_bytes()
            path.write_bytes(blob[:-1] + bytes([blob[-1] ^ 0xFF]))
            count += 1
            print(f"✅ Corrompu : {path}")

    if count == 0:
        print("❌ Aucun fichier trial à corrompre")
        return

    print(f"\n   Au prochain lancement : ré-init auto (compteur repart à "
          f"{TRIAL_DAYS}j)")


def reset():
    """Réinitialise l'essai : start = maintenant."""
    stamp = {
        "start": time.time(),
        "last_seen": time.time(),
        "install_id": hashlib.sha256(
            str(time.time()).encode()).hexdigest()[:16],
    }
    _write_trial(stamp)
    print(f"✅ Trial réinitialisé → {TRIAL_DAYS} jours restants")
    print(f"   start = {stamp['start']}")
    print(f"   install_id = {stamp['install_id']}")


def show_files():
    """Affiche le contenu brut des fichiers trial (debug)."""
    for path in (TRIAL_FILE_MAIN, TRIAL_FILE_BAK):
        print(f"\n{path}")
        print("-" * 60)
        if not path.exists():
            print("❌ absent")
            continue
        blob = path.read_bytes()
        print(f"Taille    : {len(blob)} octets")
        print(f"Header    : {blob[:2]!r}")
        try:
            parts = blob[2:].rsplit(b"|", 1)
            if len(parts) != 2:
                print("⚠️  Format invalide (pas de '|' séparateur)")
                continue
            payload, mac = parts
            expected = hmac.new(
                b"trial-v2", payload, hashlib.sha256).digest()
            valid = hmac.compare_digest(mac, expected)
            print(f"MAC valide: {valid}")
            if valid:
                print(f"Stamp     : {json.loads(payload)}")
        except Exception as e:
            print(f"Erreur parsing : {e}")


# ══════════════════════════════════════════════════════════════════
def main():
    parser = argparse.ArgumentParser(
        description="Test de l'essai gratuit Nova Pharma (dev only)")
    g = parser.add_mutually_exclusive_group(required=True)
    g.add_argument("--status", action="store_true",
                   help="Affiche l'état actuel")
    g.add_argument("--expire", action="store_true",
                   help="Force l'expiration (start → -31j)")
    g.add_argument("--corrupt", action="store_true",
                   help="Corrompt le fichier trial")
    g.add_argument("--reset", action="store_true",
                   help="Réinitialise (30 jours)")
    g.add_argument("--show-files", action="store_true",
                   help="Montre les fichiers bruts (debug)")

    args = parser.parse_args()

    if args.status:
        status()
    elif args.expire:
        expire()
    elif args.corrupt:
        corrupt()
    elif args.reset:
        reset()
    elif args.show_files:
        show_files()


if __name__ == "__main__":
    main()