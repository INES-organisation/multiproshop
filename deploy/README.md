# Déploiement de MultiProShop sur le VPS INES

Même méthode que Digita : un projet compose séparé dans `/opt/multiproshop`, branché sur le
réseau Docker d'INES, servi par `ines-nginx`. Aucun port publié, aucun nouveau serveur SQL ou Redis.

Vue d'ensemble (INES, hub CJ, vitrines, chiffres pour INES, fournisseurs) : [docs/ECOSYSTEME.md](../docs/ECOSYSTEME.md).

| Élément | Où | Mémoire |
| --- | --- | --- |
| Site (gunicorn, 2 × 4 threads) | conteneur `multiproshop-web` | ≈ 160 Mo (limite 384 Mo) |
| Synchronisations CJ + planificateur (Celery `-B`) | conteneur `multiproshop-worker` | ≈ 180 Mo (limite 384 Mo) |
| Base | base `multiproshop` dans `ines-postgres` | — |
| Cache / file Celery | `ines-redis`, bases 10 et 11 | — |
| HTTPS | bloc `nginx-multiproshop.conf` dans `ines-nginx` | — |

## Avant la première mise en ligne

1. **Changer toutes les clés** qui étaient dans le `.env` versionné (elles restent lisibles dans
   l'historique git) : `SECRET_KEY`, mot de passe d'application Gmail, mot de passe et clé CJ,
   secret de webhook CJ, clés Stripe de test.
2. Copier la base SQLite vers PostgreSQL (procédure ci-dessous, étape 3).
3. Paiement : vérifier que Stripe est configuré en mode live dans INES (`/admin/integrations`), créer une
   clé API INES d'un compte administrateur (INES → Clés API) et la mettre dans `INES_API_KEY`. Ensuite, la
   clé se remplace depuis l'admin MPS, Connexion INES (`/admin/ines`), sans toucher au `.env` ni redémarrer.

## Procédure (sur le VPS, `ssh ines-vps`)

```bash
# 1. Code
sudo mkdir -p /opt/multiproshop && sudo chown $USER /opt/multiproshop
git clone git@github.com:INES-organisation/multiproshop.git /opt/multiproshop
cd /opt/multiproshop
cp deploy/.env.example deploy/.env && chmod 600 deploy/.env   # remplir les valeurs

# 2. Base « multiproshop » dans ines-postgres (utilisateur dédié, propriétaire de sa base)
docker exec -i ines-postgres psql -U ines -d ines_db -c "CREATE ROLE multiproshop LOGIN PASSWORD '…'"
docker exec -i ines-postgres psql -U ines -d ines_db -c "CREATE DATABASE multiproshop OWNER multiproshop"

# 3. Données : copie de instance/multiproshop.db (envoyée depuis le Mac, ex. scp vers ~/multiproshop.db)
#    vers PostgreSQL, avec vérification ligne à ligne. Le script refuse une base cible non vide.
docker network ls | grep ines            # vérifier le nom du réseau (INES_NETWORK)
docker compose -f deploy/docker-compose.yml --env-file deploy/.env build
docker compose -f deploy/docker-compose.yml --env-file deploy/.env run --rm --no-deps \
  -v ~/multiproshop.db:/data/multiproshop.db:ro multiproshop-web \
  python scripts/migrate_sqlite_to_postgres.py /data/multiproshop.db
#    → doit finir par « Copie vérifiée : toutes les tables sont identiques. »

# 4. Conteneurs
docker compose -f deploy/docker-compose.yml --env-file deploy/.env up -d
docker exec multiproshop-web python -c "import urllib.request;print(urllib.request.urlopen('http://127.0.0.1:8000/health').read())"

# 5. HTTPS (une fois le DNS de multiproshop.com propagé vers le VPS), puis nginx
bash /opt/ines/scripts/add-custom-domain.sh multiproshop.com
#    ajouter deploy/nginx-multiproshop.conf dans monitoring/nginx/nginx.conf (dépôt INES), puis :
docker exec ines-nginx nginx -t && docker exec ines-nginx nginx -s reload
```

Mise à jour : `/opt/multiproshop/deploy/deploy.sh` (sauvegarde, journaux gardés, puis `git pull` et `up -d --build`)

Retour arrière : retirer le bloc nginx et recharger nginx, puis
`docker compose -f deploy/docker-compose.yml down` (la base et les images envoyées sont conservées).

## Sécurité et sauvegardes

- **CJ via le hub INES** : `CJ_VIA_INES=1` dans `deploy/.env` fait passer tous les appels CJ par INES
  (`/api/v1/external/cj/api/…?site=multiproshop`, avec `INES_API_KEY`) : INES détient le compte CJ, son jeton
  et la file d'1 appel/s communs à toutes les boutiques. Sans la variable, appels directs à CJ comme avant.
- **Webhook CJ** : définir `CJ_WEBHOOK_TOKEN` (chaîne aléatoire, ex. `openssl rand -hex 24`) dans `deploy/.env`.
  Avec le hub, c'est INES qui reçoit les webhooks du compte CJ et les renvoie ici : saisir dans INES
  › Intégrations `MULTIPROSHOP_CJ_FORWARD_URL = https://multiproshop.com/webhooks/cj/message` et
  `MULTIPROSHOP_CJ_FORWARD_TOKEN = <CJ_WEBHOOK_TOKEN>` (envoyé en en-tête `X-CJ-Webhook-Token`, absent des journaux).
  Sans jeton, les webhooks sont acceptés avec un avertissement dans les logs ; avec, tout appel sans le bon
  jeton reçoit 403.
- **Sauvegarde** : `deploy/backup.sh` (pg_dump quotidien, 14 jours gardés dans `/home/ubuntu/multiproshop-backups`),
  en cron : `15 4 * * * /opt/multiproshop/deploy/backup.sh >> /home/ubuntu/multiproshop-backups/backup.log 2>&1`.
  Copie hors VPS : configurer un remote `rclone` puis `BACKUP_RCLONE_REMOTE=<remote>:<dossier>` dans `deploy/.env`.
  Un échec crée une alerte « Sauvegarde » dans l'admin et un e-mail aux administrateurs.
  `deploy/deploy.sh` sauvegarde la base avant chaque déploiement. Sauvegarde manuelle, si besoin :
  `docker exec ines-postgres pg_dump -U multiproshop -d multiproshop | gzip > /home/ubuntu/multiproshop-backups/avant_prNN_$(date -u +%Y%m%d_%H%M).sql.gz`.
  Restauration, après un arrêt des conteneurs web et worker : `gunzip -c <fichier> | docker exec -i ines-postgres psql -U multiproshop -d multiproshop`,
  sur une base vidée au préalable.
- **Cache** : ne jamais vider tout Redis, car il contient aussi le jeton CJ partagé avec INES. Pour rafraîchir une page,
  supprimer seulement sa clé `flask_cache_view//<chemin>`, par exemple `flask_cache_view//sitemap.xml`.
- **Journal** : ce qui a été fait en production (données modifiées, réglages, incidents) est tenu dans
  `docs/JOURNAL_EXPLOITATION.md`.
- **Alertes** : toute erreur 500 crée une notification admin (une par page et type d'erreur tant qu'elle n'est
  pas lue) ; les alertes « danger » (panier, paiement, commande CJ, sauvegarde) partent aussi par e-mail.
