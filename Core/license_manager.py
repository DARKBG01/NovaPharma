#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
license_manager.py — Gestion des licences Nova Pharma (Ed25519).
================================================================
Vérifie les signatures Ed25519 avec la clé publique embarquée.
NE PEUT PAS générer de licences (pas de clé privée ici).

Format licence v2 :
    NOVA2-{mid8}-{type}-{exp8}-{nonce6}-{sig_b64url}

Payload signé (binaire UTF-8) :
    v2|{mid8}|{type}|{exp8}|{nonce6}|{issued_at_iso}
"""
import base64
import hashlib
import hmac
import json
import logging
import os
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from Database.paths import get_public_key_path, get_data_dir

from Database import db

logger = logging.getLogger(__name__)

APP_DIR = get_data_dir()


PUBLIC_KEY_PATH = get_public_key_path()

# Configuration essai
TRIAL_DAYS = 30
TRIAL_FILE_MAIN = Path.home() / ".novapharma" / "trial.dat"
TRIAL_FILE_BAK = APP_DIR / "Database" / ".trial.dat"
CLOCK_TOLERANCE_SECONDS = 3600  # 1h de tolérance de recul


# ══════════════════════════════════════════════════════════════════
# Utilitaires base64url
# ══════════════════════════════════════════════════════════════════
def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(s: str) -> bytes:
    pad = "=" * (4 - len(s) % 4)
    return base64.urlsafe_b64decode(s + pad)

def _build_payload(mid8: str, typ: str, exp8: str,
                   nonce: str, issued_at: str) -> bytes:
    """Payload signé (convention à garder IDENTIQUE dans Master)."""
    return f"v2|{mid8}|{typ}|{exp8}|{nonce}|{issued_at}".encode("utf-8")
# ══════════════════════════════════════════════════════════════════
# Chargement de la clé publique
# ══════════════════════════════════════════════════════════════════
_PUBLIC_KEY_CACHE: Optional[Ed25519PublicKey] = None


def _get_public_key() -> Ed25519PublicKey:
    """Charge la clé publique Ed25519 depuis Core/public.pem."""
    global _PUBLIC_KEY_CACHE
    if _PUBLIC_KEY_CACHE is not None:
        return _PUBLIC_KEY_CACHE

    if not PUBLIC_KEY_PATH.exists():
        raise RuntimeError(
            f"Clé publique absente : {PUBLIC_KEY_PATH}\n"
            "Lance tools/generate_ed25519_keys.py sur le PC Master.")

    pem = PUBLIC_KEY_PATH.read_bytes()
    _PUBLIC_KEY_CACHE = serialization.load_pem_public_key(pem)
    logger.info(
        "Clé publique Ed25519 chargée (fingerprint=%s)",
        hashlib.sha256(pem).hexdigest()[:16])
    return _PUBLIC_KEY_CACHE


# ══════════════════════════════════════════════════════════════════
# Machine ID
# ══════════════════════════════════════════════════════════════════
def _get_mid() -> str:
    """Machine ID complet (SHA-256 hex)."""
    try:
        from Database import machine_id
        return machine_id.get_machine_id()
    except Exception:
        logger.exception("Impossible de lire le Machine ID")
        return "unknown"


def _get_mid8() -> str:
    """8 premiers caractères du Machine ID (identifiant visuel)."""
    return _get_mid()[:8].upper()


# ══════════════════════════════════════════════════════════════════
# Parsing / vérification licence v2
# ══════════════════════════════════════════════════════════════════
def _parse_license(key: str) -> Optional[dict]:
    """Parse NOVA2-{mid8}-{type}-{exp8}-{nonce6}-{issued6}-{sig_b64}.

    ⚠️  La signature base64url peut contenir des '-' → split limité à 6.
    ⚠️  Ne PAS upper la clé : la signature est case-sensitive.
    """
    key = (key or "").strip()
    if not key[:6].upper() == "NOVA2-":
        return None

    parts = key.split("-", 6)
    if len(parts) != 7:
        return None

    _, mid8, typ, exp8, nonce6, issued6, sig_b64 = parts

    mid8 = mid8.upper()
    typ = typ.upper()
    nonce6 = nonce6.upper()
    # exp8, issued6 : chiffres. sig_b64 : NE PAS TOUCHER.

    if len(mid8) != 8 or typ not in ("L", "T"):
        return None
    if typ == "L" and exp8 != "00000000":
        return None
    if typ == "T":
        try:
            datetime.strptime(exp8, "%Y%m%d")
        except ValueError:
            return None
    if len(nonce6) != 6 or len(issued6) != 6:
        return None
    if not sig_b64:
        return None

    return {
        "mid8": mid8, "type": typ, "exp8": exp8,
        "nonce": nonce6, "issued": issued6,
        "sig_b64": sig_b64,
    }


def _verify_license(key: str) -> tuple[bool, dict, str]:
    """Vérifie une clé de licence v2.1."""
    parsed = _parse_license(key)
    if not parsed:
        return False, {}, "Format de clé invalide"

    # 1. Vérif MID8
    if parsed["mid8"] != _get_mid8():
        return False, {}, (
            f"Clé liée à un autre poste "
            f"(attendu {parsed['mid8']}, actuel {_get_mid8()})")

    # 2. Reconstruit payload
    issued_iso = _issued6_to_iso(parsed["issued"])
    if not issued_iso:
        return False, {}, "Date d'émission invalide"

    payload = _build_payload(
        parsed["mid8"], parsed["type"],
        parsed["exp8"], parsed["nonce"], issued_iso)

    # 3. Vérifie signature
    try:
        sig = _b64url_decode(parsed["sig_b64"])
        if len(sig) != 64:
            return False, {}, "Signature Ed25519 invalide (longueur)"
        _get_public_key().verify(sig, payload)
    except InvalidSignature:
        return False, {}, "Signature cryptographique invalide"
    except Exception as e:
        logger.exception("Erreur vérification Ed25519")
        return False, {}, f"Erreur de vérification : {e}"

    # 4. Vérifie expiration (si temporaire)
    lifetime = parsed["type"] == "L"
    exp_ts = 0
    if not lifetime:
        try:
            exp_dt = datetime.strptime(parsed["exp8"], "%Y%m%d")
            exp_dt = exp_dt.replace(hour=23, minute=59, second=59)
            exp_ts = exp_dt.timestamp()
            if time.time() > exp_ts:
                return False, {}, (
                    f"Licence expirée le "
                    f"{exp_dt.strftime('%d/%m/%Y')}")
        except Exception:
            return False, {}, "Date d'expiration invalide"

    return True, {
        "mid8": parsed["mid8"],
        "type": parsed["type"],
        "lifetime": lifetime,
        "exp8": parsed["exp8"],
        "exp_ts": exp_ts,
        "exp": exp_ts,  # ← AJOUT : alias pour compatibilité UI
        "nonce": parsed["nonce"],
        "issued": parsed["issued"],
    }, "Licence valide"


def _issued6_to_iso(issued6: str) -> str:
    """Convertit YYMMDD → ISO 8601."""
    try:
        dt = datetime.strptime(issued6, "%y%m%d")
        return dt.strftime("%Y-%m-%dT00:00:00")
    except Exception:
        return ""


# ══════════════════════════════════════════════════════════════════
# Persistance licence (DB)
# ══════════════════════════════════════════════════════════════════
def _get_stored_license() -> str:
    """Retourne la licence stockée en DB, ou ''."""
    try:
        return db.get_config("license_key", "") or ""
    except Exception:
        return ""


def save_license(key: str) -> bool:
    """Enregistre une licence en DB (après vérification)."""
    ok, payload, msg = _verify_license(key)
    if not ok:
        logger.warning("save_license refusé : %s", msg)
        return False
    try:
        db.set_config("license_key", key.strip(), type_="str")
        db.set_config("license_type",
                      payload["type"], type_="str")
        db.set_config("license_exp_ts",
                      str(payload["exp_ts"]), type_="str")
        db.set_config("license_issued",
                      payload["issued"], type_="str")
        return True
    except Exception:
        logger.exception("Erreur save_license")
        return False


# ══════════════════════════════════════════════════════════════════
# Essai gratuit (trial) — conservé de l'ancien code
# ══════════════════════════════════════════════════════════════════
def _write_trial(stamp: dict) -> None:
    """Écrit le stamp d'essai dans les 2 emplacements (signé)."""
    payload = json.dumps(stamp, sort_keys=True).encode("utf-8")
    mac = hmac.new(b"trial-v2", payload, hashlib.sha256).digest()
    blob = b"V2" + payload + b"|" + mac

    for path in (TRIAL_FILE_MAIN, TRIAL_FILE_BAK):
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(blob)
        except Exception:
            logger.exception("Erreur écriture trial %s", path)


def _read_trial() -> Optional[dict]:
    """Lit le stamp d'essai (essaie les 2 emplacements)."""
    for path in (TRIAL_FILE_MAIN, TRIAL_FILE_BAK):
        try:
            if not path.exists():
                continue
            blob = path.read_bytes()
            if not blob.startswith(b"V2"):
                continue
            parts = blob[2:].rsplit(b"|", 1)
            if len(parts) != 2:
                continue
            payload, mac = parts
            expected = hmac.new(
                b"trial-v2", payload, hashlib.sha256).digest()
            if not hmac.compare_digest(mac, expected):
                logger.warning("Trial falsifié : %s", path)
                continue
            return json.loads(payload)
        except Exception:
            continue
    return None


def _init_trial() -> dict:
    """Initialise ou recharge le stamp d'essai."""
    stamp = _read_trial()
    if stamp:
        # Anti-recul d'horloge (compare en INT, pas float)
        last = int(stamp.get("last_seen", 0))
        now = int(time.time())
        if now < last - CLOCK_TOLERANCE_SECONDS:
            logger.error("Recul d'horloge détecté")
            stamp["clock_tampered"] = True
        stamp["last_seen"] = now        # ← INT au lieu de float
        _write_trial(stamp)
        return stamp

    # Première initialisation — TOUT en INT
    now = int(time.time())
    stamp = {
        "start": now,
        "last_seen": now,
        "install_id": hashlib.sha256(
            os.urandom(32)).hexdigest()[:16],
    }
    _write_trial(stamp)
    return stamp


# ══════════════════════════════════════════════════════════════════
# API publique (compatible avec l'ancien code)
# ══════════════════════════════════════════════════════════════════
def get_trial_days_left() -> int:
    """
    Retourne :
      -1 : licence valide (pas d'essai en cours)
      -2 : erreur (horloge falsifiée)
       0 : essai expiré
      >0 : jours restants d'essai
    """
    # 1. Licence valide ?
    stored = _get_stored_license()
    if stored:
        ok, _, _ = _verify_license(stored)
        if ok:
            return -1

    # 2. Essai en cours ?
    stamp = _init_trial()

    if stamp.get("clock_tampered"):
        return -2

    start = int(stamp.get("start", 0))
    if not start:
        return 0

    elapsed = int(time.time() - start)
    remaining = TRIAL_DAYS * 86400 - elapsed
    if remaining <= 0:
        return 0
    return int(remaining // 86400) + 1


def is_license_valid() -> bool:
    """Raccourci pour savoir si une licence valide est active."""
    stored = _get_stored_license()
    if not stored:
        return False
    ok, _, _ = _verify_license(stored)
    return ok


def reset_trial():
    """⚠️ Réservé aux tests — supprime le stamp d'essai."""
    for path in (TRIAL_FILE_MAIN, TRIAL_FILE_BAK):
        try:
            if path.exists():
                path.unlink()
        except Exception:
            pass


# ══════════════════════════════════════════════════════════════════
# POINT D'ENTRÉE — Vérification au démarrage
# ══════════════════════════════════════════════════════════════════
def check_license_and_trial() -> tuple[bool, int, str]:
    """
    Vérifie la licence + l'essai au démarrage.

    Retourne (ok, days_left, msg) :
        ok        : bool  — l'application peut démarrer
        days_left : int   — jours restants ou code d'erreur :
                            > 0  → essai en cours (N jours restants)
                            0    → essai expiré
                            -1   → licence valide (pas d'essai à décompter)
                            -2   → horloge système reculée
                            -3   → clé publique Ed25519 absente
        msg       : str   — message descriptif (pour logs / affichage)

    ⚠️  Cette fonction ne montre AUCUN dialogue.
        Main.py gère l'affichage selon (ok, days_left, msg).
    """
    try:
        # ─── 1. Licence valide ? ───
        stored = _get_stored_license()
        if stored:
            try:
                ok, payload, vmsg = _verify_license(stored)
                if ok:
                    label = ("À VIE" if payload["lifetime"]
                             else f"expire le {payload['exp8']}")
                    logger.info("Licence valide (%s)", label)
                    return True, -1, f"Licence valide ({label})"
                logger.warning("Licence stockée invalide : %s", vmsg)
                # On continue vers l'essai (au cas où il serait encore actif)
            except RuntimeError as e:
                logger.error("Clé publique absente : %s", e)
                return False, -3, f"Clé publique absente : {e}"
            except Exception as e:
                logger.exception("Erreur vérification licence stockée")
                return False, -1, f"Erreur vérification licence : {e}"

        # ─── 2. Essai en cours ? ───
        try:
            days = get_trial_days_left()
        except RuntimeError as e:
            logger.error("Clé publique absente : %s", e)
            return False, -3, f"Clé publique absente : {e}"
        except Exception as e:
            logger.exception("Erreur get_trial_days_left")
            return False, -1, f"Erreur essai : {e}"

        if days > 0:
            logger.info("Essai en cours — %d jour(s) restant(s)", days)
            return True, days, f"Essai : {days} jour(s) restant(s)"

        if days == -2:
            logger.error("Recul d'horloge détecté")
            return False, -2, "Date système reculée — corrigez l'horloge"

        if days == 0:
            logger.warning("Essai expiré — licence requise")
            return False, 0, "Essai expiré — activez une licence"

        # Cas inattendu (ne devrait pas arriver)
        logger.warning(
            "get_trial_days_left() a retourné %d — cas inattendu", days)
        return False, days, f"État licence inattendu (days={days})"

    except Exception as e:
        logger.exception("Erreur critique check_license_and_trial")
        # Sécurité : en cas d'erreur non gérée, on autorise le démarrage
        # pour ne pas bloquer la pharmacie. Les logs gardent la trace.
        return True, -1, f"Erreur non gérée (démarrage autorisé) : {e}"


# ══════════════════════════════════════════════════════════════════
# Dialogues de blocage
# ══════════════════════════════════════════════════════════════════
def _show_license_required_dialog() -> bool:
    """
    Affiche le dialogue d'activation (essai expiré).
    Retourne True si l'utilisateur a activé une licence, False sinon.
    """
    try:
        from PySide6 import QtWidgets

        # Essaie le dialog dédié s'il existe
        try:
            from Core.license_dialog import LicenseDialog
            dlg = LicenseDialog()
            if dlg.exec() == QtWidgets.QDialog.Accepted:
                return is_license_valid()
            return False
        except ImportError:
            pass  # Pas de dialog dédié → fallback

        # Fallback : dialog minimal
        msg = QtWidgets.QMessageBox()
        msg.setIcon(QtWidgets.QMessageBox.Warning)
        msg.setWindowTitle("Licence requise — Nova Pharma")
        msg.setTextFormat(0)  # Qt.RichText
        msg.setText(
            "<h3>Votre période d'essai est terminée</h3>"
            "<p>Pour continuer à utiliser Nova Pharma, vous devez "
            "activer une licence.</p>"
            "<p><b>Comment activer :</b></p>"
            "<ol>"
            "<li>Notez votre <b>Machine ID</b> :</li>"
            f"<pre style='background:#f1f5f9;padding:8px;'>{_get_mid()}</pre>"
            "<li>Contactez TEAM NOVA :</li>"
            "<ul>"
            "<li>WhatsApp : <b>+243 808 775 085</b></li>"
            "<li>Email : teamnovaoff@gmail.com</li>"
            "</ul>"
            "<li>Collez la clé reçue dans "
            "<b>Paramètres → Licence</b> au prochain lancement.</li>"
            "</ol>")
        msg.setStandardButtons(QtWidgets.QMessageBox.Ok)
        msg.exec()
        return False

    except Exception:
        logger.exception("Erreur _show_license_required_dialog")
        return False


def _show_clock_error_dialog() -> None:
    """Affiche le dialogue d'erreur de recul d'horloge."""
    try:
        from PySide6 import QtWidgets
        QtWidgets.QMessageBox.critical(
            None, "Erreur de date système",
            "<h3>⚠️ Date système invalide</h3>"
            "<p>Nova Pharma a détecté que la date de votre ordinateur "
            "a été reculée.</p>"
            "<p>Corrigez la date et l'heure de votre système, puis "
            "relancez l'application.</p>"
            "<p>Si le problème persiste, contactez TEAM NOVA :<br>"
            "WhatsApp : +243 808 775 085</p>")
    except Exception:
        logger.exception("Erreur _show_clock_error_dialog")


def _show_public_key_error_dialog(error_message: str) -> None:
    """Affiche un message d'erreur si la clé publique Ed25519 est absente."""
    try:
        from PySide6 import QtWidgets
        QtWidgets.QMessageBox.critical(
            None, "Installation incomplète",
            "<h3>❌ Clé publique manquante</h3>"
            "<p>Le fichier <code>Core/public.pem</code> est absent ou "
            "illisible.</p>"
            "<p><b>Solution :</b></p>"
            "<ol>"
            "<li>Sur le PC de développement, lancez :<br>"
            "<code>python tools/generate_ed25519_keys.py</code></li>"
            "<li>Copiez <code>Core/public.pem</code> dans "
            "l'installation client.</li>"
            "<li>Relancez Nova Pharma.</li>"
            "</ol>"
            f"<p><i>Détail technique : {error_message}</p></i>")
    except Exception:
        logger.exception("Erreur _show_public_key_error_dialog")

def _get_trial_file_path() -> Path:
    """Wrapper : retourne le chemin du fichier trial principal."""
    return TRIAL_FILE_MAIN


def _get_trial_backup_path() -> Path:
    """Wrapper : retourne le chemin du backup trial."""
    return TRIAL_FILE_BAK