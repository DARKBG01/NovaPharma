#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
migrate_machine_id.py — Nettoie les anciens fichiers après migration.
=======================================================================
À exécuter UNE SEULE FOIS après application du nouveau machine_id.py.
"""

import os
import platform


def get_paths():
    paths = []

    # Trial + license + machine_id
    if platform.system() == "Windows":
        bases = [
            os.environ.get("APPDATA", ""),
            os.environ.get("LOCALAPPDATA", ""),
        ]
    elif platform.system() == "Darwin":
        bases = [
            os.path.expanduser("~/Library/Application Support"),
            os.path.expanduser("~/Library/Preferences"),
        ]
    else:
        bases = [
            os.path.expanduser("~/.config"),
            os.path.expanduser("~/.local/share"),
            os.path.expanduser("~/.cache"),
            os.path.expanduser("~/.local/state"),
        ]

    for base in bases:
        if not base:
            continue
        folder = os.path.join(base, "NovaPharma")
        for name in (".sys_cache.dat", ".cache_np", ".license.dat",
                     ".machine_id"):
            paths.append(os.path.join(folder, name))

    return paths


def main():
    print("🧹 Nettoyage des anciens fichiers Nova Pharma...\n")

    deleted = 0
    for path in get_paths():
        if os.path.exists(path):
            try:
                os.remove(path)
                print(f"  ✅ Supprimé : {path}")
                deleted += 1
            except Exception as e:
                print(f"  ❌ Impossible : {path} — {e}")

    if deleted == 0:
        print("  ℹ️  Aucun fichier à supprimer.")
    else:
        print(f"\n✅ {deleted} fichier(s) supprimé(s).")

    print("\n📌 Prochaine étape :")
    print("  1. Lancer python Main.py (nouveau machine_id généré)")
    print("  2. Récupérer le nouveau Machine ID")
    print("  3. Générer une nouvelle licence dans NovaPharma Dev")
    print("  4. Activer la licence")
    print("\n⚠️  Les anciennes licences sont INVALIDES (machine_id changé).")


if __name__ == "__main__":
    main()