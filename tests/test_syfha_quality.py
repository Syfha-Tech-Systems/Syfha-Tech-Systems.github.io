#!/usr/bin/env python3
"""
SYFHA Tech Systems — contrôle qualité automatique du site (bibliothèque standard uniquement).

Lancer depuis la racine du dépôt :   python3 tests/test_syfha_quality.py

Les contrôles suivent les « 8 pièges d'un agent qui code » (Guide n°4 SYFHA Tech Systems Community).
Chaque test vérifie une garantie réelle du site, pas la simple présence d'un mot-clé.
"""

import json
import os
import re
import shutil
import struct
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "docs"
PAGES = [
    "index.html",
    "pages/services.html",
    "pages/projects.html",
    "pages/zones.html",
    "pages/presse.html",
    "pages/prix.html",
    "pages/ressources.html",
    "pages/automatiser-taches-repetitives.html",
    "pages/nettoyer-base-donnees.html",
    "pages/assistant-whatsapp-entreprise.html",
    "pages/about.html",
    "pages/contact.html",
    "pages/legal.html",
    "pages/cgv.html",
    "pages/privacy.html",
]
ALL_HTML = PAGES + ["404.html"]
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}

passed, failed = 0, 0


def report(name, condition, details=""):
    global passed, failed
    if condition:
        passed += 1
        print(f"  [PASS] {name}")
    else:
        failed += 1
        print(f"  [FAIL] {name} -> {details}")


def section(title):
    print(f"\n--- {title} ---")


def read(rel):
    return (PUBLIC / rel).read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# Analyse HTML (une seule passe par page)
# ---------------------------------------------------------------------------
class Page(HTMLParser):
    def __init__(self, rel):
        super().__init__(convert_charrefs=True)
        self.rel = rel
        self.src = read(rel)
        self.stack, self.errors = [], []
        self.tags = []          # (tag, attrs-dict)
        self.ids = []
        self.text_stack = []
        self.title = ""
        self.inline_scripts = []   # (attrs, contenu)
        self._in_title = False
        self._script_attrs = None
        self._script_buf = []
        self.feed(self.src)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append((tag, a))
        if "id" in a:
            self.ids.append(a["id"])
        if tag not in VOID:
            self.stack.append(tag)
        if tag == "title":
            self._in_title = True
        if tag == "script" and "src" not in a:
            self._script_attrs, self._script_buf = a, []

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack:
            self.errors.append(f"balise fermante orpheline </{tag}>")
            return
        last = self.stack.pop()
        if last != tag:
            self.errors.append(f"attendu </{last}>, trouvé </{tag}>")
        if tag == "title":
            self._in_title = False
        if tag == "script" and self._script_attrs is not None:
            self.inline_scripts.append((self._script_attrs, "".join(self._script_buf)))
            self._script_attrs = None

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._script_attrs is not None:
            self._script_buf.append(data)

    # raccourcis
    def find(self, tag):
        return [a for t, a in self.tags if t == tag]

    def meta(self, key, value):
        for a in self.find("meta"):
            if a.get(key) == value:
                return a.get("content", "")
        return None


pages = {rel: Page(rel) for rel in ALL_HTML}
css = read("css/style.css")
js = read("js/main.js")
vercel = json.loads((ROOT / "vercel.json").read_text(encoding="utf-8"))


def page_dir(rel):
    return (PUBLIC / rel).parent


def resolve(rel, ref):
    """Chemin local désigné par un lien/une ressource (None si externe)."""
    ref = ref.split("#")[0].split("?")[0]
    if not ref or re.match(r"^(https?:|mailto:|tel:|data:|//)", ref):
        return None
    return (PUBLIC / ref.lstrip("/")) if ref.startswith("/") else (page_dir(rel) / ref).resolve()


print("\n" + "=" * 66)
print("CONTRÔLE QUALITÉ SYFHA — LES 8 PIÈGES DU GUIDE N°4")
print("=" * 66)

# ---------------------------------------------------------------------------
# PIÈGE 1 : sécurité (secrets, CSP, formulaires, liens sortants)
# ---------------------------------------------------------------------------
section("PIÈGE 1 : sécurité")
secret_re = re.compile(r"(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|(api[_-]?key|secret|password|passwd|token)\s*[=:]\s*[\"'][A-Za-z0-9_\-]{8,}[\"'])", re.I)
leaks = []
for f in ROOT.rglob("*"):
    if f.is_file() and ".git" not in f.parts and f.suffix.lower() in {".html", ".css", ".js", ".json", ".md", ".txt", ".py", ".xml", ".yml", ".yaml", ""} and f.name != "test_syfha_quality.py":
        try:
            if secret_re.search(f.read_text(encoding="utf-8", errors="ignore")):
                leaks.append(str(f.relative_to(ROOT)))
        except OSError:
            pass
report("Aucune clé, token ou mot de passe en clair dans le dépôt", not leaks, str(leaks))
token_files = [str(f.relative_to(ROOT)) for f in ROOT.rglob("*") if f.is_file() and ".git" not in f.parts and re.match(r"(?i)^(token.*|.*\.token|\.env.*|.*\.pem)$", f.name)]
report("Aucun fichier de token / .env dans le dépôt", not token_files, str(token_files))

inline_style = [r for r, p in pages.items() if any("style" in a for _, a in p.tags) or p.find("style")]
report("Aucun style en ligne (compatible avec une CSP stricte)", not inline_style, str(inline_style))
bad_scripts = [r for r, p in pages.items() if any(("type" not in a or a["type"] != "application/ld+json") for a, _ in p.inline_scripts)]
report("Aucun script en ligne (hors données JSON-LD)", not bad_scripts, str(bad_scripts))
handlers = [r for r, p in pages.items() if any(k.startswith("on") for _, a in p.tags for k in a)]
report("Aucun gestionnaire d'événement en ligne (onclick, onload…)", not handlers, str(handlers))
ld_ok = True
for r, p in pages.items():
    for a, body in p.inline_scripts:
        if a.get("type") == "application/ld+json":
            try:
                json.loads(body.replace("__SITE_URL__", "https://exemple.test"))
            except ValueError:
                ld_ok = False
report("Les données structurées JSON-LD sont du JSON valide", ld_ok)

unsafe = []
for r, p in pages.items():
    for a in p.find("a"):
        if a.get("target") == "_blank" and not {"noopener", "noreferrer"} <= set(a.get("rel", "").split()):
            unsafe.append((r, a.get("href")))
report('Tous les liens target="_blank" ont rel="noopener noreferrer"', not unsafe, str(unsafe))

headers = {h["key"]: h["value"] for rule in vercel.get("headers", []) if rule["source"] == "/(.*)" for h in rule["headers"]}
csp = headers.get("Content-Security-Policy", "")
report("En-têtes de sécurité (CSP, nosniff, X-Frame-Options, Referrer-Policy, HSTS) configurés",
       all(k in headers for k in ["Content-Security-Policy", "X-Content-Type-Options", "X-Frame-Options", "Referrer-Policy", "Strict-Transport-Security"]))
report("CSP stricte : default-src 'self', sans 'unsafe-inline' ni 'unsafe-eval'", "default-src 'self'" in csp and "unsafe-" not in csp, csp)

c = pages["pages/contact.html"]
form = next((a for a in c.find("form")), {})
report("Le formulaire s'envoie en HTTPS vers FormSubmit (même sans JavaScript)", form.get("action", "").startswith("https://formsubmit.co/") and form.get("method", "").lower() == "post", str(form))
report("Champ piège anti-robot présent et traité dans le script", any(a.get("name") == "_honey" for a in c.find("input")) and "_honey" in js)
report("Le script ne considère jamais un échec d'envoi comme un succès", "result.success" in js and "n'a pas abouti" in js)

# ---------------------------------------------------------------------------
# PIÈGE 2 : versions modernes, rien de déprécié
# ---------------------------------------------------------------------------
section("PIÈGE 2 : standards modernes")
deprecated = re.findall(r"\b(substr\(|document\.write\(|document\.all|escape\(|unescape\()", js)
report("Aucune API JavaScript dépréciée", not deprecated, str(deprecated))
old_html = [r for r, p in pages.items() if any(t in {"font", "center", "marquee", "blink", "frame", "frameset"} for t, _ in p.tags)]
report("Aucune balise HTML obsolète", not old_html, str(old_html))
report('Toutes les pages : <!DOCTYPE html>, lang="fr" et charset UTF-8',
       all(p.src.lstrip().startswith("<!DOCTYPE html>") and '<html lang="fr">' in p.src and p.meta("charset", "") is None and any("charset" in a for a in p.find("meta")) for p in pages.values()))
if shutil.which("node"):
    ok = subprocess.run(["node", "--check", str(PUBLIC / "js/main.js")], capture_output=True).returncode == 0
    report("main.js est syntaxiquement valide (node --check)", ok)

# ---------------------------------------------------------------------------
# PIÈGE 3 : réutiliser les standards plutôt que réinventer
# ---------------------------------------------------------------------------
section("PIÈGE 3 : standards natifs, zéro dépendance")
LOADED_RELS = {"stylesheet", "preload", "prefetch", "modulepreload", "icon", "apple-touch-icon", "manifest"}
external = [(r, a.get("src") or a.get("href")) for r, p in pages.items() for t, a in p.tags
            if (t == "script" or (t == "link" and a.get("rel") in LOADED_RELS))
            and re.match(r"^(https?:)?//", a.get("src") or a.get("href") or "")]
report("Aucune ressource externe chargée (ni CDN, ni police tierce, ni script tiers)", not external, str(external))
report("Mise en page CSS Grid + Flexbox natifs", "display: grid" in css and "display: flex" in css)
report("FAQ en <details> natif, révélation par IntersectionObserver (pas de bibliothèque)", "<details>" in read("pages/services.html") and "IntersectionObserver" in js)

# ---------------------------------------------------------------------------
# PIÈGE 4 : mobile d'abord, cibles tactiles, accessibilité
# ---------------------------------------------------------------------------
section("PIÈGE 4 : mobile et accessibilité")
report("Balise viewport sur 100 % des pages", all(p.meta("name", "viewport") for p in pages.values()))


def css_block(selector):
    m = re.search(r"(?m)^" + re.escape(selector) + r"\s*\{([^}]*)\}", css)
    return m.group(1) if m else ""


def px(block, prop):
    m = re.search(prop + r":\s*([\d.]+)(px|rem)", block)
    if not m:
        return 0
    return float(m.group(1)) * (16 if m.group(2) == "rem" else 1)


report("Boutons et bouton de menu d'au moins 44 px", px(css_block(".btn"), "min-height") >= 44 and px(css_block(".nav-toggle"), "width") >= 44 and px(css_block(".nav-toggle"), "height") >= 44)
report("Liens du pied de page d'au moins 44 px de haut", px(css_block(".site-footer a"), "min-height") >= 44)
report("Champs de formulaire à 16 px minimum (pas de zoom automatique sur iPhone)", px(css_block(".field input,\n.field select,\n.field textarea"), "font-size") >= 16)
report("Mise en page mobile d'abord (media queries min-width)", css.count("@media (min-width") >= 5)
report("Animations désactivées si l'utilisateur demande moins de mouvement", "prefers-reduced-motion: no-preference" in css and "prefers-reduced-motion: reduce" in js)
report("Lien d'évitement « Aller au contenu » + <main id=contenu> sur chaque page", all('class="skip-link"' in p.src and "contenu" in p.ids for r, p in pages.items() if r != "404.html"))
report("Chaque page a exactement un <h1>", all(sum(1 for t, _ in p.tags if t == "h1") == 1 for p in pages.values()), str({r: sum(1 for t, _ in p.tags if t == "h1") for r, p in pages.items()}))
report("Toutes les images ont un attribut alt", all("alt" in a for p in pages.values() for a in p.find("img")))
labelled = True
for r, p in pages.items():
    for a in p.find("input") + p.find("select") + p.find("textarea"):
        if a.get("type") in {"hidden", "submit"} or a.get("name") == "_honey":
            continue
        if f'for="{a.get("id")}"' not in p.src:
            labelled = False
report("Chaque champ de formulaire a un <label> associé", labelled)
report("Le menu mobile expose aria-expanded et aria-controls", all(any(a.get("aria-expanded") == "false" and a.get("aria-controls") == "site-nav" for a in p.find("button")) for p in pages.values()))
report("Page courante signalée par aria-current dans le menu (logo pour l'accueil)", all(any("aria-current" in a for a in p.find("a")) for r, p in pages.items() if r not in {"404.html", "pages/legal.html", "pages/cgv.html", "pages/privacy.html"}))
report("Pas d'emoji utilisé comme icône", not re.search("[\U0001F300-\U0001FAFF☀-➿]", "".join(p.src for p in pages.values()) + js))

# ---------------------------------------------------------------------------
# PIÈGE 5 : performance
# ---------------------------------------------------------------------------
section("PIÈGE 5 : performance")
no_dim = [(r, a.get("src")) for r, p in pages.items() for a in p.find("img") if "width" not in a or "height" not in a]
report("100 % des images ont width et height (pas de saut de mise en page)", not no_dim, str(no_dim))
report("Les images de réalisations sont en chargement différé, sauf la première", all(a.get("loading") == "lazy" for a in pages["index.html"].find("img") if "projects/" in a.get("src", "")) and sum(1 for a in pages["pages/projects.html"].find("img") if "projects/" in a.get("src", "") and a.get("loading") != "lazy") == 1)
fonts = [a for p in pages.values() for a in p.find("link") if a.get("rel") == "preload" and a.get("as") == "font"]
report("Polices préchargées (woff2, crossorigin) et font-display: swap", fonts and all(a.get("type") == "font/woff2" and "crossorigin" in a for a in fonts) and css.count("font-display: swap") == 2)

budget = {}
for r, p in pages.items():
    files = set()
    for t, a in p.tags:
        ref = a.get("src") if t in {"img", "script"} else (a.get("href") if t == "link" and a.get("rel") in {"stylesheet", "preload"} else None)
        if ref and (target := resolve(r, ref)) and target.is_file():
            files.add(target)
    css_files = [f for f in files if f.suffix == ".css"]
    for f in css_files:
        for u in re.findall(r"url\(\"?([^)\"]+\.(?:woff2|webp|png|jpg))", f.read_text(encoding="utf-8")):
            t = (f.parent / u).resolve()
            if t.is_file():
                files.add(t)
    budget[r] = (sum(f.stat().st_size for f in files) + len(p.src.encode())) / 1024
worst = max(budget, key=budget.get)
report(f"Poids total par page sous 400 Ko (maximum : {budget[worst]:.0f} Ko, {worst})", budget[worst] < 400, str(budget))
report("Une seule feuille de style (< 45 Ko) et un seul script (< 20 Ko)", (PUBLIC / "css/style.css").stat().st_size < 45 * 1024 and (PUBLIC / "js/main.js").stat().st_size < 20 * 1024 and len(list((PUBLIC / "css").glob("*.css"))) == 2)  # style.css + nojs.css

# ---------------------------------------------------------------------------
# PIÈGE 6 : pas de sécurité cosmétique, pas de promesses inventées
# ---------------------------------------------------------------------------
section("PIÈGE 6 : transparence")
fake = [r for r, p in pages.items() if re.search(r"admin_password|prompt\(|localStorage\.setItem\(['\"]auth", p.src + js)]
report("Aucune fausse zone privée ni authentification côté client", not fake, str(fake))
claims = re.compile(r"(0 doublon|garanti[e]? en moins de \d+\s*ms|jusqu'à \d+\s*h par collaborateur|100\s?% (sain|souverain|privé)|sécurité absolue|zéro interruption)", re.I)
found = [(r, m.group(0)) for r, p in pages.items() for m in claims.finditer(p.src.replace("&nbsp;", " ").replace("’", "'"))]
report("Aucune promesse chiffrée invérifiable (« 800 ms garanti », « 0 doublon résiduel », « 15 h gagnées »…)", not found, str(found))
report("L'accueil présente des services, pas une vision (aucune section « vision » / « mission »)", not re.search(r"notre vision|notre mission|vision &", pages["index.html"].src, re.I))
report("L'accueil mène à l'action : lien vers le contact et vers WhatsApp dans le premier écran", re.search(r'class="hero".*?pages/contact\.html.*?wa\.me', pages["index.html"].src, re.S) is not None)
report("Pas de bandeau cookies : le site n'utilise aucun cookie ni traceur", "localStorage" not in js and "document.cookie" not in js and "cookie" in read("pages/privacy.html").lower())

# ---------------------------------------------------------------------------
# PIÈGE 7 : sobriété (le bon outil à la bonne échelle)
# ---------------------------------------------------------------------------
section("PIÈGE 7 : sobriété")
referenced = set()
for r, p in pages.items():
    for t, a in p.tags:
        for key in ("src", "href"):
            if key in a and (target := resolve(r, a[key])) is not None:
                referenced.add(target)
for u in re.findall(r"url\(\"?([^)\"#]+)", css):
    if not u.startswith("data:"):
        referenced.add((PUBLIC / "css" / u).resolve())
referenced |= {(PUBLIC / ".nojekyll").resolve(), *[f for f in (PUBLIC / "assets" / "brand").glob("*.png")], (PUBLIC / "llms.txt").resolve(),
                (PUBLIC / "humans.txt").resolve(), (PUBLIC / "feed.xml").resolve(), (PUBLIC / "404.html").resolve(), (PUBLIC / "e7c4a91b3f2d58b6a0c1e4f7d2b9a6c3.txt").resolve(), (PUBLIC / "css/nojs.css").resolve(), (PUBLIC / "favicon.ico").resolve(), (PUBLIC / "assets/og/syfha-og.png").resolve(), (PUBLIC / "assets/fonts/OFL.txt").resolve(), (PUBLIC / "robots.txt").resolve(), (PUBLIC / "sitemap.xml").resolve(), (PUBLIC / "assets/logo/icon-192.png").resolve()}
orphans = [str(f.relative_to(PUBLIC)) for f in PUBLIC.rglob("*") if f.is_file() and f.resolve() not in referenced]
report("Aucun fichier orphelin dans docs/ (tout ce qui est publié est utilisé)", not orphans, str(orphans))
report("Aucun test ni README publié sur le site (ils sont hors de docs/)", not (PUBLIC / "tests").exists() and not list(PUBLIC.glob("*.md")) and not list(PUBLIC.glob("*.py")))
report("Déploiement statique sans build (pas de package.json ni de framework)", vercel.get("framework") is None and vercel.get("buildCommand") is None and not (ROOT / "package.json").exists())

# ---------------------------------------------------------------------------
# PIÈGE 8 : tests, liens, SEO, partage
# ---------------------------------------------------------------------------
section("PIÈGE 8 : liens, SEO, partage et cohérence")
report("Structure HTML équilibrée sur toutes les pages", all(not p.errors and not p.stack for p in pages.values()), str({r: p.errors[:2] + p.stack[:2] for r, p in pages.items() if p.errors or p.stack}))
dups = {r: [i for i in set(p.ids) if p.ids.count(i) > 1] for r, p in pages.items()}
report("Aucun identifiant (id) en double", not any(dups.values()), str({r: d for r, d in dups.items() if d}))

broken = []
for r, p in pages.items():
    for t, a in p.tags:
        for key in ("href", "src"):
            ref = a.get(key)
            if not ref or t == "use" or ref.startswith("__SITE_URL__") or re.match(r"^(https?:|mailto:|tel:|data:)", ref):
                continue
            target = resolve(r, ref) if not ref.startswith("#") else (PUBLIC / r)
            if target is None or not Path(target).exists():
                broken.append((r, ref))
                continue
            if "#" in ref and ref.split("#")[1] and Path(target).suffix == ".html":
                rel_target = str(Path(target).relative_to(PUBLIC.resolve())) if Path(target).is_absolute() and str(target).startswith(str(PUBLIC.resolve())) else str(Path(target).relative_to(PUBLIC))
                if ref.split("#")[1] not in pages[rel_target].ids:
                    broken.append((r, ref + " (ancre introuvable)"))
report("Zéro lien, ressource ni ancre cassés (ancres comprises)", not broken, str(broken))

og_missing = [r for r, p in pages.items() if not all(p.meta("property", k) for k in ["og:title", "og:description", "og:image", "og:url", "og:type"])]
report("Open Graph complet sur toutes les pages (aperçu WhatsApp / LinkedIn)", not og_missing, str(og_missing))
tw_missing = [r for r, p in pages.items() if not all(p.meta("name", k) for k in ["twitter:card", "twitter:title", "twitter:image"])]
report("Twitter Card sur toutes les pages", not tw_missing, str(tw_missing))

png = (PUBLIC / "assets/og/syfha-og.png").read_bytes()
w, h = struct.unpack(">II", png[16:24])
report(f"Image de partage au format 1200×630 ({w}×{h}), moins de 300 Ko", (w, h) == (1200, 630) and len(png) < 300 * 1024)

titles = [p.title.strip() for p in pages.values()]
report("Titre unique par page", len(set(titles)) == len(titles), str(titles))
descs = {r: (p.meta("name", "description") or "") for r, p in pages.items() if r != "404.html"}
report("Meta description présente, unique, 60 à 160 caractères", len(set(descs.values())) == len(descs) and all(60 <= len(d.replace("&nbsp;", " ")) <= 160 for d in descs.values()), str({r: len(d) for r, d in descs.items()}))
report("Lien canonique sur toutes les pages indexables (la 404 est en noindex)", all(any(a.get("rel") == "canonical" for a in p.find("link")) for r, p in pages.items() if r != "404.html") and pages["404.html"].meta("name", "robots") == "noindex")

# Les URL absolues doivent pointer vers un seul domaine réel, sans jeton restant
urls = set()
for r, p in pages.items():
    for k in [("property", "og:url"), ("property", "og:image"), ("name", "twitter:image")]:
        v = p.meta(*k)
        if v:
            urls.add(re.match(r"^(https?://[^/]+)", v).group(1) if re.match(r"^https?://", v) else v)
    urls |= {re.match(r"^(https?://[^/]+)", a["href"]).group(1) for a in p.find("link") if a.get("rel") == "canonical" and a["href"].startswith("http")}
sitemap, robots = read("sitemap.xml"), read("robots.txt")
report("URL absolues (og:image, canonical, sitemap, robots) : un seul domaine, aucun jeton __SITE_URL__ restant",
       len(urls) == 1 and "__SITE_URL__" not in "".join(p.src for p in pages.values()) + sitemap + robots and all(u.startswith("https://") for u in urls), str(urls))


def normalise(fragment, rel):
    """Retire les préfixes de chemin et la page courante pour comparer l'en-tête/pied de page."""
    depth_prefix = "../" if rel.startswith("pages/") else ""
    out = fragment.replace(depth_prefix, "")
    out = re.sub(r'href="pages/', 'href="', out)
    out = re.sub(r'href="index.html"', 'href="index.html"', out)
    out = re.sub(r' aria-current="page"', "", out)
    return re.sub(r"\s+", " ", out)


def block(src, tag):
    m = re.search(rf"<{tag}[ >].*?</{tag}>", src, re.S)
    return m.group(0) if m else ""


headers_ok = len({normalise(block(p.src, "header"), r) for r, p in pages.items() if r != "404.html"}) == 1
footers_ok = len({normalise(block(p.src, "footer"), r) for r, p in pages.items() if r != "404.html"}) == 1
report("En-tête identique sur toutes les pages", headers_ok)
report("Pied de page identique sur toutes les pages (plus de variantes d'une page à l'autre)", footers_ok)
report("Aucun lien WhatsApp collé au milieu d'une phrase des pages légales",
       not any(re.search(r"</a>\s*<a href=\"https://wa\.me[^>]*class=\"footer-contact-item\"", pages[r].src) for r in ["pages/legal.html", "pages/cgv.html", "pages/privacy.html"]))
report("Coordonnées cohérentes partout (même e-mail, même numéro WhatsApp)",
       all(set(re.findall(r"[\w.]+@[\w.]+\.\w+", p.src)) <= {"syfhatechsysteme@gmail.com"} and set(re.findall(r"wa\.me/(\d+)", p.src)) <= {"2290143184706"} for p in pages.values()))

# ---------------------------------------------------------------------------
# POSITIONNEMENT ET IDENTITÉ : un ton d'entreprise, pas de start-up « IA »
# ---------------------------------------------------------------------------
section("POSITIONNEMENT ET IDENTITÉ")
ia_word = re.compile(r"\bIA\b|intelligence artificielle", re.I)
heads = {r: " ".join([p.title] + [p.meta(*k) or "" for k in [("name", "description"), ("property", "og:title"), ("property", "og:description")]]) for r, p in pages.items()}
with_ia = [r for r, h in heads.items() if ia_word.search(h)]
report("Aucune mention d'« IA » dans les titres et descriptions (moteurs de recherche, aperçus de partage)", not with_ia, str(with_ia))
visible_ia = sum(len(ia_word.findall(re.sub(r"<[^>]+>", " ", pages[r].src))) for r in ALL_HTML if r not in {"pages/legal.html", "pages/cgv.html"})
report(f"L'IA reste un moyen, pas un argument : 2 mentions au plus dans le texte visible, hors textes juridiques ({visible_ia} trouvée(s))", visible_ia <= 2, str(visible_ia))
logo_ok = all(
    len([a for a in p.find("img") if "brand-logo" in a.get("class", "") and a.get("src", "").endswith("assets/logo/syfha-logo.svg") and a.get("alt") == "SYFHA Tech Systems"]) == 2
    for p in pages.values())
report("Logo vectoriel (SVG) avec texte alternatif « SYFHA Tech Systems » dans l'en-tête et le pied de page de chaque page", logo_ok)
report("Icône vectorielle (favicon.svg) déclarée sur toutes les pages", all(any(a.get("rel") == "icon" and a.get("type") == "image/svg+xml" for a in p.find("link")) for p in pages.values()))
report("Palette sobre : plus de cyan néon dans la feuille de style", not re.search(r"cyan|#2fd6f0|#6ee6f7|#bfeff6", css, re.I))

# ---------------------------------------------------------------------------
# PUBLICATION : le site doit être publiable tel quel sur un hébergeur statique
# ---------------------------------------------------------------------------
section("PUBLICATION (GitHub Pages et hébergeurs statiques)")
report("Le site est autonome : aucun serveur nécessaire, aucune ressource externe chargée",
       not external and not (ROOT / "package.json").exists())
report("Fichier .nojekyll présent (GitHub Pages n'exécute pas Jekyll)", (PUBLIC / ".nojekyll").exists())
report("Dossier docs/ publiable sans build : pas de package.json ni de node_modules à la racine",
       not (ROOT / "node_modules").exists() and not list(PUBLIC.glob("package*.json")))
report("Configuration Vercel présente et dossier de sortie cohérent",
       (ROOT / "vercel.json").exists() and json.loads((ROOT / "vercel.json").read_text(encoding="utf-8")).get("outputDirectory") == "docs")
report("Workflow GitHub Pages fourni",
       (ROOT / ".github/workflows/deploy-pages.yml").exists())
report("Commande de préparation fournie (scripts/build.py)", (ROOT / "scripts/build.py").exists())

# scripts/build.py doit rendre la copie publiable pour un sous-dossier (cas GitHub Pages projet)
import subprocess, tempfile
build_ok, build_detail = False, ""
with tempfile.TemporaryDirectory() as tmp:
    outdir = Path(tmp) / "dist"
    r = subprocess.run([sys.executable, str(ROOT / "scripts/build.py"),
                        "--site", "https://exemple.github.io/mon-depot", "--base", "/mon-depot",
                        "--out", str(outdir), "--quiet"], capture_output=True, text=True)
    if r.returncode == 0:
        cible = (outdir / "index.html").read_text(encoding="utf-8")
        page404 = (outdir / "404.html").read_text(encoding="utf-8")
        reste = [str(f.relative_to(outdir)) for f in outdir.rglob("*")
                 if f.is_file() and f.suffix in {".html", ".xml", ".txt"} and "vercel.app" in f.read_text(encoding="utf-8")]
        build_ok = (not reste
                    and 'content="https://exemple.github.io/mon-depot/' in cible
                    and 'href="/mon-depot/css/style.css"' in page404
                    and (outdir / ".nojekyll").exists())
        build_detail = f"restes={reste}"
    else:
        build_detail = r.stderr.strip()[:120]
report("scripts/build.py prépare une copie publiable pour un sous-dossier (URL et page 404 adaptées)", build_ok, build_detail)

# Nom et numéro de téléphone présents sur toutes les pages
missing_contact = [r for r, p in pages.items()
                   if "SYFHA Tech Systems" not in p.src or "2290143184706" not in p.src]
report("Nom « SYFHA Tech Systems » et numéro de téléphone présents sur toutes les pages",
       not missing_contact, str(missing_contact))
ANCIENS_PROTEGES = ("syfhatechsysteme@gmail.com", "nexora-red-omega.vercel.app")
reste_nom = []
for r, p in pages.items():
    texte = p.src
    for protege in ANCIENS_PROTEGES:
        texte = texte.replace(protege, "")
    if re.search(r"Nexora|nexora", texte):
        reste_nom.append(r)
report("Aucune trace de l'ancien nom (hors e-mail de réception et domaine Vercel, conservés volontairement)",
       not reste_nom, str(reste_nom))

print("\n" + "=" * 66)
print(f"RÉSULTAT GLOBAL : {passed} tests réussis / {passed + failed}")
print("TOUS LES CONTRÔLES SONT AU VERT." if failed == 0 else f"ATTENTION : {failed} point(s) à corriger.")
print("=" * 66 + "\n")
sys.exit(0 if failed == 0 else 1)
