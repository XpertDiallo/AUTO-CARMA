# Integration du Module III - Assurance Automobile

## Identite de l'application

Nom officiel de l'application :

```text
Assurance Automobile en zone CIMA
```

La formation et le certificat final sont delivres par :

```text
CARMA
Centre Africain de Recherche en Risque Management et Assurances
```

Ces mentions doivent apparaitre sur :

- l'ecran de demarrage ;
- la page d'authentification ;
- le tableau de bord de formation ;
- les emails de validation et de certificat ;
- le certificat PDF final.

## Constat sur les fichiers

Le fichier `Partager 5 MODULE III  ASSURANCE AUTOMOBILE.doc` contient la matiere pedagogique du module : chapitres, sections, resumes, annexes Code CIMA et contenus de reference.

Les fichiers precedemment joints (`PDF` et `DOCX`) ont servi a comprendre la logique pedagogique, les chapitres, les boutons et les interactions.

Nouvelle decision technique : les anciennes images de slides ne doivent plus etre utilisees comme fond de contenu. L'application utilise maintenant un moteur de slides dynamiques base sur le modele vert/orange `Modele slide lecon.png`, puis remplit chaque page avec le contenu structure du document Word.

## Architecture de contenu recommandee

```text
assets/
  templates/
    modele_slide_lecon.png
  ui/
    atlas_buttons/
    atlas_icons/

content/
  atlas_course_seed.json
  atlas_audio_feature_spec.json
  atlas_slide_configuration_spec.json
  atlas_lesson_order_manifest.json
  slide_manifest.json
  quiz_manifest.json
```

## Structure fonctionnelle de l'application

```text
CourseCatalogScreen
  -> CourseDashboardScreen
      - discipline
      - statut
      - progression
      - note
      - liste des 7 chapitres

LessonPlayerScreen
  - DynamicSlideTemplate
  - GreenOrangeTopBand
  - ChapterBadge
  - PageBadge
  - AudioReadButton
  - HotspotOverlay
  - BottomNavigationBar
  - ProgressTracker

QuizScreen
  - question
  - reponses
  - correction vrai/faux
  - score
```

## Parcours d'authentification obligatoire

Au demarrage, l'application doit afficher une page d'authentification avant tout acces au cours.

```text
SplashScreen
  -> AuthScreen
      - Connexion
      - Inscription gratuite
  -> EmailValidationPendingScreen
  -> CourseDashboardScreen
```

Le tableau de bord doit afficher dans son entete un bouton :

```text
Se deconnecter
```

Ce bouton ferme la session active, efface le contexte utilisateur en memoire et renvoie automatiquement vers l'ecran de connexion. Les contenus hors ligne et la progression locale ne sont pas supprimes.

Champs exacts demandes a l'inscription :

```text
Nom
Prenoms
Email
Mot de passe
```

La connexion demande obligatoirement :

```text
Email
Mot de passe
```

Le mot de passe ne doit jamais etre stocke en clair. Le backend stocke uniquement un hash securise. Le compte est cree en statut `pending_email_validation`. Le backend envoie ensuite un message de validation a l'email fourni. Tant que l'email n'est pas valide, l'utilisateur ne peut pas suivre les cours.

Statuts utilisateur :

```text
pending_email_validation
active
blocked
```

## Regle de notation et certificat

Le certificat est obtenu si la note finale est au moins `80/100`.

La note finale est calculee ainsi :

```text
Note finale = moyenne des quiz de fin de chapitre x 40%
             + quiz final de fin de module x 60%
```

Exemple :

```text
Moyenne quiz chapitres = 85/100
Quiz final = 78/100

Note finale = 85 x 0.40 + 78 x 0.60
            = 34 + 46.8
            = 80.8/100
```

Dans cet exemple, l'utilisateur est eligible au certificat.

## Certificat numerique payant

L'inscription et l'acces au cours sont gratuits. En revanche, pour recevoir le certificat numerique par email, l'utilisateur doit payer `30000 FCFA`.

Parcours recommande :

```text
CertificateEligibilityScreen
  - affiche la note finale
  - indique eligible ou non eligible
  - si eligible : bouton "Recevoir mon certificat"

PaymentScreen
  - montant : 30000 FCFA
  - moyen de paiement configure

PaymentSuccess
  -> backend genere le certificat PDF
  -> backend envoie le certificat a l'email valide de l'utilisateur
```

Important : l'application mobile ne doit jamais decider seule qu'un paiement est valide. Le backend doit confirmer le paiement via le webhook du prestataire de paiement, puis seulement generer et envoyer le certificat.

## Chapitrage integre

1. L'obligation d'assurance automobile
2. La souscription du contrat d'assurance automobile
3. La vie du contrat
4. La garantie responsabilite civile obligatoire
5. Les garanties facultatives dommages
6. Les autres garanties facultatives
7. La tarification

## Mode d'affichage

L'application Android doit etre forcee en paysage pour respecter le format du modele de slide joint.

Chaque page est rendue par le moteur dynamique, sans ancienne image de slide. Le modele visuel reste fixe, tandis que le contenu change selon le chapitre, la lecon et la section.

L'ordre d'affichage est impose par `atlas_lesson_order_manifest.json`, construit a partir du document `Partager 5 MODULE III ASSURANCE AUTOMOBILE.doc`. Les slides doivent suivre cet ordre sans permutation : chapitre, lecon, sous-lecon, resume et quiz.

Les tableaux, graphiques, encadres, references legales et formules du document Word ne doivent pas etre aplatis en simple paragraphe. Ils sont stockes comme `bodyBlocks` structures puis rendus dans le modele vert/orange par des composants dedies : `table`, `diagram`, `flowchart`, `timeline`, `formula`, `callout`, `legal_reference` et `summary`.

Chaque page peut etre representee par ce modele de donnees :

```json
{
  "id": "ch01-slide-003",
  "chapterId": "ch01",
  "order": 3,
  "type": "content",
  "template": "modele_slide_lecon",
  "title": "Introduction",
  "lessonTitle": "L'obligation d'assurance automobile",
  "chapterBadge": "Chapitre 1",
  "pageBadge": "3",
  "mainTitle": "Introduction",
  "sectionBarTitle": "Deux categories de garanties",
  "bodyBlocks": [
    {
      "type": "paragraph",
      "text": "L'assurance automobile englobe deux grandes categories de garanties."
    },
    {
      "type": "table",
      "caption": "Categories de garanties",
      "columns": ["Garantie", "Objet"],
      "rows": [
        ["Garantie obligatoire", "Responsabilite civile du conducteur"],
        ["Garanties facultatives", "Dommages au vehicule assure et autres garanties"]
      ]
    }
  ],
  "audio": {
    "textRef": "ch1-introduction-audio",
    "asset": "assets/audio/module_iii/ch01/slide_003.ogg",
    "language": "fr-FR",
    "durationSeconds": 42
  },
  "hotspots": []
}
```

Pour une slide interactive :

```json
{
  "id": "ch01-slide-012",
  "type": "hotspot_reveal",
  "template": "modele_slide_lecon",
  "hotspots": [
    {
      "label": "L'attestation d'assurance",
      "x": 0.24,
      "y": 0.61,
      "w": 0.22,
      "h": 0.08,
      "action": "reveal",
      "target": "ch1-attestation"
    }
  ]
}
```

Les coordonnees doivent etre stockees en ratios `0..1`, pas en pixels, afin que l'affichage reste stable sur differents telephones Android.

## Configuration precise des slides et boutons

Chaque slide doit avoir sa propre configuration en fonction de son contenu. Les titres, sous-titres, bandeaux, libelles de boutons, bouton `RETOUR`, audio et navigation ne doivent pas etre generiques.

La configuration precise doit aussi porter sur la nature du contenu : un tableau du Word devient un bloc `table`, un schema devient un bloc `diagram` ou `flowchart`, un encadre devient un bloc `callout`, et une formule de tarification devient un bloc `formula`. Le texte audio est genere a partir de ces memes blocs valides, afin que la lecture corresponde exactement a la slide affichee.

Exemple conforme a la PJ fournie :

```json
{
  "id": "ch04-slide-010-dommages-tiers",
  "chapterId": "ch04",
  "chapterBadge": "Chapitre 4",
  "pageBadge": "10",
  "lessonTitle": "La garantie responsabilite civile obligatoire",
  "mainTitle": "2. Etendue de la garantie responsabilite civile obligatoire",
  "subTitle": "2.1 La garantie de base",
  "sectionBarTitle": "Des dommages aux tiers",
  "visibleButtons": [
    {
      "key": "return",
      "label": "RETOUR",
      "action": "go_to_previous_context"
    },
    {
      "key": "audio",
      "label": "Audio",
      "action": "play_slide_audio"
    }
  ],
  "navigation": {
    "currentSectionLabel": "Etendue de la garantie responsabilite civile obligatoire",
    "previousSlideId": "ch04-slide-009-conducteur-identifie",
    "nextSlideId": "ch04-slide-011-montant-garanties"
  }
}
```

Cette configuration est decrite dans `atlas_slide_configuration_spec.json`.

## Lecture audio de chaque slide

Chaque slide de lecon/cours doit comporter un bouton audio permettant d'ecouter la lecture du contenu affiche. Le texte lu doit correspondre au contenu pedagogique du document `Partager 5 MODULE III ASSURANCE AUTOMOBILE.doc`.

Le principe technique est le suivant :

```text
Slide dynamique basee sur le modele joint
  + texte source issu du DOC
  + bouton audio
  + fichier audio ou moteur TTS
```

Mode recommande pour garantir la consultation hors ligne :

```text
1. Nettoyer et valider le texte de chaque slide depuis le DOC.
2. Creer un script audio par slide.
3. Generer un fichier audio par slide au format OGG ou M4A.
4. Embarquer les fichiers audio dans l'APK ou dans le stockage prive chiffre de l'application.
5. Interdire tout export, partage ou telechargement direct des fichiers audio.
```

Le bouton audio doit proposer au minimum :

```text
Lecture
Pause
Reprise
Recommencer
Progression
Vitesse normale
```

Il peut aussi proposer `0.75x`, `1x` et `1.25x`, sans encombrer la slide.

Option de secours : si un fichier audio manque, l'application peut utiliser le moteur Android Text-to-Speech en francais, a partir du texte valide du DOC. Cette option ne doit etre qu'un secours, car la voix TTS disponible peut varier selon le telephone.

## Consultation hors ligne sans telechargement utilisateur

Le contenu des cours doit pouvoir etre consulte hors ligne, mais l'utilisateur ne doit pas pouvoir telecharger les supports sous forme de fichiers.

Implementation recommandee :

```text
APK
  - contient le modele graphique de slide
  - contient le contenu structure des slides
  - contient les audios de lecture des slides
  - contient les manifests JSON du cours
  - ne propose aucun bouton telecharger, partager, imprimer ou exporter

Stockage local prive de l'application
  - progression locale minimale
  - derniere slide consultee
  - dernier etat audio si necessaire
  - session utilisateur cachee si le compte a deja ete valide
```

Si le contenu doit etre mis a jour apres installation, il faut utiliser un cache chiffre dans le stockage prive Android :

```text
Backend -> paquet de contenu chiffre -> app private storage
```

Le contenu reste consultable par l'application, mais n'est pas expose comme PDF, DOCX, images telechargeables ou fichiers partageables.

La meme regle s'applique aux fichiers audio : ils sont consultables dans l'application mais non telechargeables par l'utilisateur.

Limite technique : aucune application Android ne peut empecher absolument une capture d'ecran ou l'extraction sur un telephone roote. On peut toutefois reduire fortement le risque avec stockage prive, chiffrement, absence d'export et eventuellement `FLAG_SECURE` pour bloquer les captures d'ecran.

## Actions obligatoirement en ligne

Les actions suivantes doivent etre bloquees si le telephone n'a pas internet :

```text
Quiz de fin de chapitre
Quiz final de fin de module
Demande de certificat
Paiement des 30000 FCFA
Generation du certificat
Envoi du certificat par email
```

Raison : ces actions doivent etre controlees par le backend afin d'eviter la falsification des scores, la generation locale non autorisee de certificats ou une fausse confirmation de paiement.

Comportement mobile attendu hors ligne :

```text
Cours ouvert -> autorise
Navigation entre slides -> autorisee
Quiz chapitre -> bloque avec message connexion requise
Quiz final -> bloque avec message connexion requise
Certificat -> bloque avec message connexion requise
```

Message utilisateur recommande :

```text
Une connexion internet est obligatoire pour faire les quiz ou demander le certificat.
```

## Backend minimal

Pour une APK hors ligne :

```text
Room SQLite
  courses
  chapters
  slides
  slide_audio
  progress
  quiz_attempts
  auth_session
  certificate_status
  offline_content_manifest
```

Pour une application connectee :

```text
PostgreSQL
  users
  email_verification_tokens
  courses
  chapters
  slides
  slide_audio
  hotspots
  quiz_questions
  quiz_answers
  progress
  attempts
  final_quiz_attempts
  certificates
  payments
```

API recommandee :

```text
GET  /courses
GET  /courses/:id/chapters
GET  /chapters/:id/slides
POST /progress
POST /quiz-attempts
POST /final-quiz-attempts
GET  /users/me/progress
GET  /users/me/certificate-eligibility
POST /auth/register
POST /auth/login
POST /auth/verify-email
POST /auth/resend-verification
POST /payments/certificate
POST /payments/webhook
POST /certificates/send
GET  /admin/reports
```

Regle API : les routes `POST /quiz-attempts`, `POST /final-quiz-attempts`, `POST /payments/certificate` et `POST /certificates/send` ne doivent jamais avoir de mode hors ligne. Elles exigent un token valide, un compte email verifie et une connexion active au backend.

Tables backend minimales :

```text
users
  id
  last_name
  first_names
  email
  password_hash
  email_verified_at
  status
  created_at

email_verification_tokens
  id
  user_id
  token_hash
  expires_at
  used_at

quiz_attempts
  id
  user_id
  chapter_id
  score
  created_at

final_quiz_attempts
  id
  user_id
  course_id
  score
  created_at

certificates
  id
  user_id
  course_id
  issuer_name
  issuer_short_name
  weighted_score
  certificate_number
  pdf_url
  issued_at
  emailed_at

payments
  id
  user_id
  purpose
  amount
  currency
  provider
  provider_reference
  status
  paid_at
```

Table audio recommandee :

```text
slide_audio
  id
  slide_id
  text_ref
  audio_asset_path
  language
  duration_seconds
  version
  checksum
```

## Regle de conformite visuelle

Pour respecter le nouveau choix de presentation :

- ne plus utiliser les anciennes captures de slides comme fonds ;
- utiliser le modele vert/orange joint comme base unique des pages de lecon ;
- remplir les titres, sous-titres, bandeaux, textes et boutons depuis les donnees structurees ;
- ajouter uniquement les controles mobiles necessaires : retour, suivant, menu, progression, score ;
- utiliser le texte du DOC comme source de recherche, indexation, accessibilite et administration ;
- garder les interactions utiles sous forme de boutons/hotspots declares dans le manifeste.

## Prochaine etape technique

1. Auditer `atlas_lesson_order_manifest.json` page par page avec le document Word.
2. Finaliser le `slide_manifest.json` dynamique pour toutes les pages, dans le meme ordre que le manifeste.
3. Completer les blocs `bodyBlocks` depuis `Partager 5 MODULE III ASSURANCE AUTOMOBILE.doc`, y compris tableaux, graphiques, encadres et formules.
4. Declarer les boutons/hotspots specifiques a chaque slide.
5. Implementer le lecteur Android avec moteur de template, audio et stockage local de progression.
