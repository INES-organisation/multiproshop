# Lancer une boutique de niche

Boutiques prêtes dans le code : Kinova, Horane, Palto, Félyo, Odysa, puis (validées le 23/12/2026) Orvane,
Tablia, Ordena, Signéa, Soïa, Altika, Verdéa et Arenza. Chacune a son thème dans `vitrine/themes.py`, son service `<code>-web` dans
`deploy/docker-compose.yml` et sa fiche dans l'admin MPS › Boutiques et vitrines (`/admin/vitrines/<code>`), avec
son type de boutique et ses types de produits. Elles utilisent la même application que Sérénis
(`vitrine/app.py`) : sélecteur couleur/taille, photo de la variante au clic, fiche complète.

Chaque service a son profil Compose : il ne démarre pas tant que son code n'est pas dans `COMPOSE_PROFILES`.
Un déploiement ordinaire ne lance donc rien de nouveau.

## Étapes (exemple : kinova)

1. **Produits** : dans `/admin/vitrines/kinova`, relire les brouillons et « Publier les brouillons ».
2. **Secrets**, dans `/opt/multiproshop/deploy/.env` sur le VPS :
   ```
   PARTNER_TOKEN_KINOVA=<python3 -c "import secrets;print(secrets.token_urlsafe(32))">
   KINOVA_SECRET_KEY=<autre valeur générée de la même façon>
   COMPOSE_PROFILES=kinova          # plusieurs : kinova,horane
   ```
3. **DNS** : enregistrement A `kinova` (sous `multiproshop.com`) vers l'IP du VPS, comme `serenis`.
4. **nginx** (nginx.conf d'INES, sur le modèle du bloc `serenis.multiproshop.com`) : un bloc `server` avec
   `server_name kinova.multiproshop.com;` et `proxy_pass http://kinova-web:8000;`, puis recharger ines-nginx.
5. **Certificat** :
   `sudo certbot certonly --webroot -w /opt/ines/certbot-webroot -d kinova.multiproshop.com --deploy-hook /opt/ines/scripts/certbot-custom-domain-hook.sh`
6. **Déployer** : `ssh ines-vps /opt/multiproshop/deploy/deploy.sh` démarre `kinova-web`.
7. **Vérifier** puis passer l'état à « En ligne » dans l'admin.

Calendrier prévu (notes du 23/11/2026) : Kinova 2-5 janvier 2027, Horane avant le 12 janvier
(Saint-Valentin), Palto février-mars, Félyo avril-mai, Odysa mai.
