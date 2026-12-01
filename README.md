# Nexora — site vitrine

Site statique (HTML, CSS, un peu de JavaScript), sans framework ni étape de build.
Les pages publiées sont dans `public/`. Tout le reste (tests, logo d'origine, documentation) reste hors du site.

## Aperçu en local

```bash
python3 -m http.server 8000 --directory public
# puis ouvrir http://localhost:8000
```

## Contrôle qualité

```bash
python3 tests/test_nexora_quality.py
```

La suite vérifie, sans rien installer : sécurité (pas de secret, CSP stricte, aucun style ni script en ligne, liens sortants),
standards modernes, accessibilité (labels, cibles tactiles, contrastes de structure), performance (dimensions des images,
poids des pages), liens et ancres cassés, balises de partage (Open Graph, Twitter), cohérence de l'en-tête et du pied de page.

## Structure

```text
.
├── public/                  ← le site (c'est ce dossier qui est publié)
│   ├── index.html           Accueil : offre, services, réalisations, méthode, contact
│   ├── 404.html
│   ├── pages/
│   │   ├── services.html    Les 4 services en détail, exemples par métier, FAQ
│   │   ├── projects.html    Réalisations
│   │   ├── about.html       À propos (façon de travailler, vision et mission)
│   │   ├── contact.html     Formulaire + WhatsApp + e-mail
│   │   ├── legal.html · cgv.html · privacy.html
│   ├── css/style.css        Feuille de style unique (nojs.css : repli sans JavaScript)
│   ├── js/main.js           Menu mobile, apparition au défilement, formulaire
│   └── assets/              Logo (SVG), icônes, images (WebP), polices (auto-hébergées), image de partage
├── tests/test_nexora_quality.py
├── brand/                   Logos prêts à l'emploi, ancien logo et sources des visuels du portfolio (non publiés)
├── vercel.json              En-têtes de sécurité, dossier publié
└── README.md
```

## Déploiement (Vercel)

Aucun build : le projet Vercel utilise `public` comme dossier de sortie (déjà défini dans `vercel.json`).
Chaque `git push` sur `main` redéploie le site.

## Changer une information

| Quoi | Où |
| :-- | :-- |
| E-mail ou numéro WhatsApp | Rechercher `nexoraentre1@gmail.com` et `2290197802792` dans `public/`, `js/main.js` compris |
| Nom de domaine | Rechercher l'ancien domaine dans `public/` (balises `canonical`, `og:url`, `og:image`, `sitemap.xml`, `robots.txt`) puis relancer les tests |
| Couleurs | Variables en tête de `public/css/style.css` (`:root`) : bleu nuit, papier, ambre pour les boutons et le point du logo, bleu-vert pour les liens |
| Logo | Le logo du site est `public/assets/logo/nexora-logo.svg` (le mot « Nexora » avec son point ambre, tracés vectoriels, aucune police requise). `brand/logo/` contient les versions sur fond clair et sombre (SVG et PNG), le monogramme « N. » et un avatar 512 px pour WhatsApp et les réseaux. L'ancien logo est conservé dans `brand/nexora-logo-original.png`. |
| Polices | `public/assets/fonts/` (Fraunces pour les titres, Figtree pour le texte, licence OFL) |
| Textes d'une page | Directement dans le fichier `.html` correspondant |
| Visuels du portfolio | `public/assets/projects/` (WebP, 3:2). Les maquettes « épargne collective » et « agent WhatsApp » sont dessinées dans `brand/mockups/*.html` : modifier le fichier, l'ouvrir dans un navigateur à 1200 × 800 et exporter une capture. À remplacer par de vraies captures dès qu'elles existent. |

## Formulaire de contact

Le formulaire envoie les messages à `nexoraentre1@gmail.com` via [FormSubmit](https://formsubmit.co).
**À la toute première utilisation**, FormSubmit envoie un e-mail d'activation à cette adresse : il faut cliquer sur le lien
qu'il contient. Tant que ce n'est pas fait, le site affiche honnêtement un message d'échec avec les liens WhatsApp et e-mail.

## À compléter avant la mise en ligne officielle

`public/pages/legal.html` contient un commentaire HTML listant les mentions obligatoires manquantes
(forme juridique, numéro d'immatriculation, adresse, directeur de la publication).

## Respect de la vie privée

Le site n'utilise aucun cookie, aucun outil de mesure d'audience et aucune ressource externe (les polices sont hébergées avec le site).
Il n'y a donc pas de bandeau de consentement. Si un outil de mesure est ajouté un jour, il faudra remettre un bandeau
et mettre à jour `public/pages/privacy.html`.
