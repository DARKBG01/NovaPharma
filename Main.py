#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Nova Pharma — Point d'entrée principal
=======================================
Flux :
  1. Initialise la base (db + seed + migrations)
  2. Détecte le mode (autonome / serveur / client)
  3. Si first_time → Wizard Configuration
  4. Boucle : Login → MainWindow → (Logout → Login | Quitter)
"""

import os
import sys

# ══════════════════════════════════════════════════════════════════
# ⚠️ MODE SERVEUR HEADLESS — DOIT ÊTRE TOUT EN HAUT
#    Avant TOUT import lourd (PySide6, pandas, etc.)
#    Sinon le worker charge Qt inutilement (lent, risque de crash)
# ══════════════════════════════════════════════════════════════════
if "--server-worker" in sys.argv:
    if __name__ == "__main__":
        import logging
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s [%(levelname)s] SERVER : %(message)s")

        try:
            import uvicorn
            from Server.server_main import app

            host = os.environ.get("NOVA_SERVER_HOST", "0.0.0.0")
            port = int(os.environ.get("NOVA_SERVER_PORT", "5001"))

            print(f"▶ Serveur Nova Pharma — http://{host}:{port}", flush=True)
            uvicorn.run(
                app,
                host=host,
                port=port,
                log_level="info",
                access_log=True,
            )
        except Exception:
            logging.exception("Erreur fatale serveur")
            sys.exit(1)

        sys.exit(0)


# ══════════════════════════════════════════════════════════════════
# Imports lourds (seulement si PAS --server-worker)
# ══════════════════════════════════════════════════════════════════
import atexit
import logging
import subprocess
import threading
import time

import pandas as pd
from PySide6 import QtWidgets, QtCore, QtGui

from Database import db, seed
from Client import api_singleton


# ══════════════════════════════════════════════════════════════════
# DÉTECTION BINAIRE COMPILÉ (Nuitka / PyInstaller)
# ══════════════════════════════════════════════════════════════════
def _is_compiled() -> bool:
    """Détecte si on tourne dans un binaire compilé."""
    # 1. Nuitka : __compiled__ est dans __main__, pas dans sys
    try:
        import __main__
        if getattr(__main__, "__compiled__", None) is not None:
            return True
    except Exception:
        pass

    # 2. PyInstaller / cx_Freeze
    if getattr(sys, "frozen", False):
        return True

    # 3. Fallback : inspecter le magic bytes de sys.argv[0]
    try:
        exe = sys.argv[0]
        if exe and os.path.isfile(exe):
            basename = os.path.basename(exe).lower()
            if not basename.startswith("python") and not exe.endswith(".py"):
                with open(exe, "rb") as f:
                    magic = f.read(4)
                # ELF (Linux)
                if magic[:4] == b"\x7fELF":
                    return True
                # PE (Windows)
                if magic[:2] == b"MZ":
                    return True
                # Mach-O (macOS)
                if magic[:4] in (b"\xfe\xed\xfa\xce", b"\xfe\xed\xfa\xcf",
                                 b"\xce\xfa\xed\xfe", b"\xcf\xfa\xed\xfe"):
                    return True
    except Exception:
        pass

    return False


def _get_binary_path() -> str:
    """Retourne le chemin absolu du binaire compilé (fiable)."""
    # 1. Priorité absolue à sys.argv[0] en Nuitka standalone
    exe = sys.argv[0]
    if exe:
        exe_abs = os.path.abspath(exe)
        if os.path.isfile(exe_abs):
            basename = os.path.basename(exe_abs).lower()
            if not basename.startswith("python") and not exe_abs.endswith(".py"):
                return exe_abs

    # 2. Fallback : sys.executable (mais ignore si c'est un python)
    if sys.executable:
        exe_abs = os.path.abspath(sys.executable)
        basename = os.path.basename(exe_abs).lower()
        if not basename.startswith("python") and os.path.isfile(exe_abs):
            return exe_abs

    # 3. Dernier recours
    return sys.argv[0]


# ══════════════════════════════════════════════════════════════════
# SPAWN SERVEUR
# ══════════════════════════════════════════════════════════════════
def spawn_server_if_needed(mode: str):
    """Lance le serveur FastAPI en sous-processus (mode serveur)."""
    if mode != "serveur":
        return None

    logger = logging.getLogger("main")

    # ─── Récupère host/port ───
    try:
        host = db.get_config("server_host", "0.0.0.0") or "0.0.0.0"
        port = db.get_config("server_port", 5001) or 5001
    except Exception:
        host, port = "0.0.0.0", 5001

    # ─── DEBUG (à retirer plus tard) ───
    compiled = _is_compiled()
    logger.info("DEBUG is_compiled = %s", compiled)
    logger.info("DEBUG sys.argv[0] = %r", sys.argv[0])
    logger.info("DEBUG sys.executable = %r", sys.executable)

    # ─── Construction de la commande ───
    if compiled:
        binary = _get_binary_path()
        logger.info("DEBUG binary_path = %r", binary)
        if not os.path.isfile(binary):
            logger.error("❌ Le binaire est introuvable : %r", binary)
            QtWidgets.QMessageBox.critical(
                None, "Erreur serveur",
                f"Impossible de trouver le binaire :\n{binary}")
            raise FileNotFoundError(binary)
        cmd = [binary, "--server-worker"]
        logger.info("Spawn serveur (compilé) : %s", " ".join(cmd))
    else:
        cmd = [sys.executable, "-m", "Server.run_server"]
        logger.info("Spawn serveur (dev) : %s", " ".join(cmd))

    env = os.environ.copy()
    env["NOVA_SERVER_HOST"] = host
    env["NOVA_SERVER_PORT"] = str(port)
    env["NOVA_SERVER_PARENT_PID"] = str(os.getpid())

    # ─── Lancement ───
    try:
        proc = subprocess.Popen(
            cmd,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            creationflags=subprocess.CREATE_NO_WINDOW
                if os.name == "nt" else 0,
        )
    except Exception as e:
        logger.exception("Impossible de lancer le serveur : %s", e)
        QtWidgets.QMessageBox.critical(
            None, "Erreur serveur",
            f"Impossible de lancer le serveur FastAPI.\n\n"
            f"Commande tentée :\n  {' '.join(cmd)}\n\n"
            f"Erreur :\n  {e}")
        raise

    # ─── Thread de logs ───
    def _pipe_logs():
        try:
            for line in iter(proc.stdout.readline, b""):
                if not line:
                    break
                try:
                    logger.info("[SERVER] %s",
                                line.decode("utf-8", "replace").rstrip())
                except Exception:
                    pass
        except Exception:
            pass

    threading.Thread(target=_pipe_logs, daemon=True).start()

    # ─── Attend 2 sec ───
    time.sleep(2.0)

    if proc.poll() is not None:
        logger.error(
            "❌ Le serveur a crashé (code %s)", proc.returncode)
        QtWidgets.QMessageBox.critical(
            None, "Serveur crashé",
            f"Le serveur s'est arrêté immédiatement "
            f"(code {proc.returncode}).\n"
            "Consultez logs/novapharma.log.")
    else:
        logger.info("✅ Serveur lancé (pid=%s)", proc.pid)

    return proc


# ══════════════════════════════════════════════════════════════════
# LICENCE / LOGGING / THEME / MODE
# ══════════════════════════════════════════════════════════════════
def check_license_before_start() -> bool:
    """Vérifie la licence / l'essai avant de lancer l'app."""
    from Core.license_manager import check_license_and_trial
    from Core.license_dialog import LicenseDialog

    ok, days_left, msg = check_license_and_trial()

    if ok:
        if days_left > 0:
            logging.getLogger("main").info(
                f"Essai gratuit : {days_left} jour(s) restant(s)")
        return True

    dlg = LicenseDialog(message=msg)
    if dlg.exec() == QtWidgets.QDialog.Accepted:
        ok2, _, _ = check_license_and_trial()
        return ok2
    return False


def setup_logging():
    from Database.paths import get_data_dir
    log_dir = get_data_dir() / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s : %(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(
                log_dir / "novapharma.log", encoding="utf-8"),
        ],
    )


def run_wizard() -> bool:
    from Configuration import Configuration
    wizard = Configuration()
    return wizard.exec() == QtWidgets.QDialog.Accepted


def apply_light_theme(app: QtWidgets.QApplication) -> None:
    app.setStyle("Fusion")
    p = QtGui.QPalette()
    p.setColor(QtGui.QPalette.Window,          QtGui.QColor("#f0f4f8"))
    p.setColor(QtGui.QPalette.WindowText,      QtGui.QColor("#0f172a"))
    p.setColor(QtGui.QPalette.Base,            QtGui.QColor("#ffffff"))
    p.setColor(QtGui.QPalette.AlternateBase,   QtGui.QColor("#f8fafc"))
    p.setColor(QtGui.QPalette.Text,            QtGui.QColor("#0f172a"))
    p.setColor(QtGui.QPalette.Button,          QtGui.QColor("#ffffff"))
    p.setColor(QtGui.QPalette.ButtonText,      QtGui.QColor("#0f172a"))
    p.setColor(QtGui.QPalette.Highlight,       QtGui.QColor("#0077B6"))
    p.setColor(QtGui.QPalette.HighlightedText, QtGui.QColor("#ffffff"))
    p.setColor(QtGui.QPalette.PlaceholderText, QtGui.QColor("#94a3b8"))
    app.setPalette(p)


def detect_and_init_mode() -> str:
    logger = logging.getLogger("main")

    try:
        mode = db.get_config("server_mode", "autonome") or "autonome"
    except Exception:
        mode = "autonome"

    if mode == "client":
        host = db.get_config("server_host", "127.0.0.1") or "127.0.0.1"
        port = int(db.get_config("server_port", 5001) or 5001)
        logger.info("→ Mode CLIENT — serveur cible : %s:%d", host, port)
        api = api_singleton.init_api(
            base_url=f"http://{host}:{port}", mode="client")
        try:
            info = api.sante()
            logger.info("✅ Serveur joignable — version %s",
                        info.get("version", "?"))
        except Exception as e:
            logger.warning(
                "⚠️  Serveur injoignable : %s — le Login affichera "
                "un message d'erreur", e)
    else:
        logger.info("→ Mode %s — base locale", mode.upper())
        api_singleton.init_api(mode=mode)

    return mode


# ══════════════════════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════════════════════
def main() -> int:
    setup_logging()
    logger = logging.getLogger("main")

    # Politique HighDPI
    try:
        QtGui.QGuiApplication.setHighDpiScaleFactorRoundingPolicy(
            QtCore.Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    except Exception:
        pass

    # QApplication unique
    app = QtWidgets.QApplication.instance()
    if app is None:
        app = QtWidgets.QApplication(sys.argv)
    app.setApplicationName("NovaPharma")
    apply_light_theme(app)

    # Timer backup
    def _check_backup_timer():
        try:
            from Database import backup_engine
            backup_engine.check_and_run_auto_backup()
        except Exception:
            logger.exception("Erreur timer backup")

    backup_timer = QtCore.QTimer()
    backup_timer.timeout.connect(_check_backup_timer)
    backup_timer.start(3600 * 1000)
    app.backup_timer = backup_timer

    # ═══ 1. DB ═══
    try:
        db.get_conn()
        seed.run()
        from Database import migrations
        migrations.run_all()
        try:
            from Database import backup_engine
            created, path = backup_engine.check_and_run_auto_backup()
            if created:
                logger.info("Backup auto créée au démarrage : %s", path)
        except Exception:
            logger.exception("Erreur backup auto au démarrage")
    except Exception as e:
        logger.exception("Impossible d'initialiser la base")
        QtWidgets.QMessageBox.critical(
            None, "Erreur fatale",
            f"Impossible d'initialiser la base de données :\n{e}")
        return 1

    # ═══ 2. Wizard (1ère fois) ═══
    if db.get_config("first_time", True):
        logger.info("→ Ouverture du wizard d'inscription")
        if not run_wizard():
            logger.info("Wizard annulé par l'utilisateur")
            return 0
        logger.info("Wizard terminé avec succès")

    # ═══ 3. Détection du mode ═══
    mode = "autonome"
    try:
        mode = detect_and_init_mode()
    except Exception:
        logger.exception("Erreur détection mode serveur/client")

    # ═══ 4. Spawn serveur si mode=serveur ═══
    server_proc = None
    if mode == "serveur":
        try:
            server_proc = spawn_server_if_needed(mode)
        except Exception:
            logger.exception("Impossible de lancer le serveur")
            return 1

    # Cleanup serveur à la fermeture
    def _cleanup_server():
        if server_proc is not None and server_proc.poll() is None:
            logger.info("Arrêt du serveur (pid=%s)", server_proc.pid)
            try:
                server_proc.terminate()
                server_proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                server_proc.kill()
            except Exception:
                logger.exception("Erreur arrêt serveur")

    atexit.register(_cleanup_server)

    # ═══ 5. Vérification licence ═══
    if mode != "client":
        try:
            if not check_license_before_start():
                logger.info("Licence non valide — fermeture.")
                return 0
        except Exception:
            logger.exception("Erreur vérification licence")
            QtWidgets.QMessageBox.critical(
                None, "Erreur",
                "Impossible de vérifier la licence.")
            return 1
    else:
        logger.info(
            "Mode client : licence gérée par le serveur "
            "(pas de check local)")

    # ═══ 6. Boucle Login → MainWindow ═══
    from Login import LoginDialog
    from Setting_main_window import Setting_main_window

    app.main_window = None
    first_iteration = True

    while True:
        logger.info("→ Ouverture du login")
        login = LoginDialog()

        if login.exec() != QtWidgets.QDialog.Accepted:
            logger.info("Login annulé — fermeture de l'application")
            return 0

        user_id = getattr(login, "last_user_id", None)
        role = getattr(login, "last_role", None)
        identifiant = getattr(login, "last_identifiant", None)

        if not user_id:
            logger.error("Login validé sans user_id — arrêt")
            return 1

        logger.info("→ Login validé : %s (%s)", identifiant, role)

        # Splash (1ère itération)
        splash = None
        if first_iteration:
            try:
                from Loading_screen import LoadingScreen
                splash = LoadingScreen(
                    fullscreen=True,
                    title="Nova Pharma",
                    subtitle="Préparation de votre espace de travail…")
                splash.show()
                splash.set_step_count(6)
                QtWidgets.QApplication.processEvents()
            except Exception:
                logger.exception("Erreur création splash")
                splash = None

        # MainWindow
        try:
            window = Setting_main_window(
                user_id=user_id,
                role=role,
                identifiant=identifiant,
                splash=splash,
            )
            app.main_window = window
        except Exception as e:
            logger.exception("Erreur chargement MainWindow")
            if splash:
                try:
                    splash.close()
                except Exception:
                    pass
            QtWidgets.QMessageBox.critical(
                None, "Erreur au démarrage",
                f"Impossible de charger l'application :\n{e}")
            return 1

        app.should_logout = False

        def _on_logout():
            app.should_logout = True

        try:
            window.logout_requested.connect(_on_logout)
        except Exception:
            logger.exception("Impossible de connecter logout_requested")

        loop = QtCore.QEventLoop()

        def _on_window_closed():
            try:
                loop.quit()
            except Exception:
                pass

        try:
            window.window_closed.connect(_on_window_closed)
        except Exception:
            logger.exception("Impossible de connecter window_closed")

        window.showMaximized()

        if splash is not None:
            QtCore.QTimer.singleShot(400, splash.finish)

        logger.info("→ Entrée dans la boucle locale")
        loop.exec()

        if not getattr(app, "should_logout", False):
            logger.info("→ Fermeture normale de l'application")
            return 0

        logger.info("→ Déconnexion — retour au login")
        first_iteration = False

    return 0


if __name__ == "__main__":
    sys.exit(main())