# SYFHA Tech Systems — site vitrine

Site statique (HTML, CSS, un peu de JavaScript), sans framework, sans base de données
et sans serveur : les pages publiées dans `docs/` fonctionnent telles quelles sur
n'importe quel hébergeur statique (GitHub Pages, Vercel, un simple dossier).

Seul le formulaire de contact s'appuie sur un service externe (FormSubmit) pour
transformer la demande en e-mail. Tout le reste est autonome.

## Aperçu en local

```bash
python3 -m http.server 8000 --directory docs
# puis ouvrir http://localhost:8000
```

## Contrôle qualité

```bash
python3 tests/test_syfha_quality.py
```

La suite vérifie, sans rien installer : sécurité (pas de secret, CSP stricte, aucun style
ni script en ligne, liens sortants), standards modernes, accessibilité (labels, cibles
tactiles), performance (dimensions des images, poids des pages), liens et ancres cassés,
balises de partage, cohérence de l'en-tête et du pied de page, et la présence du nom et
du numéro de téléphone attendus.

## Publier le site

### 1. GitHub Pages (recommandé)

Le dépôt contient déjà le workflow `.github/workflows/deploy-pages.yml`. Une seule
manipulation, une fois pour toutes :

> **Settings → Pages → Source → « GitHub Actions »**

Ensuite chaque `git push` sur `main` republie le site automatiquement.

**Adresse actuelle :** <https://syfha-tech-systems.github.io/>. Le dépôt s'appelle
`Syfha-Tech-Systems.github.io`, ce qui le fait servir à la racine du domaine. Un dépôt
ordinaire serait servi dans un sous-dossier : `https://votre-compte.github.io/mon-depot/`.

Le workflow exécute `scripts/build.py`, qui prépare une copie correcte pour
l'adresse finale : les balises de partage (canonical, Open Graph, sitemap, robots)
et les chemins de la page 404 sont adaptés au sous-dossier du dépôt. C'est ce qui
rend la publication juste sur une adresse du type
`https://votre-compte.github.io/mon-depot/`.

Pour tester la préparation en local :

```bash
python3 scripts/build.py --site https://votre-compte.github.io/mon-depot --base /mon-depot --out dist
python3 -m http.server 8000 --directory dist
```

### 2. Déploiement Vercel (actuellement en production)

Le projet Vercel est relié à ce dépôt et publie le dossier `docs/` (voir `vercel.json`).
Chaque `git push` sur `main` redéploie. Aucune étape de build côté Vercel.

### 3. Tout autre hébergement statique

Copier le contenu de `docs/`, ou celui de `dist/` après avoir lancé `scripts/build.py`
avec l'adresse de destination.

## Structure

```text
.
├── docs/                  ← le site (c'est ce dossier qui est publié)
│   ├── index.html           Accueil : offre, services, réalisations, méthode, contact
│   ├── 404.html             Page introuvable
│   ├── pages/               services · réalisations · à propos · contact · mentions légales · CGV · confidentialité
│   ├── css/style.css        Feuille de style unique (nojs.css : repli sans JavaScript)
│   ├── js/main.js           Menu mobile, apparition au défilement, formulaire
│   ├── assets/              Logo (SVG), icônes, images (WebP), polices, image de partage
│   ├── robots.txt · sitemap.xml · .nojekyll
│
├── scripts/build.py       Prépare une copie publiable pour un hôte donné
├── .github/workflows/     Publication automatique sur GitHub Pages
├── tests/test_syfha_quality.py
├── brand/                 Logos prêts à l'emploi, anciennes marques, sources des visuels (non publiés)
├── vercel.json            En-têtes de sécurité, dossier publié
└── README.md
```

## Modifier quelque chose

| Quoi | Où |
| :-- | :-- |
| Nom de l'entreprise | Rechercher `SYFHA Tech Systems` dans `docs/` (titres, textes, balises de partage) |
| Numéro WhatsApp / téléphone | Rechercher `2290143184706` et `43 18 47 06` dans `docs/`, `js/main.js` compris |
| Adresse e-mail | Rechercher `nexoraentre1@gmail.com` dans `docs/` et mettre à jour `docs/js/main.js` + l'action du formulaire. **C'est l'adresse qui reçoit les demandes : penser à l'activer chez FormSubmit.** |
| Nom de domaine | Rechercher `nexora-red-omega.vercel.app` dans `docs/` (canonical, og:url, og:image, sitemap, robots) puis relancer les tests |
| Couleurs | Variables en tête de `docs/css/style.css` (`:root`) : bleu nuit, papier, ambre pour les boutons et le point du logo, bleu-vert pour les liens |
| Logo | `docs/assets/logo/syfha-logo.svg`. `brand/logo/` contient les versions sur fond clair et sombre (SVG et PNG), le monogramme « S. » et un avatar 512 px pour WhatsApp et les réseaux. |
| Polices | `docs/assets/fonts/` (Fraunces pour les titres, Figtree pour le texte, licence OFL dans `OFL.txt`) |
| Textes d'une page | Directement dans le fichier `.html` correspondant |
| Visuels du portfolio | `docs/assets/projects/` (WebP). Les maquettes « épargne collective » et « agent WhatsApp » sont dessinées dans `brand/mockups/*.html` : modifier le fichier, l'ouvrir dans un navigateur à 1200 × 800 et exporter une capture. À remplacer par de vraies captures dès qu'elles existent. |

## Formulaire de contact

Les demandes partent vers `nexoraentre1@gmail.com` via [FormSubmit](https://formsubmit.co).
**À la toute première utilisation**, FormSubmit envoie un e-mail d'activation à cette
adresse : il faut cliquer sur le lien qu'il contient. Tant que ce n'est pas fait, le site
affiche honnêtement un message d'échec avec les liens WhatsApp et e-mail, et rien ne se
perd en silence.

## À compléter avant la mise en ligne officielle

`docs/pages/legal.html` contient un commentaire HTML listant les mentions obligatoires
manquantes (forme juridique, numéro d'immatriculation, adresse, directeur de la publication).

## Référencement (SEO)

Le site est préparé pour être trouvé par les moteurs de recherche :

- **Données structurées** (schema.org) : `Organization`, `WebSite`, `Service` × 4 sur l'accueil,
  `FAQPage` (les 5 questions fréquentes) et `BreadcrumbList` sur chaque page. Ce sont ces balises
  qui permettent d'obtenir des résultats enrichis (prix, questions, fil d'Ariane) dans Google.
- **`sitemap.xml`** avec les dates de modification, et **`robots.txt`** qui le désigne.
- **Balises de partage** Open Graph / Twitter, canonique, titre et description uniques par page.
- **IndexNow** : la clé `e7c4a91b3f2d58b6a0c1e4f7d2b9a6c3` est publiée à la racine
  (fichier `e7c4a91b3f2d58b6a0c1e4f7d2b9a6c3.txt`). Soumission envoyée à Bing, Yandex et partenaires.

Deux leviers restent manuels, et ils sont importants :

1. **Google Search Console** (indispensable) : aller sur [search.google.com/search-console](https://search.google.com/search-console),
   ajouter la propriété `https://syfha-tech-systems.github.io`, puis *Index > Sitemaps* > soumettre
   `https://syfha-tech-systems.github.io/sitemap.xml`. C'est ce qui fait apparaître le site dans Google en quelques jours.
2. **Un nom de domaine en propre** (ex. `syfha-tech-systems.com` ou `.bj`) : les adresses en
   `*.github.io` et `*.vercel.app` sont faibles en référencement. Un domaine propre est le plus gros
   gain possible une fois le site indexé.

## Respect de la vie privée

Le site n'utilise aucun cookie, aucun outil de mesure d'audience et aucune ressource
externe (les polices sont hébergées avec le site). Il n'y a donc pas de bandeau de
consentement. Si un outil de mesure est ajouté un jour, il faudra remettre un bandeau
et mettre à jour `docs/pages/privacy.html`.
