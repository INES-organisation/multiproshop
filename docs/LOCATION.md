# Location multi-loueurs (rubrique « Location » de MPS)

*Créé le 10/12/2026.* MPS loue des **biens** pour le compte de **loueurs** de La Réunion : véhicules, matériel, lieux pour événements. Un seul moteur pour les trois. Le schéma d'ensemble de MPS est dans [ECOSYSTEME.md](ECOSYSTEME.md).

## Le principe (phase 1)

- **MPS met en relation.** Le client choisit un bien et ses dates, puis envoie une **demande de réservation** gratuite et sans engagement.
- **Le loueur décide.** Il reçoit la demande par e-mail, avec un lien vers son espace, et confirme ou refuse lui-même. Il peut annoncer un prix final différent du prix indicatif.
- **Le loueur encaisse.** Paiement, caution, contrat, assurance et remise du bien se font entre le loueur et le client, selon les conditions du loueur. Ces conditions sont affichées sur chaque fiche et rappelées au client.
- **MPS facture sa commission au loueur**, en % du prix de la location confirmée. Le taux est figé sur chaque demande au moment où elle arrive.
- Aucun encaissement en ligne en phase 1.

| Qui | Ce qu'il voit | Où |
|---|---|---|
| Client | catalogue, fiche, calendrier des jours pris, prix indicatif, formulaire de demande, page de suivi | `/location`, `/location/<catégorie>`, `/location/bien/<id>-<slug>`, `/location/demande/<jeton>` |
| Loueur | ses demandes (confirmer, refuser, prix final, message au client), ses biens, ses dates bloquées, pause d'un bien | `/location/espace/<jeton>` : lien privé, sans compte ni mot de passe |
| Admin | loueurs, biens, toutes les demandes, commissions à facturer, export CSV | admin MPS › **Location** (`/admin/location`) |

## Le parcours d'une demande

1. Le client envoie sa demande depuis la fiche. MPS vérifie :
   - les dates (pas dans le passé, fin après début, un an au plus) ;
   - la durée minimum du bien ;
   - les disponibilités : dates bloquées et locations déjà confirmées ;
   - le nom, le téléphone, l'e-mail et la case « le loueur confirme lui-même » ;
   - un champ invisible arrête les robots.
2. Trois messages partent :
   - au loueur : détail de la demande, coordonnées du client, bouton « Confirmer ou refuser » ;
   - au client : accusé de réception et lien de suivi ;
   - à l'admin : une notification « Location » dans la cloche.
3. Le loueur répond depuis son espace, ou l'admin répond pour lui (fiche de la demande, par exemple après un appel).
   - **Confirmée** : le client reçoit le téléphone et l'e-mail du loueur. Les dates deviennent indisponibles.
   - **Refusée** : le client reçoit le message du loueur et un lien vers les autres biens de la catégorie.
4. Le client peut annuler tant que le loueur n'a pas répondu. Le loueur en est prévenu par e-mail.
5. Après la location, l'admin la marque **terminée**, puis **commission facturée** quand la facture est faite.

Une demande en attente ne bloque pas les dates : le loueur peut en recevoir plusieurs pour la même période et choisir. Une fois une demande confirmée, il ne peut plus en confirmer une autre sur les mêmes dates.

## Tarifs

- **Prix par jour** obligatoire, **prix 7 jours** facultatif.
- Nombre de jours = écart entre la date de début et la date de fin. Du 10 au 12 = 2 jours. Même jour = 1 jour.
- Au-delà de 7 jours, MPS compte les semaines au tarif semaine et le reste au jour, sans dépasser le prix d'une semaine de plus.
- Le prix affiché au client est **indicatif**. Le loueur peut annoncer un prix final en confirmant, et l'admin peut corriger le prix réel après coup. La commission suit ce prix.
- **Caution** : affichée pour information. Elle est demandée et gérée par le loueur.

## Commission

- Taux par défaut : `RENTAL_COMMISSION_RATE` dans `deploy/.env`, **10 % si rien n'est saisi**. C'est une valeur de départ, à confirmer par Anthony.
- Taux propre à un loueur : champ « Commission MPS (%) » de sa fiche, entre 0 et 50. Laisser vide pour prendre le taux par défaut.
- Admin › Location › **Commissions à facturer** : total par loueur des locations confirmées ou terminées pas encore facturées.
- **Export CSV** : référence, loueur, SIRET, bien, dates, prix, taux, commission, état, date de facturation. Il s'ouvre directement dans Excel.
- La facture de commission (TA80 au loueur) se fait hors de MPS. Une fois faite, la noter « facturée » dans la fiche de la demande.

## Mettre un loueur en ligne

1. **Admin › Location › Nouveau loueur** : nom affiché, contact, e-mail (qui reçoit les demandes), téléphone (donné au client après confirmation), ville, SIRET, présentation, **conditions** (caution, assurance, franchise, annulation, âge et permis, carburant…), commission.
2. **Nouveau bien**, pour chaque bien :
   - loueur, catégorie, titre, ville (vide : celle du loueur) ;
   - tarifs, caution, durée minimum ;
   - description, ce qui est compris ;
   - caractéristiques, qui changent selon la catégorie : places, boîte, carburant, km inclus pour un véhicule ; capacité, surface, parking pour un lieu…
   - **photos** : envoyées depuis l'ordinateur (jpg, png ou webp, 6 Mo au plus, rangées dans `static/uploads/location`, volume `multiproshop-uploads`) ou adresses `https://…`, une par ligne. La première est la photo principale.

   Un bien démarre **en brouillon** : le passer « En ligne » après relecture.
3. **Envoyer au loueur le lien de son espace**, affiché dans sa fiche. Il le reçoit aussi dans chaque e-mail de demande. Si le lien a circulé, « Nouveau lien » rend l'ancien inutilisable.
4. Lui expliquer qu'il doit **bloquer les dates** louées ailleurs (son propre site, téléphone, autre plateforme) pour éviter les demandes impossibles.

Un loueur « En pause » retire tous ses biens du site. Un bien « En pause » (par l'admin ou par le loueur) disparaît seul. Un loueur ne peut pas mettre en ligne un brouillon : c'est MPS qui valide les fiches.

## Pour les autres sites de l'écosystème

- `GET /api/partner/location` (public, CORS ouvert, cache 5 min) renvoie les biens en ligne, avec titre, ville, tarifs, caution, photo, loueur, caractéristiques et adresse complète de la fiche MPS.
  - Paramètres : `?category=vehicules|materiel|lieux` et `?ville=`.
  - POLYS (conciergerie, événements) ou TA80 peuvent afficher ces biens et renvoyer vers la fiche MPS. La demande se fait toujours sur MPS.
- `/sitemap.xml` contient `/location/`, les catégories qui ont au moins un bien en ligne, et chaque bien en ligne.
- Lien « Location » dans la barre de navigation de MPS.

## Données (tables créées au démarrage par `db.create_all`)

| Table | Contenu |
|---|---|
| `rental_owner` | loueur : contact, conditions, commission, état, `manage_token` (lien de l'espace), notes internes |
| `rental_item` | bien : catégorie, titre, slug, ville, tarifs, caution, durée minimum, photos (JSON), caractéristiques (JSON), état |
| `rental_block` | dates indisponibles d'un bien (début, fin, raison) |
| `rental_request` | demande : dates, jours, client, prix indicatif et final, taux figé, état, réponse du loueur, `token` (page du client), dates de réponse et de facturation |

États d'une demande : `nouvelle` (en attente du loueur), `confirmee`, `refusee`, `annulee`, `terminee`.

Code :

- `models/rental.py`
- `services/rental.py` : demandes, réponses, e-mails, photos
- `routes/rental.py` : pages publiques et espace loueur
- `routes/admin_rental.py`
- `templates/rental/` et `templates/admin/rental_*.html`

Test de bout en bout : `tests/scenarios/sc_rental.py`.

## Phase 2 et suite (pas encore fait)

- **Paiement en ligne** : un acompte ou le total, via le Stripe d'INES, avec reversement au loueur. Il faudra Stripe Connect, ou un mandat d'encaissement, car MPS encaisserait pour le compte d'un tiers.
- **Caution par empreinte bancaire** : pré-autorisation Stripe. Elle est limitée à 7 jours, ce qui ne suffit pas pour une location longue.
- **Calendrier** synchronisé avec l'agenda du loueur (iCal) et contrat en PDF.
- **Compte loueur** avec mot de passe, et dépôt de ses fiches lui-même, relues par MPS avant mise en ligne.
- **Avis clients** après une location terminée.
- **À vérifier avant l'ouverture au public** :
  - CGU de la rubrique Location : MPS est intermédiaire, pas loueur ;
  - obligations d'information des plateformes en ligne (article L111-7 du Code de la consommation) : qualité du loueur (professionnel ou particulier), critères de classement, rémunération de MPS ;
  - mention dans les mentions légales.
- Petites annonces, deals et enchères : volontairement pas ouverts pour l'instant (décision du 10/12/2026).
