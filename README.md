# Assurance Automobile en zone CIMA

Prototype et documentation de l'application mobile Android **Assurance Automobile en zone CIMA**.

La formation et le certificat final sont délivrés par le **CARMA** : Centre Africain de Recherche en Risque Management et Assurances.

## Contenu du dépôt

- `index.html` : prototype web interactif de l'application mobile.
- `atlas_mobile_content_blueprint.md` : architecture fonctionnelle frontend/backend.
- `atlas_course_seed.json` : structure du cours, chapitres et paramètres généraux.
- `atlas_lesson_order_manifest.json` : ordre strict des chapitres et leçons issu du document de référence.
- `atlas_slide_configuration_spec.json` : modèle de configuration des slides dynamiques.
- `atlas_auth_certificate_spec.json` : règles d'inscription, connexion, validation email, paiement et certificat.
- `atlas_audio_feature_spec.json` : règles de lecture audio des slides.
- `atlas_docs_extraction.md` et `module_iii_doc_content_outline.md` : notes d'analyse et d'extraction des documents fournis.
- `analyze_atlas_docs.py` et `extract_doc_binary_text.py` : scripts d'analyse utilisés pour préparer le contenu.
- `extracted_assets/` : ressources extraites des fichiers source, conservées comme référence de travail.

## Aperçu local

Depuis ce dossier :

```powershell
python -m http.server 8765
```

Puis ouvrir :

```text
http://127.0.0.1:8765/index.html
```

## Principales règles fonctionnelles

- Authentification obligatoire au démarrage.
- Inscription gratuite avec `Nom`, `Prenoms`, `Email` et `Mot de passe`.
- Validation du compte par email avant accès aux cours.
- Consultation des cours possible hors ligne dans l'application.
- Quiz de chapitres, quiz final, paiement et demande de certificat obligatoirement en ligne.
- Certification si la note finale est au moins `80/100`.
- Pondération : quiz de chapitres `40%`, quiz final `60%`.
- Certificat numérique envoyé par email après paiement de `30000 FCFA`.
- Slides dynamiques basées sur le modèle vert/orange, sans anciens fonds de slides.
- Bouton audio prévu sur chaque slide pour lire le contenu affiché.

## Note de conformité du contenu

Le document de référence est `Partager 5 MODULE III ASSURANCE AUTOMOBILE.doc`.

Le moteur de slides est prêt à recevoir des blocs structurés : paragraphes, listes, tableaux, encadrés, formules, références légales, schémas et timelines. Avant une version de production, chaque slide doit être auditée page par page avec le document Word afin de garantir la reproduction stricte de tous les tableaux, graphiques et encadrés.

