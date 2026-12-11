# Lancer une boutique de niche (Recovia, Horane, Nuvoa, Patto, Odysa)

Les cinq boutiques sont prêtes dans le code : thème dans `vitrine/themes.py`, service `<code>-web` dans
`deploy/docker-compose.yml`, fiche dans l'admin MPS › Boutiques et vitrines (`/admin/vitrines/<code>`), avec
son type de boutique et ses types de produits. Elles utilisent la même application que Sérénis
(`vitrine/app.py`) : sélecteur couleur/taille, photo de la variante au clic, fiche complète.

Chaque service a son profil Compose : il ne démarre pas tant que son code n'est pas dans `COMPOSE_PROFILES`.
Un déploiement ordinaire ne lance donc rien de nouveau.

## Étapes (exemple : recovia)

1. **Produits** : dans `/admin/vitrines/recovia`, relire les brouillons et « Publier les brouillons ».
2. **Secrets**, dans `/opt/multiproshop/deploy/.env` sur le VPS :
   ```
   PARTNER_TOKEN_RECOVIA=<python3 -c "import secrets;print(secrets.token_urlsafe(32))">
   RECOVIA_SECRET_KEY=<autre valeur générée de la même façon>
   COMPOSE_PROFILES=recovia          # plusieurs : recovia,horane
   ```
3. **DNS** : enregistrement A `recovia` (sous `multiproshop.com`) vers l'IP du VPS, comme `serenis`.
4. **nginx** (nginx.conf d'INES, sur le modèle du bloc `serenis.multiproshop.com`) : un bloc `server` avec
   `server_name recovia.multiproshop.com;` et `proxy_pass http://recovia-web:8000;`, puis recharger ines-nginx.
5. **Certificat** :
   `sudo certbot certonly --webroot -w /opt/ines/certbot-webroot -d recovia.multiproshop.com --deploy-hook /opt/ines/scripts/certbot-custom-domain-hook.sh`
6. **Déployer** : `ssh ines-vps /opt/multiproshop/deploy/deploy.sh` démarre `recovia-web`.
7. **Vérifier** puis passer l'état à « En ligne » dans l'admin.

Calendrier prévu (notes du 23/11/2026) : Recovia 2-5 janvier 2027, Horane avant le 12 janvier
(Saint-Valentin), Nuvoa février-mars, Patto avril-mai, Odysa mai.
