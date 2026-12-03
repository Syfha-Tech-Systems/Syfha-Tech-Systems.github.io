#!/usr/bin/env python3
"""
Prépare le site pour un hébergeur donné.

Le code source (dossier ``docs/``) est écrit pour être servi à la racine d'un
domaine, avec l'adresse de production en dur dans les balises de partage.
Cette commande produit une copie prête à publier ailleurs (GitHub Pages,
domaine personnalisé, autre hébergeur) en adaptant deux choses :

  * les URL absolues (canonical, Open Graph, Twitter, sitemap, robots) ;
  * les chemins absolus de la page 404 (feuille de style, script, liens),
    qui doivent être préfixés par le sous-dossier du site.

Usage :
    python3 scripts/build.py                                     # tout est détecté
    python3 scripts/build.py --site https://vous.github.io/depot --base /depot
    python3 scripts/build.py --out dist --quiet

Détection automatique, dans cet ordre :
  1. arguments ``--site`` et ``--base`` ;
  2. variables d'environnement ``SITE_URL`` et ``BASE_PATH`` ;
  3. GitHub Actions (variables ``GITHUB_REPOSITORY`` / ``GITHUB_ACTOR``) ;
  4. Vercel (variables ``VERCEL`` / ``VERCEL_PROJECT_PRODUCTION_URL``) ;
  5. sinon, l'adresse de production inscrite dans les pages.

Le site lui-même reste 100 % statique : aucun serveur n'est nécessaire pour
le consulter, seul le formulaire de contact appelle le service externe
FormSubmit.
"""

import argparse
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "docs"

# Adresse de production actuelle, écrite dans le code source.
PROD = "https://nexora-red-omega.vercel.app"


def detect_site_and_base():
    """Retourne (site_url, base_path) pour l'environnement courant."""
    site = os.environ.get("SITE_URL", "").strip()
    base = os.environ.get("BASE_PATH", "")

    repo = os.environ.get("GITHUB_REPOSITORY", "").strip()
    if repo and not site:
        owner, _, name = repo.partition("/")
        if name.lower().endswith(".github.io"):
            # site personnel : servi à la racine du domaine, toujours en minuscules
            site = f"https://{name.lower()}"
            base = ""
        else:
            actor = os.environ.get("GITHUB_ACTOR", owner)
            site = f"https://{actor.lower()}.github.io/{name}"
            base = f"/{name}"

    if os.environ.get("VERCEL") and not site:
        host = os.environ.get("VERCEL_PROJECT_PRODUCTION_URL") or os.environ.get("VERCEL_URL")
        if host:
            site = f"https://{host}"
            base = ""

    return site or PROD, base.rstrip("/")


def main() -> int:
    ap = argparse.ArgumentParser(description="Prépare le site pour un hébergeur donné.")
    ap.add_argument("--site", help="adresse publique finale, ex. https://vous.github.io/depot")
    ap.add_argument("--base", default=None, help="sous-dossier du site, ex. /depot (vide si racine)")
    ap.add_argument("--out", default="dist", help="dossier de sortie (défaut : dist)")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    if not SOURCE.is_dir():
        print(f"ERREUR : dossier source introuvable : {SOURCE}", file=sys.stderr)
        return 1

    site, auto_base = detect_site_and_base()
    if args.site:
        site = args.site.rstrip("/")
    base = auto_base if args.base is None else args.base.rstrip("/")

    out = (ROOT / args.out) if not os.path.isabs(args.out) else Path(args.out)
    if out.resolve() == SOURCE.resolve():
        print("ERREUR : le dossier de sortie ne peut pas être le dossier source.", file=sys.stderr)
        return 1
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(SOURCE, out)

    exts = {".html", ".xml", ".txt", ".json"}
    stats = {"url": 0, "chemin": 0}
    for path in sorted(out.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in exts:
            continue
        text = path.read_text(encoding="utf-8")
        orig = text

        if PROD in text:
            stats["url"] += text.count(PROD)
            text = text.replace(PROD, site)

        # La page 404 est servie quelle que soit l'URL demandée : ses chemins
        # absolus doivent partir du sous-dossier du site, pas du domaine.
        if path.name == "404.html" and base:
            text, n = re.subn(r'(href|src)="(/[^"])', rf'\1="{base}\2', text)
            stats["chemin"] += n

        if text != orig:
            path.write_text(text, encoding="utf-8")

    # GitHub Pages n'exécute pas Jekyll : le fichier vide le lui signale.
    (out / ".nojekyll").touch()

    # Contrôle : il ne doit rester aucune trace de l'environnement d'origine.
    leftovers = []
    for path in sorted(out.rglob("*")):
        if path.is_file() and path.suffix.lower() in exts:
            t = path.read_text(encoding="utf-8")
            if PROD in t:
                leftovers.append(str(path.relative_to(out)))
    if leftovers:
        print("ERREUR : adresses de l'environnement d'origine restantes : " + ", ".join(leftovers), file=sys.stderr)
        return 1

    if not args.quiet:
        print(f"site de production  : {PROD}")
        print(f"site de destination : {site}")
        print(f"sous-dossier        : {base or '(racine)'}")
        print(f"dossier généré      : {out.relative_to(ROOT) if out.is_relative_to(ROOT) else out}")
        print(f"URL remplacées      : {stats['url']}  |  chemins 404 ajustés : {stats['chemin']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
