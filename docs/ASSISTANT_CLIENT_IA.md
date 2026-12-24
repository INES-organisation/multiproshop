# Assistant client IA (chat) de MultiProShop et des boutiques

Bulle de chat en bas à droite de multiproshop.com et de chaque boutique (Sérénis, Horane…). Claude répond
via INES (`POST /api/v1/generate`, même clé `INES_API_KEY` que la rédaction des fiches), à partir des
**faits de MPS** : jamais de produit, prix, stock ou statut inventé.

## Ce qu'il sait faire

| Question du client | Ce que fait MPS avant d'appeler Claude |
|---|---|
| « Les perches sont-elles compatibles avec l'iPhone 15 ? » | Cherche les produits (nom ×3, catégorie ×2, description ×1, équivalents anglais de `search_service`), donne à Claude la fiche complète : options, caractéristiques, description. Claude compare avec ce qu'il sait de l'appareil (6,1 pouces, USB-C…) et cite la fiche. |
| Question posée depuis une fiche produit | Le produit de la page est donné en entier, avec le délai annoncé (tarifs enregistrés, aucun appel CJ). |
| « Où en est ma commande ORD-… ? » | Commande montrée **seulement** si le numéro et l'e-mail de la commande sont donnés (ou compte connecté), comme `/suivi-commande`. Statut, suivi 17track, articles. |
| Livraison, retours, paiement, facture | Règles de vente du site (seuil de livraison offerte de la boutique, 14 jours, Stripe, contact). |
| Rien trouvé | Claude peut demander **une** seconde recherche avec d'autres mots (« selfie stick ») : boucle d'agent en JSON, la passerelle INES ne transmettant que du texte. |
| Colis cassé, remboursement, « je veux un humain » | `handoff` : conversation « À reprendre » dans **Admin › Assistant client**, notification, alerte INES (Telegram), fiche contact dans le CRM INES (`/api/v1/contacts/ingest`) dès que l'e-mail est connu. |
| INES ou Claude en panne | Réponse de secours : produits trouvés, statut de commande vérifiée, e-mail du service client. |

## Où est le code

- `services/assistant.py` : recherche, faits, consignes, appel INES, passage à l'équipe.
- `routes/assistant.py` : `POST /assistant/message`, `GET /assistant/history` (multiproshop.com), limite 12 messages/min et 60/h par IP.
- `routes/partner_api.py` : `POST /api/partner/assistant` et `GET /api/partner/assistant/history` (jeton de la boutique, produits de son projet seulement).
- `vitrine/app.py` : `/assistant.js`, `/assistant/message`, `/assistant/history` (relais vers l'API partenaire, même origine pour le navigateur).
- `static/js/assistant.js` : la bulle (sans dépendance), couleur et nom par attributs `data-*`.
- `models/assistant.py` : conversations et messages (tables créées au démarrage par `db.create_all`).
- `routes/admin_assistant.py` + `templates/admin/assistant*.html` : `/admin/assistant`.

## Réglages

- `INES_ASSISTANT_MODEL` : modèles essayés dans l'ordre, séparés par des virgules. Défaut
  `openai/gpt-oss-120b,claude-sonnet-5-5` : GPT-OSS 120B chez Groq, gratuit dans INES (Groq n'entraîne pas ses modèles
  sur les données envoyées), puis Claude en secours s'il échoue ou atteint le quota gratuit de Groq. Gemini gratuit
  écarté : Google peut réutiliser les données du palier gratuit (e-mails et commandes des clients). Pour tout Claude :
  `INES_ASSISTANT_MODEL=claude-sonnet-5-5`.
- `ASSISTANT_ENABLED=0` coupe le chat de MPS ;
  `VITRINE_ASSISTANT=1` l'ajoute à une boutique (éteint par défaut : lancement sur MPS seul d'abord, décidé le 24/12/2026).
- Sans clé INES, la bulle n'apparaît pas sur multiproshop.com.

## Coût et limites

- Un message = un appel au modèle (deux si seconde recherche), environ 3 000 à 6 000 jetons d'entrée. Gratuit tant que
  Groq répond ; chaque passage sur Claude se voit dans le journal (« indisponible, modèle suivant ») et l'usage INES.
- Le compteur anti-abus est en mémoire, par processus gunicorn : suffisant pour freiner un script, à passer sur
  Redis si le chat est attaqué.
