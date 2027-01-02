#!/usr/bin/env python3
"""Contrôles propres à ce dépôt, en plus du linter d'add-ons.

Le Supervisor clone tout le dépôt sur chaque automate : il ne doit porter que des métadonnées.
Sans argument : contrôle la structure. Avec « --images » : liste « image version arch… » par add-on,
pour le contrôle du registre (outils/verifier-registre.sh). Avec « --dossiers » : liste JSON des add-ons.
"""
import json
import re
import sys
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parent.parent
# Seuls fichiers admis dans le dossier d'un add-on : des métadonnées, jamais de source ni de recette d'image.
ADMIS = {"config.yaml", "DOCS.md", "CHANGELOG.md", "README.md", "icon.png", "logo.png", "apparmor.txt"}
TRADUCTION = re.compile(r"^translations/[a-z]{2}(-[A-Z]{2})?\.yaml$")
VERSION = re.compile(r"^\d+\.\d+\.\d+$")
ARCHS = {"aarch64", "amd64"}


def addons():
    return sorted(p.parent for p in RACINE.glob("*/config.yaml"))


def controler():
    erreurs = []
    depot = yaml.safe_load((RACINE / "repository.yaml").read_text(encoding="utf-8"))
    for cle in ("name", "url", "maintainer"):
        if not depot.get(cle):
            erreurs.append(f"repository.yaml : clé « {cle} » absente")

    for dossier in addons():
        nom = dossier.name
        cfg = yaml.safe_load((dossier / "config.yaml").read_text(encoding="utf-8"))

        for fichier in sorted(p for p in dossier.rglob("*") if p.is_file()):
            rel = fichier.relative_to(dossier).as_posix()
            if rel not in ADMIS and not TRADUCTION.match(rel):
                erreurs.append(f"{nom}/{rel} : fichier non admis (ce dépôt ne porte que des métadonnées)")

        if cfg.get("slug") != nom:
            erreurs.append(f"{nom} : le slug « {cfg.get('slug')} » doit être le nom du dossier")
        version = str(cfg.get("version", ""))
        if not VERSION.match(version):
            erreurs.append(f"{nom} : version « {version} » attendue sous la forme X.Y.Z")
        image = cfg.get("image", "")
        if not image:
            erreurs.append(f"{nom} : clé « image » absente (pas de construction sur l'automate)")
        elif ":" in image.split("/")[-1]:
            erreurs.append(f"{nom} : « image » ne porte pas d'étiquette, le Supervisor ajoute la version")
        if not set(cfg.get("arch", [])) <= ARCHS or not cfg.get("arch"):
            erreurs.append(f"{nom} : arch doit être pris dans {sorted(ARCHS)}")
        # Une option facultative (« password? ») peut n'avoir aucune valeur par défaut : elle n'est alors que dans schema.
        options, schema = cfg.get("options") or {}, cfg.get("schema") or {}
        if not isinstance(options, dict) or not isinstance(schema, dict):
            erreurs.append(f"{nom} : options et schema doivent être des objets")
            options, schema = {}, {}
        for cle in sorted(set(options) - set(schema), key=str):
            erreurs.append(f"{nom} : option « {cle} » absente de schema")
        for cle in sorted(set(schema) - set(options), key=str):
            if not (isinstance(schema[cle], str) and schema[cle].endswith("?")):
                erreurs.append(f"{nom} : « {cle} » est obligatoire dans schema mais absente de options")

        for requis in ("DOCS.md", "CHANGELOG.md", "translations/fr.yaml", "translations/en.yaml"):
            if not (dossier / requis).is_file():
                erreurs.append(f"{nom}/{requis} : fichier requis absent")
        journal = dossier / "CHANGELOG.md"
        if journal.is_file() and f"## {version}\n" not in journal.read_text(encoding="utf-8"):
            erreurs.append(f"{nom}/CHANGELOG.md : pas de section « ## {version} »")
        for trad in dossier.glob("translations/*.yaml"):
            cles = set((yaml.safe_load(trad.read_text(encoding="utf-8")) or {}).get("configuration") or {})
            if cles != set(schema):
                erreurs.append(f"{nom}/translations/{trad.name} : clés différentes de celles de schema")

    for e in erreurs:
        print(f"ERREUR  {e}")
    print(f"{len(addons())} add-on(s) contrôlé(s), {len(erreurs)} erreur(s).")
    return 1 if erreurs else 0


def images():
    for dossier in addons():
        cfg = yaml.safe_load((dossier / "config.yaml").read_text(encoding="utf-8"))
        print(cfg["image"], cfg["version"], *cfg["arch"])
    return 0


if __name__ == "__main__":
    if "--dossiers" in sys.argv:
        print(json.dumps([d.name for d in addons()]))
        sys.exit(0)
    sys.exit(images() if "--images" in sys.argv else controler())
