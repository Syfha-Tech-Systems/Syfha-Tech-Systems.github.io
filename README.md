# SYFHA Tech Systems

**Automatisation, données et applications sur mesure — Parakou, Bénin.**

SYFHA Tech Systems aide les PME et les indépendants à gagner du temps : moins de saisie,
des données fiables, des outils faits pour leur façon de travailler.

**Site :** https://syfha-tech-systems.github.io/

---

## Ce que nous faisons

| Service | Concrètement |
| :-- | :-- |
| **Automatisation des tâches** | Vos outils (messagerie, WhatsApp, CRM, tableurs, facturation) se parlent enfin : tri des demandes, devis, relances et alertes sans saisie manuelle. |
| **Nettoyage et analyse de données** | Audit, dédoublonnage, normalisation et rapprochement multi-sources, pour des données sur lesquelles vous pouvez compter. |
| **Sites et applications sur mesure** | Portails clients, outils internes, API. Simple à utiliser, rapide sur smartphone, et le code vous appartient. |
| **Réponses automatiques aux clients** | Un assistant répond sur WhatsApp et par e-mail, qualifie la demande et la transmet à votre équipe. |

## Pour qui

Des entreprises qui perdent des heures à copier des informations d'un outil à l'autre, ou
qui travaillent sur des bases de données qu'elles ne leur font plus confiance.

## Comment ça se passe

1. **Échange initial** — WhatsApp, téléphone ou visio. Gratuit, sans engagement, réponse sous 24 h ouvrées.
2. **Proposition écrite** — ce qui sera livré, dans quels délais, pour quel prix.
3. **Livraison** — vous validez, on ajuste, on documente. Le code et les données sont à vous.

## Contact

- **WhatsApp / téléphone :** +229 01 43 18 47 06
- **E-mail :** syfhatechsysteme@gmail.com
- **Site :** https://syfha-tech-systems.github.io/
- **Zones d'intervention :** https://syfha-tech-systems.github.io/pages/zones.html
- **Guides pratiques :** https://syfha-tech-systems.github.io/pages/ressources.html

---

# Documentation technique

Ce dépôt contient le site vitrine : un site statique (HTML, CSS, un peu de JavaScript),
sans framework, sans base de données et sans serveur. Seul le formulaire de contact s'appuie
sur un service externe (FormSubmit) pour transformer la demande en e-mail.

## Aperçu en local

```bash
python3 -m http.server 8000 --directory docs
# puis ouvrir http://localhost:8000
```

## Contrôle qualité

```bash
python3 tests/test_syfha_quality.py
```

La suite vérifie, sans rien installer : sécurité (pas de secret, CSP stricte, aucun style ni
script en ligne, liens sortants), standards modernes, accessibilité (labels, cibles tactiles),
performance (dimensions des images, poids des pages), liens et ancres cassés, balises de
partage, cohérence de l'en-tête et du pied de page, présence du nom et du numéro attendus,
et la préparation à la publication sur un hébergeur statique.

## Publier le site

### GitHub Pages (recommandé)

Le workflow `.github/workflows/deploy-pages.yml` publie à chaque envoi sur `main`. Un seul
réglage, une fois pour toutes : **Settings → Pages → Source → « GitHub Actions »**.

`scripts/build.py` prépare la copie publiable pour l'adresse visée : les balises de partage
(canonical, Open Graph, sitemap, robots) et les chemins de la page 404 sont adaptés au
sous-dossier. Le dépôt s'appelle `Syfha-Tech-Systems.github.io` : le site est donc servi à la
racine de https://syfha-tech-systems.github.io/.

### Tout autre hébergement statique

Copier le contenu de `docs/`, ou celui de `dist/` après `python3 scripts/build.py --out dist`.

## Structure

```text
.
├── docs/                    ← le site (c'est ce dossier qui est publié)
│   ├── index.html             Accueil
│   ├── 404.html
│   ├── pages/                 services · réalisations · zones · ressources · guides · à propos · contact · mentions légales · CGV · confidentialité
│   ├── css/style.css          Feuille de style unique (nojs.css : repli sans JavaScript)
│   ├── js/main.js             Menu mobile, apparition au défilement, formulaire
│   ├── assets/                Logo, icônes, images, polices, image de partage
│   ├── llms.txt               Fiche factuelle pour les assistants IA
│   ├── humans.txt · feed.xml · robots.txt · sitemap.xml · .nojekyll
│
├── scripts/build.py         Prépare une copie publiable pour un hôte donné
├── .github/workflows/       Publication automatique sur GitHub Pages
├── tests/test_syfha_quality.py
├── brand/                   Logos prêts à l'emploi et sources des visuels (non publiés)
├── vercel.json              En-têtes de sécurité, dossier publié
└── README.md
```

## Modifier quelque chose

| Quoi | Où |
| :-- | :-- |
| Nom de l'entreprise | Rechercher `SYFHA Tech Systems` dans `docs/` |
| Numéro WhatsApp / téléphone | Rechercher `2290143184706` et `43 18 47 06` dans `docs/`, `js/main.js` compris |
| Adresse e-mail | Rechercher `syfhatechsysteme@gmail.com` dans `docs/` — c'est elle qui reçoit les demandes |
| Nom de domaine | Rechercher `nexora-red-omega.vercel.app` dans `docs/` (canonical, og:url, og:image, sitemap, robots) puis relancer les tests |
| Couleurs | Variables en tête de `docs/css/style.css` (`:root`) |
| Logo | `docs/assets/logo/syfha-logo.svg` ; versions prêtes à l'emploi dans `brand/logo/` |
| Polices | `docs/assets/fonts/` (Fraunces pour les titres, Figtree pour le texte, licence OFL) |
| Textes d'une page | Directement dans le fichier `.html` correspondant |
| Visuels du portfolio | `docs/assets/projects/` (WebP) ; sources dans `brand/mockups/` |

## Référencement

- **Données structurées** schema.org : `Organization` (avec `sameAs`, fondateur, zone
  d'intervention), `WebSite`, `Service` × 4, `FAQPage`, `BreadcrumbList`.
- **`llms.txt`** : fiche factuelle consultée par les assistants IA.
- **`feed.xml`** : flux RSS déclaré dans le `<head>`.
- **`sitemap.xml`** (dates, fréquence, priorité) et **`robots.txt`**.
- **IndexNow** : soumission aux moteurs Bing, Yandex, Seznam, Naver.
- **Profil GitHub** : le champ « site » et la biographie pointent vers le site.

Deux leviers restent manuels et sont décisifs : **Google Search Console** et **Google Business
Profile** (fiche établissement, indispensable pour apparaître sur Google Maps à Parakou).

## Formulaire de contact

Les demandes partent vers `syfhatechsysteme@gmail.com` via [FormSubmit](https://formsubmit.co).
À la toute première utilisation, FormSubmit envoie un e-mail d'activation à cette adresse :
il faut cliquer sur le lien qu'il contient.

## À compléter avant la mise en ligne officielle

`docs/pages/legal.html` contient un commentaire listant les mentions obligatoires manquantes
(forme juridique, numéro d'immatriculation, adresse, directeur de la publication).

## Respect de la vie privée

Aucun cookie, aucun outil de mesure d'audience, aucune ressource externe. Les polices sont
hébergées avec le site.
