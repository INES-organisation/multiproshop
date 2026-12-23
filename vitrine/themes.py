"""Thèmes des boutiques : identité (couleurs, polices, logo) et textes propres à chaque niche.

Le même code sert toutes les boutiques MPS (vitrine/app.py) ; seul le thème change, choisi par le
code du projet (VITRINE_PROJECT) ou forcé par VITRINE_THEME. Les réglages de l'admin MPS (nom,
slogan, couleur d'accent, produit mis en avant, lots, délai) passent toujours avant le thème.

Une nouvelle boutique = une entrée de THEMES. Ce qui n'y figure pas reprend BASE.
Les textes peuvent contenir {name} : il est remplacé par le nom de la boutique.
"""

# Polices servies par Bunny Fonts (UE, aucune adresse IP conservée) : Google Fonts transmettait l'IP du
# visiteur à Google sans consentement (RGPD). Même API css2 ; l'axe opsz n'y existe pas, d'où wght seul.
FONTS_SERENIS = ('https://fonts.bunny.net/css2?family=Fraunces:wght@400;500;600&family=Inter:wght@400;500;600&display=swap')

BASE = {
    # Identité visuelle (celle de Sérénis, qui sert de modèle)
    'name': 'Boutique',
    'tagline': 'Une sélection MultiProShop',
    'color': '#e0975a',
    'hero': '',
    'delivery': '12-20',
    'lots': [],
    'fonts_href': FONTS_SERENIS,
    'serif': '"Fraunces",Georgia,"Times New Roman",serif',
    'sans': '"Inter",system-ui,-apple-system,"Segoe UI",sans-serif',
    'palette': {
        'night': '#16213a', 'night-2': '#22325a', 'dawn-soft': '#f3d9bf', 'sand': '#f6f1e9', 'sand-2': '#efe7da',
        'ink': '#1f2433', 'muted': '#626a7d', 'card': '#fff', 'line': '#e6ddcf', 'ok': '#3f7d5a',
        'dawn-hover': '#d88845', 'glow': 'rgba(224,151,90,.9)', 'glow-soft': 'rgba(224,151,90,.45)',
        'header-bg': 'rgba(246,241,233,.92)', 'shadow-ink': 'rgba(22,33,58,.25)',
        'on-dark': '#d5d9e6', 'on-dark-2': '#c9cfdd', 'on-dark-3': '#dfe3ee', 'footer-text': '#aab2c5',
        'hero-bg': 'linear-gradient(180deg,#121b31 0%,#1c2a4c 45%,#3d3f63 72%,#b9775a 100%)',
        'hero-glow': 'rgba(243,190,135,.55)',
    },
    'radius': '18px',
    'btn_radius': '99px',
    'card_ratio': '1',          # proportions des photos des cartes : 1 (carré) ou 4/5 (portrait, mode)
    'hero_style': 'dark',       # dark : dégradé sombre, texte puis photo ; light : fond clair, photo puis texte
    'search': True,             # champ de recherche dans l'en-tête
    'topbar_extra': '',         # message ajouté au bandeau du haut
    'stars': False,
    # Logo : {color} = couleur d'accent, {night} = couleur sombre
    'logo': ('<svg width="34" height="34" viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="16" '
             'fill="{night}"/><circle cx="32" cy="32" r="14" fill="{color}"/></svg>'),
    'favicon': ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='14' "
                "fill='{night}'/><circle cx='32' cy='32' r='14' fill='{color}'/></svg>"),

    # Textes
    'nav_lots': 'Sélections',
    'lots_anchor': 'selections',
    'lot_slug': 'selection',
    'lot_word': 'la sélection',
    'hero_eyebrow': 'Notre sélection',
    'hero_title': '{name}',
    'hero_lead': 'Des produits choisis un par un, livrés chez vous avec un numéro de suivi.',
    'hero_cta': 'Découvrir le produit vedette',
    'moments_title': 'Par où commencer',
    'lots_eyebrow': 'Nos sélections',
    'lots_title': "Tout ce qu'il faut, réuni pour vous",
    'lots_text': 'Des ensembles pensés pour aller bien ensemble. Vous choisissez les modèles, on ajoute tout au panier en une fois.',
    'lot_eyebrow': 'Sélection',
    'lot_button': 'Ajouter la sélection au panier',
    'lot_added': 'La sélection est dans votre panier',
    'lots_cta': 'Découvrir les sélections',
    'related_title': 'Complétez votre panier',
    'story': None,
    'newsletter_text': 'Recevez nos nouveautés et nos offres, une à deux fois par mois. Désinscription en un clic.',
    'footer_text': 'Une sélection de produits choisis pour vous.',
    'gift_note': '',
    'faq_extra': [],
    'product_extra': [],        # rubriques ajoutées à chaque fiche produit : [(titre, texte), …]
    # Nom affiché d'une catégorie MPS, par id : les catégories CJ (« Électroménager »…) ne parlent pas à la niche
    'category_names': {},
}

THEMES = {
    'serenis': {
        'name': 'Sérénis',
        'tagline': 'Le rituel du soir : sommeil, détente et cocooning',
        'hero': '21582',
        'stars': True,
        'lots': [
            {'name': 'Rituel du soir', 'text': 'Une lumière douce pour se lever, une brume légère et une lueur ambrée pour se coucher.',
             'ids': [20987, 20986, 21135]},
            {'name': 'Nuit étoilée', 'text': "Un ciel étoilé au plafond et une petite veilleuse pour s'endormir sans le noir complet.",
             'ids': [21093, 21143]},
            {'name': 'Cocon du dimanche', 'text': 'Plaid, coussin et couverture de sieste : tout pour ne plus quitter le canapé.',
             'ids': [20913, 20910, 20911]},
        ],
        'logo': ('<svg width="34" height="34" viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="16" '
                 'fill="#16213a"/><circle cx="32" cy="42" r="15" fill="{color}"/><rect x="0" y="42" width="64" height="22" '
                 'fill="#16213a"/><path d="M12 44h40" stroke="#f6f1e9" stroke-width="3" stroke-linecap="round"/><path '
                 'd="M32 18v-6M16.5 24.5l-4-4M47.5 24.5l4-4" stroke="{color}" stroke-width="3" stroke-linecap="round"/></svg>'),
        'favicon': ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='14' "
                    "fill='#16213a'/><path d='M14 42a18 18 0 0 1 36 0z' fill='#e0975a'/><path d='M10 46h44' "
                    "stroke='#f6f1e9' stroke-width='3' stroke-linecap='round'/></svg>"),
        'nav_lots': 'Rituels',
        'lots_anchor': 'rituels',
        'lot_slug': 'rituel',
        'lot_word': 'le rituel',
        'hero_eyebrow': 'Se réveiller en douceur',
        'hero_title': 'Des soirs plus calmes, des matins plus doux.',
        'hero_lead': ('Une lumière qui monte comme un lever de soleil, un ciel étoilé au plafond, un plaid qui sent le '
                      'dimanche. {name} réunit les objets qui aident à ralentir.'),
        'hero_cta': 'Découvrir notre coup de cœur',  # le produit vedette se change dans l'admin
        'moments_title': 'Trouvez votre façon de ralentir',
        'lots_eyebrow': 'Les rituels',
        'lot_eyebrow': 'Rituel',
        'lot_button': 'Ajouter le rituel au panier',
        'lot_added': 'Le rituel est dans votre panier',
        'lots_cta': 'Découvrir les rituels',
        'related_title': 'Complétez votre rituel',
        'story': {
            'eyebrow': 'Un soir {name}',
            'title': 'Trois gestes pour retrouver le calme',
            'text': ('Pas besoin de tout changer. Quelques habitudes simples suffisent souvent à rendre le coucher plus '
                     'doux et le réveil moins brutal.'),
            'steps': [
                ('Baisser la lumière', 'Une heure avant de dormir, remplacez le plafonnier par une lueur chaude : lampe de sel, veilleuse ou projecteur.'),
                ('Créer une ambiance', 'Une brume légère, un ciel étoilé, un plaid : le corps comprend que la journée est finie.'),
                ('Se réveiller avec la lumière', "Le réveil lumière éclaire peu à peu la chambre avant l'heure, comme un lever de soleil, même en plein hiver."),
            ],
        },
        'newsletter_text': 'Recevez nos idées de rituels, nos nouveautés et nos offres, une à deux fois par mois. Désinscription en un clic.',
        'footer_text': 'Des objets choisis pour ralentir le soir, mieux dormir et se réveiller en douceur.',
        'gift_note': '',  # saisonnier : « commandez avant le … » seulement quand la date tient encore
        'category_names': {2464: 'Veilleuses', 1324: 'Lampes de chevet', 2343: 'Humidificateurs et brumes',
                           2786: 'Réveils lumière', 2356: 'Lumières d\'ambiance'},
    },

    'horane': {
        'name': 'Horane',
        'tagline': 'La belle montre au prix honnête',
        'color': '#b8925a',
        'fonts_href': ('https://fonts.bunny.net/css2?family=Cormorant+Garamond:wght@500;600;700'
                       '&family=Inter:wght@400;500;600&display=swap'),
        'serif': '"Cormorant Garamond",Georgia,"Times New Roman",serif',
        'palette': {
            'night': '#141414', 'night-2': '#2a2723', 'dawn-soft': '#ecdcc2', 'sand': '#f7f4ee', 'sand-2': '#ece6db',
            'ink': '#1b1b1b', 'muted': '#66625c', 'card': '#fff', 'line': '#e3dccf', 'ok': '#3f7d5a',
            'dawn-hover': '#a37e47', 'glow': 'rgba(184,146,90,.85)', 'glow-soft': 'rgba(184,146,90,.4)',
            'header-bg': 'rgba(247,244,238,.92)', 'shadow-ink': 'rgba(20,20,20,.25)',
            'on-dark': '#d9d4cb', 'on-dark-2': '#cbc5ba', 'on-dark-3': '#e2ddd4', 'footer-text': '#a9a39a',
            'hero-bg': 'linear-gradient(160deg,#0f0f0f 0%,#1d1b19 55%,#3a3128 100%)',
            'hero-glow': 'rgba(212,175,110,.35)',
        },
        'radius': '6px',
        'btn_radius': '4px',
        'topbar_extra': 'Bracelets interchangeables',
        'product_extra': [
            ('Changer le bracelet', "Poussez la petite tige à attache rapide avec l'ongle, retirez le bracelet, enclenchez le "
             "nouveau. Vérifiez la largeur (18, 20 ou 22 mm) indiquée sur la fiche du bracelet."),
            ('Entretien', "Essuyez le boîtier avec un chiffon doux. Évitez le contact du bracelet cuir avec l'eau et le parfum."),
        ],
        'logo': ('<svg width="34" height="34" viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="10" '
                 'fill="#141414"/><circle cx="32" cy="32" r="19" fill="none" stroke="{color}" stroke-width="3"/>'
                 '<path d="M32 32V19M32 32l9 5" stroke="#f7f4ee" stroke-width="3" stroke-linecap="round"/>'
                 '<circle cx="32" cy="32" r="2.6" fill="{color}"/></svg>'),
        'favicon': ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='10' "
                    "fill='#141414'/><circle cx='32' cy='32' r='19' fill='none' stroke='#b8925a' stroke-width='4'/>"
                    "<path d='M32 32V19M32 32l9 5' stroke='#f7f4ee' stroke-width='4' stroke-linecap='round'/></svg>"),
        'nav_lots': 'Coffrets',
        'lots_anchor': 'coffrets',
        'lot_slug': 'coffret',
        'lot_word': 'le coffret',
        'hero_eyebrow': 'Montres minimalistes · bracelets interchangeables',
        'hero_title': 'Une belle montre, sans payer la marque.',
        'hero_lead': ('Des cadrans sobres, des bracelets qui se changent en quelques secondes, des coffrets à offrir. '
                      '{name} vend ses montres au prix qu\'elles valent, et dit ce qu\'il y a dedans.'),
        'hero_cta': 'Découvrir la montre',
        'moments_title': 'Trouvez votre style',
        'lots_eyebrow': 'Les coffrets',
        'lots_title': 'Prêts à offrir',
        'lots_text': ('Une montre et ses bracelets, réunis pour aller ensemble. Vous choisissez les modèles, '
                      'on ajoute tout au panier en une fois.'),
        'lot_eyebrow': 'Coffret',
        'lot_button': 'Ajouter le coffret au panier',
        'lot_added': 'Le coffret est dans votre panier',
        'lots_cta': 'Découvrir les coffrets',
        'related_title': 'Pour aller avec',
        'story': {
            'eyebrow': 'Pourquoi {name}',
            'title': 'Le juste prix, expliqué',
            'text': ("Une montre n'a pas besoin de coûter 150 € pour être belle. Nous choisissons des modèles sobres, "
                     "nous décrivons honnêtement ce qu'ils sont et nous les vendons au prix qu'ils valent."),
            'steps': [
                ('Un cadran qui va avec tout', 'Des lignes simples, sans logo voyant : du jean au costume, la même montre suit.'),
                ('Un bracelet pour chaque jour', 'Les bracelets à attache rapide se changent en quelques secondes et sans outil : un cadran, plusieurs styles.'),
                ('Ce qui est écrit est vrai', 'Mouvement, matériaux, résistance à l\'eau : chaque fiche dit ce que la montre est, sans en rajouter.'),
            ],
        },
        'newsletter_text': 'Recevez nos nouveaux modèles, nos idées cadeaux et nos offres, une à deux fois par mois. Désinscription en un clic.',
        'footer_text': 'Des montres sobres et des bracelets interchangeables, vendus au prix qu\'ils valent.',
        'gift_note': 'Pour un cadeau, tenez compte de ce délai : pour la Saint-Valentin, commandez avant la fin janvier.',
        'faq_extra': [
            ('Ma montre est-elle étanche ?',
             "Nos montres résistent aux éclaboussures et à la pluie. Retirez-la pour vous doucher, nager ou plonger, "
             "quelle que soit l'indication gravée au dos."),
            ('Comment changer le bracelet ?',
             "La plupart de nos bracelets ont une attache rapide : poussez la petite tige sur le côté avec l'ongle, "
             "retirez le bracelet et enclenchez le nouveau. Chaque fiche indique la largeur (18, 20 ou 22 mm) : "
             "choisissez celle de votre montre."),
            ('Quelle garantie ?',
             "Comme tout achat en France, votre montre bénéficie de la garantie légale de conformité de deux ans. "
             "En cas de souci, écrivez-nous avec votre numéro de commande."),
        ],
    },

    'kinova': {
        'name': 'Kinova',
        'tagline': 'Récupération, posture et mobilité à la maison',
        'color': '#2bb38a',
        'fonts_href': 'https://fonts.bunny.net/css2?family=Manrope:wght@500;600;700;800&family=Inter:wght@400;500;600&display=swap',
        'serif': '"Manrope",system-ui,sans-serif',
        'palette': {
            'night': '#1e2a33', 'night-2': '#2c3b47', 'dawn-soft': '#d4f1e6', 'sand': '#f5f8f7', 'sand-2': '#e8efed',
            'ink': '#1b2329', 'muted': '#5c6a73', 'card': '#fff', 'line': '#dbe4e1', 'ok': '#2f7d5a',
            'dawn-hover': '#21987a', 'glow': 'rgba(43,179,138,.75)', 'glow-soft': 'rgba(43,179,138,.35)',
            'header-bg': 'rgba(245,248,247,.92)', 'shadow-ink': 'rgba(30,42,51,.22)',
            'on-dark': '#cfdbe0', 'on-dark-2': '#c2d0d6', 'on-dark-3': '#dbe6ea', 'footer-text': '#9fb0b8',
            'hero-bg': 'linear-gradient(150deg,#16212a 0%,#1e2a33 50%,#24453f 100%)',
            'hero-glow': 'rgba(43,179,138,.35)',
        },
        'radius': '14px',
        'btn_radius': '12px',
        'hero_style': 'light',
        'topbar_extra': 'Sans appli, sans abonnement',
        'product_extra': [
            ("Précautions d'usage", "Produit de confort, pas un dispositif médical. Commencez doucement, n'appuyez jamais "
             "sur une zone douloureuse, une articulation ou un os. En cas de doute, de blessure ou de grossesse, "
             "demandez l'avis d'un professionnel de santé."),
        ],
        'logo': ('<svg width="34" height="34" viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="14" '
                 'fill="{night}"/><path d="M14 38c8-14 14 6 22-8s10-6 14-4" fill="none" stroke="{color}" stroke-width="5" '
                 'stroke-linecap="round" stroke-linejoin="round"/><circle cx="46" cy="22" r="4" fill="#f5f8f7"/></svg>'),
        'favicon': ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='14' "
                    "fill='#1e2a33'/><path d='M14 38c8-14 14 6 22-8s10-6 14-4' fill='none' stroke='#2bb38a' "
                    "stroke-width='6' stroke-linecap='round'/></svg>"),
        'nav_lots': 'Kits',
        'lots_anchor': 'kits',
        'lot_slug': 'kit',
        'lot_word': 'le kit',
        'hero_eyebrow': 'Récupération · posture · mobilité',
        'hero_title': 'Ton corps te dit merci.',
        'hero_lead': ('Dix minutes de récupération après le sport, un dos mieux installé au bureau : {name} réunit le '
                      'matériel simple qui fait du bien, à utiliser chez soi.'),
        'hero_cta': 'Découvrir le produit',
        'moments_title': 'Que cherches-tu ?',
        'lots_eyebrow': 'Les kits',
        'lots_title': 'Tout pour ta routine',
        'lots_text': 'Des kits pensés pour aller ensemble. Tu choisis les modèles, on ajoute tout au panier en une fois.',
        'lot_eyebrow': 'Kit',
        'lot_button': 'Ajouter le kit au panier',
        'lot_added': 'Le kit est dans ton panier',
        'lots_cta': 'Découvrir les kits',
        'related_title': 'Pour compléter ta routine',
        'story': {
            'eyebrow': 'La routine {name}',
            'title': 'Trois habitudes, dix minutes par jour',
            'text': "Pas besoin d'une salle de sport. Quelques gestes réguliers suffisent souvent à se sentir moins raide et mieux installé.",
            'steps': [
                ('Bouger un peu, souvent', 'Deux minutes de mobilité toutes les heures, avec une bande ou une corde, valent mieux qu\'une longue séance par semaine.'),
                ('Relâcher après l\'effort', 'Rouleau, balle ou pistolet de massage : quelques minutes sur les muscles travaillés, sans forcer.'),
                ('Bien s\'installer', 'Un coussin lombaire et un écran à hauteur des yeux changent la journée de travail.'),
            ],
        },
        'newsletter_text': 'Reçois nos routines de 5 minutes, nos nouveautés et nos offres, une à deux fois par mois. Désinscription en un clic.',
        'footer_text': 'Du matériel simple pour récupérer, mieux se tenir et bouger, à la maison comme au bureau.',
        'gift_note': '',
        'faq_extra': [
            ('Ces produits soignent-ils les douleurs ?',
             "Non. Ce sont des produits de confort et de bien-être, pas des dispositifs médicaux. En cas de douleur "
             "persistante, de blessure ou de grossesse, demandez l'avis d'un professionnel de santé avant de les utiliser."),
            ('Quelle garantie ?',
             "Comme tout achat en France, vous bénéficiez de la garantie légale de conformité de deux ans. "
             "En cas de souci, écrivez-nous avec votre numéro de commande."),
        ],
    },

    'palto': {
        'name': 'Palto',
        'tagline': 'Le confort, en grand',
        'color': '#7a8450',
        'fonts_href': 'https://fonts.bunny.net/css2?family=DM+Serif+Display&family=Inter:wght@400;500;600&display=swap',
        'serif': '"DM Serif Display",Georgia,serif',
        'palette': {
            'night': '#2e2b26', 'night-2': '#3d3a33', 'dawn-soft': '#e5e6d2', 'sand': '#f6f2ea', 'sand-2': '#ebe4d6',
            'ink': '#2a2723', 'muted': '#6b665d', 'card': '#fffdf9', 'line': '#e3dccd', 'ok': '#5d7a45',
            'dawn-hover': '#66703f', 'glow': 'rgba(122,132,80,.7)', 'glow-soft': 'rgba(122,132,80,.35)',
            'header-bg': 'rgba(246,242,234,.92)', 'shadow-ink': 'rgba(46,43,38,.2)',
            'on-dark': '#ddd7cb', 'on-dark-2': '#cfc8ba', 'on-dark-3': '#e6e0d5', 'footer-text': '#aaa395',
            'hero-bg': 'linear-gradient(160deg,#2e2b26 0%,#4a4636 60%,#7a7552 100%)',
            'hero-glow': 'rgba(229,214,180,.35)',
        },
        'radius': '4px',
        'btn_radius': '2px',
        'card_ratio': '4/5',
        'hero_style': 'light',
        'topbar_extra': 'Guide des tailles sur chaque fiche',
        'product_extra': [
            ('Guide des tailles', "Coupe oversize : prenez votre taille habituelle pour le look des photos, une taille en "
             "dessous pour une coupe simplement décontractée. Les mesures à plat de chaque taille sont dans la "
             "description ; comparez-les avec un vêtement que vous aimez porter."),
            ('Entretien', "Lavage à 30 °C, à l'envers, sans sèche-linge, pour garder la forme et la couleur."),
        ],
        'logo': ('<svg width="34" height="34" viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="8" '
                 'fill="{night}"/><path d="M16 26c0-8 32-8 32 0 6 0 6 12 0 12H16c-6 0-6-12 0-12z" fill="#f6f2ea"/>'
                 '<path d="M22 46h20" stroke="{color}" stroke-width="4" stroke-linecap="round"/></svg>'),
        'favicon': ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='8' "
                    "fill='#2e2b26'/><path d='M16 26c0-8 32-8 32 0 6 0 6 12 0 12H16c-6 0-6-12 0-12z' fill='#f6f2ea'/></svg>"),
        'nav_lots': 'Ensembles',
        'lots_anchor': 'ensembles',
        'lot_slug': 'ensemble',
        'lot_word': "l'ensemble",
        'hero_eyebrow': 'Oversize · loungewear · couleurs neutres',
        'hero_title': 'Le confort, en grand.',
        'hero_lead': ('Des coupes amples dans des tissus épais, en sable, olive et ardoise. Chez {name}, tout est '
                      'oversize : une coupe qui pardonne, et les mesures de chaque pièce sur sa fiche.'),
        'hero_cta': 'Découvrir la pièce',
        'moments_title': 'Trouvez votre pièce',
        'lots_eyebrow': 'Les ensembles',
        'lots_title': 'Assortis, prêts à porter',
        'lots_text': 'Des pièces qui vont ensemble. Vous choisissez tailles et couleurs, on ajoute tout au panier en une fois.',
        'lot_eyebrow': 'Ensemble',
        'lot_button': "Ajouter l'ensemble au panier",
        'lot_added': "L'ensemble est dans votre panier",
        'lots_cta': 'Découvrir les ensembles',
        'related_title': 'Pour aller avec',
        'story': {
            'eyebrow': 'Comment choisir sa taille',
            'title': 'Oversize, mais pas au hasard',
            'text': 'Une coupe ample pardonne beaucoup. Pour être sûr, comparez avec un vêtement que vous aimez porter.',
            'steps': [
                ('Prenez votre taille habituelle', "Pour le look des photos, gardez votre taille. Une taille en dessous donne une coupe simplement décontractée."),
                ('Comparez avec un vêtement à vous', 'Mesurez à plat la largeur et la longueur d\'un sweat que vous aimez, puis comparez avec le guide de la fiche.'),
                ('Regardez le mannequin', 'Chaque fiche indique sa taille et la taille portée, pour voir le tombé réel.'),
            ],
        },
        'newsletter_text': 'Recevez nos nouvelles pièces, nos idées de tenues et nos offres, une à deux fois par mois. Désinscription en un clic.',
        'footer_text': 'Des basiques amples et épais, aux couleurs neutres, pour être bien toute la journée.',
        'gift_note': '',
        'faq_extra': [
            ('Et si la taille ne va pas ?',
             "Vous avez 14 jours après réception pour nous retourner l'article, non porté et avec son étiquette. "
             "Écrivez-nous avec votre numéro de commande : nous vous indiquons la marche à suivre."),
            ('Comment laver mes vêtements ?',
             "À 30 °C, à l'envers, sans sèche-linge : c'est ce qui garde le mieux la forme et la couleur. "
             "Les consignes exactes sont sur l'étiquette de chaque pièce."),
        ],
    },

    'felyo': {
        'name': 'Félyo',
        'tagline': 'Pour vos petits félins, et tous vos animaux',
        'color': '#c8643b',
        'fonts_href': 'https://fonts.bunny.net/css2?family=Fredoka:wght@500;600;700&family=Inter:wght@400;500;600&display=swap',
        'serif': '"Fredoka",system-ui,sans-serif',
        'palette': {
            'night': '#3b3a35', 'night-2': '#4b4a44', 'dawn-soft': '#f6dccd', 'sand': '#fbf6ee', 'sand-2': '#f1e9dc',
            'ink': '#2d2c28', 'muted': '#6c6a62', 'card': '#fff', 'line': '#eadfce', 'ok': '#6f8f6a',
            'dawn-hover': '#b0552f', 'glow': 'rgba(200,100,59,.7)', 'glow-soft': 'rgba(200,100,59,.35)',
            'header-bg': 'rgba(251,246,238,.92)', 'shadow-ink': 'rgba(59,58,53,.2)',
            'on-dark': '#e2ddd3', 'on-dark-2': '#d6d0c4', 'on-dark-3': '#ebe6dd', 'footer-text': '#b2ac9f',
            'hero-bg': 'linear-gradient(160deg,#3b3a35 0%,#55604f 60%,#8fa58a 100%)',
            'hero-glow': 'rgba(246,220,205,.4)',
        },
        'radius': '22px',
        'hero_style': 'light',
        'topbar_extra': 'Pensé pour les chats et leurs amis',
        'product_extra': [
            ('Sécurité', "Surveillez votre animal quand il découvre un nouvel accessoire. Rangez les jouets à plumes ou à "
             "ficelle après le jeu et remplacez un jouet abîmé."),
        ],
        'logo': ('<svg width="34" height="34" viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="18" '
                 'fill="{color}"/><circle cx="32" cy="40" r="10" fill="#fbf6ee"/><circle cx="19" cy="27" r="5" fill="#fbf6ee"/>'
                 '<circle cx="27" cy="19" r="5" fill="#fbf6ee"/><circle cx="37" cy="19" r="5" fill="#fbf6ee"/>'
                 '<circle cx="45" cy="27" r="5" fill="#fbf6ee"/></svg>'),
        'favicon': ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='18' "
                    "fill='#c8643b'/><circle cx='32' cy='40' r='10' fill='#fbf6ee'/><circle cx='19' cy='27' r='5' fill='#fbf6ee'/>"
                    "<circle cx='27' cy='19' r='5' fill='#fbf6ee'/><circle cx='37' cy='19' r='5' fill='#fbf6ee'/>"
                    "<circle cx='45' cy='27' r='5' fill='#fbf6ee'/></svg>"),
        'nav_lots': 'Kits',
        'lots_anchor': 'kits',
        'lot_slug': 'kit',
        'lot_word': 'le kit',
        'hero_eyebrow': 'Pour les petits félins (et tous les animaux de la maison)',
        'hero_title': 'Un chat heureux, un canapé intact.',
        'hero_lead': ('Une fontaine qui donne envie de boire, un griffoir plus tentant que le canapé, une brosse qui '
                      'retient les poils : {name} choisit des accessoires beaux et qui règlent de vrais petits problèmes.'),
        'hero_cta': 'Découvrir le produit',
        'moments_title': 'Par quoi commencer',
        'lots_eyebrow': 'Les kits',
        'lots_title': 'Bien équipé dès le premier jour',
        'lots_text': 'Des kits pensés pour aller ensemble. Vous choisissez les modèles, on ajoute tout au panier en une fois.',
        'lot_eyebrow': 'Kit',
        'lot_button': 'Ajouter le kit au panier',
        'lot_added': 'Le kit est dans votre panier',
        'lots_cta': 'Découvrir les kits',
        'related_title': 'Il va aussi adorer',
        'story': {
            'eyebrow': 'Les conseils {name}',
            'title': 'Trois petites choses qui changent tout',
            'text': 'Un chat a des besoins simples. Les satisfaire évite souvent les griffes sur le canapé et les poils partout.',
            'steps': [
                ("Lui donner envie de boire", "Beaucoup de chats préfèrent l'eau qui bouge : une fontaine, avec un filtre changé chaque mois."),
                ('Lui offrir un endroit à griffer', 'Placé près de son coin préféré, un griffoir devient plus tentant que le canapé.'),
                ('Le brosser un peu, souvent', 'Deux minutes par jour en période de mue, et beaucoup moins de poils dans la maison.'),
            ],
        },
        'newsletter_text': 'Recevez nos conseils, nos nouveautés et un rappel quand il faut changer le filtre de la fontaine. Désinscription en un clic.',
        'footer_text': 'Des accessoires beaux et malins, choisis pour la vie de tous les jours avec un chat.',
        'gift_note': '',
        'faq_extra': [
            ('Ces jouets sont-ils sans danger ?',
             "Nous évitons les petites pièces qui se détachent. Surveillez toujours votre animal quand il joue, et "
             "rangez les jouets à plumes ou à ficelle après la séance."),
        ],
    },

    'odysa': {
        'name': 'Odysa',
        'tagline': 'Voyager en cabine, malin',
        'color': '#c96b4b',
        'fonts_href': 'https://fonts.bunny.net/css2?family=Fraunces:wght@500;600&family=Inter:wght@400;500;600&display=swap',
        'palette': {
            'night': '#1c2b44', 'night-2': '#273a5a', 'dawn-soft': '#f4d6c8', 'sand': '#f7f1e6', 'sand-2': '#ede3d2',
            'ink': '#1d2433', 'muted': '#5f6878', 'card': '#fff', 'line': '#e5dac7', 'ok': '#3f7d5a',
            'dawn-hover': '#b25a3c', 'glow': 'rgba(201,107,75,.75)', 'glow-soft': 'rgba(201,107,75,.38)',
            'header-bg': 'rgba(247,241,230,.92)', 'shadow-ink': 'rgba(28,43,68,.22)',
            'on-dark': '#d4dae6', 'on-dark-2': '#c6cedd', 'on-dark-3': '#dde3ee', 'footer-text': '#a7b1c4',
            'hero-bg': 'linear-gradient(170deg,#14223a 0%,#1c2b44 50%,#2f5b7a 85%,#c99a6b 100%)',
            'hero-glow': 'rgba(244,214,200,.4)',
        },
        'radius': '14px',
        'btn_radius': '10px',
        'topbar_extra': 'Pensé pour le bagage cabine',
        'product_extra': [
            ('Dimensions et cabine', "Les dimensions exactes sont dans la description. Les règles de bagage cabine "
             "changent d'une compagnie à l'autre : vérifiez-les avant le départ."),
        ],
        'logo': ('<svg width="34" height="34" viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="14" '
                 'fill="{night}"/><rect x="20" y="20" width="24" height="30" rx="5" fill="none" stroke="#f7f1e6" '
                 'stroke-width="3.5"/><path d="M27 20v-5h10v5" fill="none" stroke="#f7f1e6" stroke-width="3.5"/>'
                 '<path d="M20 34h24" stroke="{color}" stroke-width="3.5"/></svg>'),
        'favicon': ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='14' "
                    "fill='#1c2b44'/><rect x='20' y='20' width='24' height='30' rx='5' fill='none' stroke='#f7f1e6' "
                    "stroke-width='4'/><path d='M20 34h24' stroke='#c96b4b' stroke-width='4'/></svg>"),
        'nav_lots': 'Kits',
        'lots_anchor': 'kits',
        'lot_slug': 'kit',
        'lot_word': 'le kit',
        'hero_eyebrow': 'Organisation cabine · confort en vol',
        'hero_title': 'Tout en cabine. Zéro frais de bagage.',
        'hero_lead': ('Des cubes qui rangent, des sacs qui compressent, un oreiller qui tient le cou : {name} réunit '
                      'ce qui permet de partir une semaine avec un seul bagage cabine.'),
        'hero_cta': 'Découvrir le produit',
        'moments_title': 'Préparez votre départ',
        'lots_eyebrow': 'Les kits',
        'lots_title': 'Prêts pour le départ',
        'lots_text': 'Des kits pensés pour aller ensemble. Vous choisissez les modèles, on ajoute tout au panier en une fois.',
        'lot_eyebrow': 'Kit',
        'lot_button': 'Ajouter le kit au panier',
        'lot_added': 'Le kit est dans votre panier',
        'lots_cta': 'Découvrir les kits',
        'related_title': 'À glisser dans la valise',
        'story': {
            'eyebrow': 'La méthode {name}',
            'title': 'Une semaine dans un bagage cabine',
            'text': "Ce n'est pas une question de taille de valise, mais de rangement.",
            'steps': [
                ('Un cube par usage', 'Hauts, bas, sous-vêtements : chaque cube a sa place et se retrouve sans tout vider.'),
                ('Compresser le volumineux', 'Pulls et vestes prennent deux fois moins de place dans un sac de compression.'),
                ("Garder l'essentiel à portée", 'Papiers, câbles et trousse de toilette dans des pochettes faciles à sortir au contrôle.'),
            ],
        },
        'newsletter_text': 'Recevez notre liste de bagage cabine, nos astuces et nos offres, une à deux fois par mois. Désinscription en un clic.',
        'footer_text': 'Des accessoires légers pour voyager en cabine, mieux rangé et plus serein.',
        'gift_note': 'Pour un départ en vacances, tenez compte de ce délai et commandez au moins trois semaines avant.',
        'faq_extra': [
            ('Vos produits respectent-ils les dimensions cabine ?',
             "Les cubes et pochettes se glissent dans tous les bagages cabine. Les dimensions exactes sont sur chaque "
             "fiche : vérifiez celles autorisées par votre compagnie, elles changent de l'une à l'autre."),
        ],
    },
    # Boutiques validées le 23/12/2026 (étude « Boutiques de niche potentielles ») : thème et service
    # <code>-web prêts ; produits à sélectionner avec scripts/vitrines/<code>.json.
    'orvane': {
        'name': 'Orvane',
        'tagline': 'Le bijou de tous les jours, qui ne noircit pas',
        'color': '#a8813f',
        'fonts_href': ('https://fonts.bunny.net/css2?family=Bodoni+Moda:wght@500;600'
                       '&family=Inter:wght@400;500;600&display=swap'),
        'serif': '"Bodoni Moda",Georgia,"Times New Roman",serif',
        'palette': {
            'night': '#2c352f', 'night-2': '#3b463f', 'dawn-soft': '#efe2c8', 'sand': '#faf6ef', 'sand-2': '#f0e9dc',
            'ink': '#24292a', 'muted': '#676b66', 'card': '#fff', 'line': '#e8e0d0', 'ok': '#4f7a5a',
            'dawn-hover': '#8f6d33', 'glow': 'rgba(168,129,63,.7)', 'glow-soft': 'rgba(168,129,63,.32)',
            'header-bg': 'rgba(250,246,239,.92)', 'shadow-ink': 'rgba(44,53,47,.2)',
            'on-dark': '#dcdfd8', 'on-dark-2': '#cfd3cb', 'on-dark-3': '#e6e8e2', 'footer-text': '#a9afa6',
            'hero-bg': 'linear-gradient(160deg,#252d28 0%,#3b463f 60%,#8a7a55 100%)',
            'hero-glow': 'rgba(239,226,200,.4)',
        },
        'radius': '3px',
        'btn_radius': '2px',
        'card_ratio': '4/5',
        'hero_style': 'light',
        'topbar_extra': 'Acier inoxydable, hypoallergénique',
        'product_extra': [
            ('Matière', "Acier inoxydable 316L, doré à l'or fin pour les modèles dorés : il ne noircit pas et ne "
             "laisse pas de trace verte sur la peau. La composition exacte est dans la description."),
            ('Entretien', "Retirez vos bijoux pour la piscine et la mer. Essuyez-les avec un chiffon doux et rangez-les "
             "à part, dans leur pochette, pour éviter les rayures."),
        ],
        'logo': ('<svg width="34" height="34" viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="8" '
                 'fill="{night}"/><circle cx="32" cy="34" r="14" fill="none" stroke="{color}" stroke-width="3.5"/>'
                 '<path d="M26 18l6-6 6 6-6 6z" fill="#faf6ef"/></svg>'),
        'favicon': ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='8' "
                    "fill='#2c352f'/><circle cx='32' cy='34' r='14' fill='none' stroke='#a8813f' stroke-width='4.5'/>"
                    "<path d='M26 18l6-6 6 6-6 6z' fill='#faf6ef'/></svg>"),
        'nav_lots': 'Écrins',
        'lots_anchor': 'ecrins',
        'lot_slug': 'ecrin',
        'lot_word': "l'écrin",
        'hero_eyebrow': 'Bijoux en acier · dorés à l\'or fin · prêts à offrir',
        'hero_title': 'Le bijou que vous ne quittez plus.',
        'hero_lead': ('Des créoles, des chaînes fines et des initiales qui se portent tous les jours, sous la douche '
                      'comme au bureau. {name} choisit l\'acier inoxydable : il brille longtemps et ne noircit pas.'),
        'hero_cta': 'Découvrir le bijou',
        'moments_title': 'Trouvez votre style',
        'lots_eyebrow': 'Les écrins',
        'lots_title': 'Des bijoux qui vont ensemble',
        'lots_text': 'Des pièces pensées pour se superposer. Vous choisissez les modèles, on ajoute tout au panier en une fois.',
        'lot_eyebrow': 'Écrin',
        'lot_button': "Ajouter l'écrin au panier",
        'lot_added': "L'écrin est dans votre panier",
        'lots_cta': 'Découvrir les écrins',
        'related_title': 'À porter avec',
        'story': {
            'eyebrow': 'Pourquoi {name}',
            'title': 'Briller longtemps, sans y penser',
            'text': "Un bijou de tous les jours doit supporter la vraie vie : l'eau, le parfum, les journées longues.",
            'steps': [
                ("L'acier plutôt que le laiton", "L'acier inoxydable 316L ne s'oxyde pas et convient aux peaux sensibles."),
                ('Un doré qui tient', "Le doré est déposé à l'or fin sous vide (PVD), bien plus résistant qu'un simple placage."),
                ('Superposer sans se tromper', 'Nos pièces sont pensées pour se porter ensemble : deux chaînes, trois créoles, une initiale.'),
            ],
        },
        'newsletter_text': 'Recevez nos nouveautés, nos idées cadeaux et nos offres, une à deux fois par mois. Désinscription en un clic.',
        'footer_text': "Des bijoux en acier inoxydable, dorés à l'or fin, à porter tous les jours.",
        'gift_note': '',
        'faq_extra': [
            ('Mes bijoux vont-ils noircir ?',
             "Non : l'acier inoxydable ne s'oxyde pas comme le laiton ou l'argent. Évitez seulement le chlore de la "
             "piscine et les produits abrasifs, qui peuvent ternir le doré avec le temps."),
            ('Puis-je les porter si ma peau est sensible ?',
             "L'acier 316L est celui des bijoux de piercing : il convient à la plupart des peaux sensibles. Chaque "
             "fiche indique la matière exacte."),
            ('Quelle taille de bague choisir ?',
             "Nos bagues sont ajustables : elles s'ouvrent légèrement pour s'adapter à votre doigt, sans outil."),
        ],
    },

    'tablia': {
        'name': 'Tablia',
        'tagline': 'Le café du dimanche, tous les jours',
        'color': '#8a5a3b',
        'fonts_href': 'https://fonts.bunny.net/css2?family=Young+Serif&family=Inter:wght@400;500;600&display=swap',
        'serif': '"Young Serif",Georgia,serif',
        'palette': {
            'night': '#2a201b', 'night-2': '#3a2d26', 'dawn-soft': '#ecd9c6', 'sand': '#f8f3ec', 'sand-2': '#eee5d8',
            'ink': '#271f1a', 'muted': '#6d625a', 'card': '#fffdf9', 'line': '#e7dccd', 'ok': '#5d7a45',
            'dawn-hover': '#744a30', 'glow': 'rgba(138,90,59,.65)', 'glow-soft': 'rgba(138,90,59,.3)',
            'header-bg': 'rgba(248,243,236,.92)', 'shadow-ink': 'rgba(42,32,27,.22)',
            'on-dark': '#e0d6cc', 'on-dark-2': '#d2c6ba', 'on-dark-3': '#e9e1d8', 'footer-text': '#b1a497',
            'hero-bg': 'linear-gradient(160deg,#1f1814 0%,#3a2d26 55%,#8a5a3b 100%)',
            'hero-glow': 'rgba(236,217,198,.35)',
        },
        'radius': '16px',
        'btn_radius': '99px',
        'topbar_extra': 'Café, thé et apéro maison',
        'product_extra': [
            ('Contact alimentaire', "Les pièces en contact avec les aliments ou les boissons sont prévues pour cet usage. "
             "Lavez-les avant la première utilisation ; la description précise si elles passent au lave-vaisselle."),
        ],
        'logo': ('<svg width="34" height="34" viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="16" '
                 'fill="{night}"/><path d="M16 26h26v10a13 13 0 0 1-26 0z" fill="#f8f3ec"/><path d="M42 29h4a5 5 0 0 1 0 10h-4" '
                 'fill="none" stroke="#f8f3ec" stroke-width="3.5"/><path d="M24 12c-3 4 3 6 0 10M33 12c-3 4 3 6 0 10" '
                 'fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round"/></svg>'),
        'favicon': ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='16' "
                    "fill='#2a201b'/><path d='M16 26h26v10a13 13 0 0 1-26 0z' fill='#f8f3ec'/><path d='M42 29h4a5 5 0 0 1 0 10h-4' "
                    "fill='none' stroke='#f8f3ec' stroke-width='4'/></svg>"),
        'nav_lots': 'Coffrets',
        'lots_anchor': 'coffrets',
        'lot_slug': 'coffret',
        'lot_word': 'le coffret',
        'hero_eyebrow': 'Café, thé et art de recevoir',
        'hero_title': 'Un vrai bon café, à la maison.',
        'hero_lead': ('Un moulin qui sent le grain frais, une mousse de lait en dix secondes, une planche pour '
                      'l\'apéro : {name} réunit les objets qui donnent envie de prendre son temps, et de recevoir.'),
        'hero_cta': 'Découvrir le produit',
        'moments_title': 'Que voulez-vous préparer ?',
        'lots_eyebrow': 'Les coffrets',
        'lots_title': 'Tout pour bien commencer',
        'lots_text': 'Des objets pensés pour aller ensemble. Vous choisissez les modèles, on ajoute tout au panier en une fois.',
        'lot_eyebrow': 'Coffret',
        'lot_button': 'Ajouter le coffret au panier',
        'lot_added': 'Le coffret est dans votre panier',
        'lots_cta': 'Découvrir les coffrets',
        'related_title': 'Pour aller avec',
        'story': {
            'eyebrow': 'La méthode {name}',
            'title': 'Trois gestes pour un meilleur café',
            'text': "Pas besoin d'une machine à mille euros. Le goût se joue surtout sur la fraîcheur et la mesure.",
            'steps': [
                ('Moudre au dernier moment', 'Un café moulu juste avant garde ses arômes ; un moulin manuel suffit.'),
                ('Peser plutôt que deviner', 'Environ 15 g de café pour 250 ml d\'eau : une balance avec minuteur rend chaque tasse régulière.'),
                ("Soigner l'eau", "Une eau à 92-96 °C, versée lentement en cercles, fait toute la différence en filtre."),
            ],
        },
        'newsletter_text': 'Recevez nos recettes, nos idées pour recevoir et nos offres, une à deux fois par mois. Désinscription en un clic.',
        'footer_text': "Des objets pour le café, le thé et l'apéro, choisis pour bien recevoir à la maison.",
        'gift_note': 'Pour un cadeau de Noël, tenez compte de ce délai et commandez avant fin novembre.',
        'faq_extra': [
            ('Les produits passent-ils au lave-vaisselle ?',
             "Cela dépend de la matière : verre et inox en général oui, bois et moulins non. Chaque fiche le précise."),
            ('Quelle garantie ?',
             "Comme tout achat en France, vous bénéficiez de la garantie légale de conformité de deux ans. "
             "En cas de souci, écrivez-nous avec votre numéro de commande."),
        ],
    },

    'ordena': {
        'name': 'Ordena',
        'tagline': 'Une maison rangée en un week-end',
        'color': '#3f7f8c',
        'fonts_href': 'https://fonts.bunny.net/css2?family=Outfit:wght@500;600;700&family=Inter:wght@400;500;600&display=swap',
        'serif': '"Outfit",system-ui,sans-serif',
        'palette': {
            'night': '#263238', 'night-2': '#34434a', 'dawn-soft': '#d6eaee', 'sand': '#f7f6f3', 'sand-2': '#ecebe5',
            'ink': '#222a2e', 'muted': '#5f6a6f', 'card': '#fff', 'line': '#e2e1da', 'ok': '#3f7d5a',
            'dawn-hover': '#336a75', 'glow': 'rgba(63,127,140,.65)', 'glow-soft': 'rgba(63,127,140,.3)',
            'header-bg': 'rgba(247,246,243,.92)', 'shadow-ink': 'rgba(38,50,56,.2)',
            'on-dark': '#d3dcdf', 'on-dark-2': '#c5d0d4', 'on-dark-3': '#dfe6e8', 'footer-text': '#9fadb2',
            'hero-bg': 'linear-gradient(160deg,#1d262b 0%,#34434a 60%,#c27a5a 100%)',
            'hero-glow': 'rgba(214,234,238,.35)',
        },
        'radius': '10px',
        'btn_radius': '8px',
        'hero_style': 'light',
        'topbar_extra': 'Sans perçage pour la plupart',
        'product_extra': [
            ('Dimensions', "Les dimensions exactes sont dans la description : mesurez votre tiroir, votre placard ou "
             "votre étagère avant de commander."),
        ],
        'logo': ('<svg width="34" height="34" viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="12" '
                 'fill="{night}"/><rect x="14" y="14" width="16" height="16" rx="3" fill="#f7f6f3"/><rect x="34" y="14" '
                 'width="16" height="16" rx="3" fill="{color}"/><rect x="14" y="34" width="36" height="16" rx="3" '
                 'fill="#f7f6f3"/></svg>'),
        'favicon': ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='12' "
                    "fill='#263238'/><rect x='14' y='14' width='16' height='16' rx='3' fill='#f7f6f3'/><rect x='34' y='14' "
                    "width='16' height='16' rx='3' fill='#3f7f8c'/><rect x='14' y='34' width='36' height='16' rx='3' "
                    "fill='#f7f6f3'/></svg>"),
        'nav_lots': 'Kits',
        'lots_anchor': 'kits',
        'lot_slug': 'kit',
        'lot_word': 'le kit',
        'hero_eyebrow': 'Tiroirs · placards · frigo · salle de bain',
        'hero_title': 'Chaque chose à sa place.',
        'hero_lead': ('Des séparateurs qui s\'ajustent, des boîtes qui s\'empilent, des étagères sans perçage : '
                      '{name} réunit ce qu\'il faut pour ranger une pièce en un après-midi, et que ça tienne.'),
        'hero_cta': 'Découvrir le produit',
        'moments_title': 'Quelle pièce rangeons-nous ?',
        'lots_eyebrow': 'Les kits',
        'lots_title': 'Une pièce, un kit',
        'lots_text': 'Des rangements pensés pour aller ensemble. Vous choisissez les modèles, on ajoute tout au panier en une fois.',
        'lot_eyebrow': 'Kit',
        'lot_button': 'Ajouter le kit au panier',
        'lot_added': 'Le kit est dans votre panier',
        'lots_cta': 'Découvrir les kits',
        'related_title': 'Pour finir le rangement',
        'story': {
            'eyebrow': 'La méthode {name}',
            'title': 'Ranger une pièce en trois étapes',
            'text': "Le secret n'est pas d'acheter plus de boîtes, mais de donner une place à chaque chose.",
            'steps': [
                ('Tout sortir et trier', 'Gardez, donnez ou jetez : on ne range bien que ce qu\'on utilise.'),
                ('Mesurer avant de choisir', 'Largeur, profondeur, hauteur : chaque fiche donne les dimensions exactes.'),
                ('Une place pour chaque chose', 'Séparateurs et étiquettes : ce qui a sa place y revient tout seul.'),
            ],
        },
        'newsletter_text': 'Recevez nos idées de rangement pièce par pièce, nos nouveautés et nos offres. Désinscription en un clic.',
        'footer_text': 'Des rangements simples, souvent sans perçage, pour une maison où tout a sa place.',
        'gift_note': '',
        'faq_extra': [
            ('Faut-il percer ?',
             "La plupart de nos étagères et crochets tiennent sans perçage, par adhésif ou par pression. La fiche "
             "indique le mode de fixation et le poids supporté."),
            ('Quelle garantie ?',
             "Comme tout achat en France, vous bénéficiez de la garantie légale de conformité de deux ans. "
             "En cas de souci, écrivez-nous avec votre numéro de commande."),
        ],
    },

    # Signéa vendra des produits personnalisés fabriqués à la commande (impression à la demande) : elle attend
    # l'éditeur de personnalisation et le branchement d'un fournisseur comme Gelato avant toute mise en ligne.
    'signea': {
        'name': 'Signéa',
        'tagline': "Offrez quelque chose qui n'existe qu'une fois",
        'color': '#c2506e',
        'fonts_href': ('https://fonts.bunny.net/css2?family=Playfair+Display:wght@500;600;700'
                       '&family=Inter:wght@400;500;600&display=swap'),
        'serif': '"Playfair Display",Georgia,serif',
        'palette': {
            'night': '#1d2541', 'night-2': '#2a3557', 'dawn-soft': '#f6d9e0', 'sand': '#fbf7f6', 'sand-2': '#f2eae8',
            'ink': '#1f2437', 'muted': '#646a7c', 'card': '#fff', 'line': '#eadfdd', 'ok': '#3f7d5a',
            'dawn-hover': '#a8405b', 'glow': 'rgba(194,80,110,.65)', 'glow-soft': 'rgba(194,80,110,.3)',
            'header-bg': 'rgba(251,247,246,.92)', 'shadow-ink': 'rgba(29,37,65,.22)',
            'on-dark': '#d6dae8', 'on-dark-2': '#c8cee0', 'on-dark-3': '#e0e4ef', 'footer-text': '#a6adc4',
            'hero-bg': 'linear-gradient(160deg,#151b31 0%,#2a3557 60%,#b8667d 100%)',
            'hero-glow': 'rgba(246,217,224,.4)',
        },
        'radius': '14px',
        'btn_radius': '99px',
        'topbar_extra': 'Fabriqué à la commande, à votre texte',
        'product_extra': [
            ('Personnalisation', "Votre texte ou votre photo est imprimé tel que vous le voyez dans l'aperçu. Relisez-le "
             "bien : un produit personnalisé ne peut être ni échangé ni remboursé, sauf défaut de fabrication."),
        ],
        'logo': ('<svg width="34" height="34" viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="16" '
                 'fill="{night}"/><path d="M16 42c6-2 8-14 14-14s2 12 8 12 6-10 10-10" fill="none" stroke="#fbf7f6" '
                 'stroke-width="3.5" stroke-linecap="round"/><circle cx="48" cy="20" r="4" fill="{color}"/></svg>'),
        'favicon': ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='16' "
                    "fill='#1d2541'/><path d='M16 42c6-2 8-14 14-14s2 12 8 12 6-10 10-10' fill='none' stroke='#fbf7f6' "
                    "stroke-width='4.5' stroke-linecap='round'/><circle cx='48' cy='20' r='5' fill='#c2506e'/></svg>"),
        'nav_lots': 'Occasions',
        'lots_anchor': 'occasions',
        'lot_slug': 'occasion',
        'lot_word': "l'idée cadeau",
        'hero_eyebrow': 'Prénom · photo · date qui compte',
        'hero_title': 'Un cadeau à son nom.',
        'hero_lead': ('Une carte du ciel le soir de votre rencontre, un mug à son prénom, un puzzle de vos vacances : '
                      '{name} fabrique chaque cadeau à la commande, avec vos mots et vos photos.'),
        'hero_cta': 'Créer mon cadeau',
        'moments_title': 'Pour qui, pour quelle occasion ?',
        'lots_eyebrow': 'Les idées cadeaux',
        'lots_title': 'Pour chaque occasion',
        'lots_text': 'Des cadeaux qui vont ensemble. Vous les personnalisez, on ajoute tout au panier en une fois.',
        'lot_eyebrow': 'Idée cadeau',
        'lot_button': "Ajouter l'idée cadeau au panier",
        'lot_added': "L'idée cadeau est dans votre panier",
        'lots_cta': 'Découvrir les idées cadeaux',
        'related_title': 'À offrir avec',
        'story': {
            'eyebrow': 'Comment ça marche',
            'title': 'Votre cadeau en trois étapes',
            'text': 'Chaque cadeau est fabriqué pour vous, à partir de ce que vous saisissez.',
            'steps': [
                ('Choisissez le cadeau', 'Affiche, mug, coussin, puzzle ou carnet : chaque fiche montre ce qui se personnalise.'),
                ('Ajoutez vos mots et vos photos', "L'aperçu montre le rendu exact avant la commande."),
                ('Nous le fabriquons', 'Votre cadeau est imprimé à la commande, puis expédié avec un numéro de suivi.'),
            ],
        },
        'newsletter_text': 'Recevez nos idées cadeaux par occasion et nos offres, une à deux fois par mois. Désinscription en un clic.',
        'footer_text': 'Des cadeaux personnalisés, fabriqués à la commande avec vos mots et vos photos.',
        'gift_note': "Un cadeau personnalisé est fabriqué avant d'être expédié : pour Noël, commandez avant début décembre.",
        'faq_extra': [
            ('Puis-je retourner un produit personnalisé ?',
             "Le droit de rétractation ne s'applique pas à un produit fabriqué selon vos indications. En cas de défaut "
             "de fabrication ou de dommage, nous le refaisons ou vous remboursons : écrivez-nous avec une photo."),
            ('Quelles photos puis-je envoyer ?',
             "Des photos dont vous avez les droits, en bonne définition. Nous refusons les contenus choquants ou qui "
             "reprennent une marque, un personnage ou l'œuvre de quelqu'un d'autre."),
        ],
    },

    'soia': {
        'name': 'Soïa',
        'tagline': 'Le soin à la maison, sans rendez-vous',
        'color': '#b0706a',
        'fonts_href': 'https://fonts.bunny.net/css2?family=Gilda+Display&family=Inter:wght@400;500;600&display=swap',
        'serif': '"Gilda Display",Georgia,serif',
        'palette': {
            'night': '#3a2a2c', 'night-2': '#4b393b', 'dawn-soft': '#f3dcd6', 'sand': '#fbf6f3', 'sand-2': '#f3e9e4',
            'ink': '#2f2526', 'muted': '#6f6263', 'card': '#fff', 'line': '#ecdfd9', 'ok': '#5f7d5a',
            'dawn-hover': '#985c57', 'glow': 'rgba(176,112,106,.65)', 'glow-soft': 'rgba(176,112,106,.3)',
            'header-bg': 'rgba(251,246,243,.92)', 'shadow-ink': 'rgba(58,42,44,.2)',
            'on-dark': '#e6dbdb', 'on-dark-2': '#dacdcd', 'on-dark-3': '#eee5e4', 'footer-text': '#b5a6a6',
            'hero-bg': 'linear-gradient(160deg,#2c1f21 0%,#4b393b 55%,#c99a8e 100%)',
            'hero-glow': 'rgba(243,220,214,.4)',
        },
        'radius': '20px',
        'btn_radius': '99px',
        'card_ratio': '4/5',
        'hero_style': 'light',
        'topbar_extra': 'Outils et accessoires, sans cosmétiques',
        'product_extra': [
            ("Précautions d'usage", "Accessoire de bien-être, pas un dispositif médical. Utilisez-le sur une peau propre "
             "et sans lésion, sans appuyer fort. En cas de doute, demandez l'avis d'un professionnel de santé."),
        ],
        'logo': ('<svg width="34" height="34" viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="20" '
                 'fill="{night}"/><path d="M32 14c10 10 12 18 12 24a12 12 0 0 1-24 0c0-6 2-14 12-24z" fill="#fbf6f3"/>'
                 '<path d="M28 40a5 5 0 0 0 6 4" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round"/></svg>'),
        'favicon': ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='20' "
                    "fill='#3a2a2c'/><path d='M32 14c10 10 12 18 12 24a12 12 0 0 1-24 0c0-6 2-14 12-24z' fill='#fbf6f3'/></svg>"),
        'nav_lots': 'Routines',
        'lots_anchor': 'routines',
        'lot_slug': 'routine',
        'lot_word': 'la routine',
        'hero_eyebrow': 'Visage · cheveux · bien-être',
        'hero_title': 'Prendre soin de soi, simplement.',
        'hero_lead': ('Une pierre de gua sha fraîche le matin, des chouchous en satin pour la nuit, une brosse qui '
                      'démêle sans tirer : {name} choisit les accessoires d\'une routine douce, à la maison.'),
        'hero_cta': 'Découvrir le produit',
        'moments_title': 'De quoi avez-vous envie ?',
        'lots_eyebrow': 'Les routines',
        'lots_title': 'Une routine, tout ce qu\'il faut',
        'lots_text': 'Des accessoires pensés pour aller ensemble. Vous choisissez les modèles, on ajoute tout au panier en une fois.',
        'lot_eyebrow': 'Routine',
        'lot_button': 'Ajouter la routine au panier',
        'lot_added': 'La routine est dans votre panier',
        'lots_cta': 'Découvrir les routines',
        'related_title': 'Pour compléter votre routine',
        'story': {
            'eyebrow': 'Les gestes {name}',
            'title': 'Cinq minutes pour soi',
            'text': 'Pas besoin de vingt produits. Quelques bons outils et des gestes doux suffisent.',
            'steps': [
                ('Le matin, de la fraîcheur', 'Une pierre ou un rouleau passé au frais, glissé doucement du centre du visage vers l\'extérieur.'),
                ('La journée, des cheveux protégés', 'Une brosse qui démêle sans casser, des attaches qui ne marquent pas.'),
                ('Le soir, de la douceur', 'Une taie et des chouchous en satin : moins de frottements pendant la nuit.'),
            ],
        },
        'newsletter_text': 'Recevez nos gestes du moment, nos nouveautés et nos offres, une à deux fois par mois. Désinscription en un clic.',
        'footer_text': "Des outils et accessoires de soin, choisis pour une routine douce à la maison.",
        'gift_note': '',
        'faq_extra': [
            ('Vendez-vous des crèmes ou des sérums ?',
             "Non : {name} ne vend que des outils et des accessoires. Utilisez-les avec les soins que vous aimez déjà."),
            ('Ces produits ont-ils un effet anti-âge ?',
             "Nous ne promettons aucun effet sur la peau. Ce sont des accessoires de bien-être, à utiliser pour le "
             "plaisir du geste."),
        ],
    },

    'altika': {
        'name': 'Altika',
        'tagline': 'Partir léger',
        'color': '#c75a1b',
        'fonts_href': ('https://fonts.bunny.net/css2?family=Barlow+Condensed:wght@600;700'
                       '&family=Inter:wght@400;500;600&display=swap'),
        'serif': '"Barlow Condensed",system-ui,sans-serif',
        'palette': {
            'night': '#1f2e25', 'night-2': '#2c3f33', 'dawn-soft': '#f6dccb', 'sand': '#f5f2ea', 'sand-2': '#eae5d8',
            'ink': '#1e2621', 'muted': '#5e6a62', 'card': '#fff', 'line': '#e0dccf', 'ok': '#3f7d5a',
            'dawn-hover': '#a84b16', 'glow': 'rgba(199,90,27,.65)', 'glow-soft': 'rgba(199,90,27,.3)',
            'header-bg': 'rgba(245,242,234,.92)', 'shadow-ink': 'rgba(31,46,37,.22)',
            'on-dark': '#d3ddd6', 'on-dark-2': '#c5d1c9', 'on-dark-3': '#dfe7e1', 'footer-text': '#9fb0a5',
            'hero-bg': 'linear-gradient(170deg,#16211b 0%,#2c3f33 55%,#6d7f5f 85%,#d9a46b 100%)',
            'hero-glow': 'rgba(246,220,203,.35)',
        },
        'radius': '8px',
        'btn_radius': '6px',
        'topbar_extra': 'Léger, compact, prêt pour le sentier',
        'product_extra': [
            ('Sur le terrain', "Testez votre matériel avant une longue sortie. Vérifiez la météo, emportez de l'eau et "
             "prévenez un proche de votre itinéraire."),
        ],
        'logo': ('<svg width="34" height="34" viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="10" '
                 'fill="{night}"/><path d="M10 48l16-24 8 12 6-8 14 20z" fill="#f5f2ea"/><path d="M26 24l4 6-4 0z" '
                 'fill="{color}"/><circle cx="46" cy="18" r="4" fill="{color}"/></svg>'),
        'favicon': ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='10' "
                    "fill='#1f2e25'/><path d='M10 48l16-24 8 12 6-8 14 20z' fill='#f5f2ea'/><circle cx='46' cy='18' r='5' "
                    "fill='#c75a1b'/></svg>"),
        'nav_lots': 'Packs',
        'lots_anchor': 'packs',
        'lot_slug': 'pack',
        'lot_word': 'le pack',
        'hero_eyebrow': 'Randonnée · bivouac · nature',
        'hero_title': 'Le sentier commence ici.',
        'hero_lead': ('Une frontale qui tient toute la soirée, une gourde qui filtre l\'eau du ruisseau, un hamac de '
                      '500 grammes : {name} choisit le matériel léger qui donne envie de partir, même pour une journée.'),
        'hero_cta': 'Découvrir le produit',
        'moments_title': 'Que prépares-tu ?',
        'lots_eyebrow': 'Les packs',
        'lots_title': 'Prêt à partir',
        'lots_text': 'Du matériel pensé pour aller ensemble. Tu choisis les modèles, on ajoute tout au panier en une fois.',
        'lot_eyebrow': 'Pack',
        'lot_button': 'Ajouter le pack au panier',
        'lot_added': 'Le pack est dans ton panier',
        'lots_cta': 'Découvrir les packs',
        'related_title': 'À glisser dans le sac',
        'story': {
            'eyebrow': 'Le sac {name}',
            'title': "L'essentiel pour une journée dehors",
            'text': "Un bon sac de rando, c'est moins d'objets, mais les bons.",
            'steps': [
                ("De l'eau, toujours", 'Une gourde filtrante permet de partir léger et de remplir en route.'),
                ('De la lumière, au cas où', "Une frontale rechargeable, même pour une sortie à la journée : la nuit tombe vite en montagne."),
                ('De quoi se protéger', 'Un sac étanche pour le téléphone, une couverture de survie qui ne pèse rien.'),
            ],
        },
        'newsletter_text': 'Reçois nos idées de sorties, nos conseils matériel et nos offres, une à deux fois par mois. Désinscription en un clic.',
        'footer_text': 'Du matériel léger et compact pour la randonnée, le bivouac et les journées dehors.',
        'gift_note': '',
        'faq_extra': [
            ('Le matériel convient-il à La Réunion ?',
             "Oui : nos produits sont choisis légers et sans gaz, donc livrables partout, y compris à La Réunion, où "
             "la randonnée se pratique toute l'année."),
            ('Quelle garantie ?',
             "Comme tout achat en France, tu bénéficies de la garantie légale de conformité de deux ans. "
             "En cas de souci, écris-nous avec ton numéro de commande."),
        ],
    },

    'verdea': {
        'name': 'Verdéa',
        'tagline': 'Un jardin, même sans jardin',
        'color': '#4f8a3c',
        'fonts_href': 'https://fonts.bunny.net/css2?family=Lora:wght@500;600;700&family=Inter:wght@400;500;600&display=swap',
        'serif': '"Lora",Georgia,serif',
        'palette': {
            'night': '#263325', 'night-2': '#344533', 'dawn-soft': '#dcebd2', 'sand': '#f7f5ee', 'sand-2': '#ece8dc',
            'ink': '#222a21', 'muted': '#626b5f', 'card': '#fff', 'line': '#e2ded0', 'ok': '#3f7d5a',
            'dawn-hover': '#417432', 'glow': 'rgba(79,138,60,.65)', 'glow-soft': 'rgba(79,138,60,.3)',
            'header-bg': 'rgba(247,245,238,.92)', 'shadow-ink': 'rgba(38,51,37,.2)',
            'on-dark': '#d7dfd3', 'on-dark-2': '#c9d3c4', 'on-dark-3': '#e2e8de', 'footer-text': '#a3b09e',
            'hero-bg': 'linear-gradient(160deg,#1c261b 0%,#344533 55%,#b8764e 100%)',
            'hero-glow': 'rgba(220,235,210,.35)',
        },
        'radius': '16px',
        'btn_radius': '12px',
        'hero_style': 'light',
        'topbar_extra': 'Balcon, terrasse et petit jardin',
        'product_extra': [
            ('Plantes et graines', "Nous ne vendons ni plantes ni graines : achetez-les près de chez vous, adaptées à "
             "votre climat. Nos produits servent à les cultiver."),
        ],
        'logo': ('<svg width="34" height="34" viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="16" '
                 'fill="{night}"/><path d="M32 50V28" stroke="#f7f5ee" stroke-width="3.5" stroke-linecap="round"/>'
                 '<path d="M32 30c-12 0-16-8-16-14 10 0 16 4 16 14zM32 36c10 0 14-6 14-12-8 0-14 4-14 12z" fill="{color}"/>'
                 '<path d="M22 50h20" stroke="#f7f5ee" stroke-width="3.5" stroke-linecap="round"/></svg>'),
        'favicon': ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='16' "
                    "fill='#263325'/><path d='M32 50V28' stroke='#f7f5ee' stroke-width='4' stroke-linecap='round'/>"
                    "<path d='M32 30c-12 0-16-8-16-14 10 0 16 4 16 14zM32 36c10 0 14-6 14-12-8 0-14 4-14 12z' fill='#4f8a3c'/></svg>"),
        'nav_lots': 'Kits',
        'lots_anchor': 'kits',
        'lot_slug': 'kit',
        'lot_word': 'le kit',
        'hero_eyebrow': 'Balcon · potager · lumière solaire',
        'hero_title': 'Faites pousser la ville.',
        'hero_lead': ('Une jardinière qui s\'arrose toute seule, un potager qui tient sur un mur, des lumières qui se '
                      'rechargent au soleil : {name} transforme un balcon en petit jardin.'),
        'hero_cta': 'Découvrir le produit',
        'moments_title': 'Par où commencer ?',
        'lots_eyebrow': 'Les kits',
        'lots_title': 'Un balcon, un kit',
        'lots_text': 'Des produits pensés pour aller ensemble. Vous choisissez les modèles, on ajoute tout au panier en une fois.',
        'lot_eyebrow': 'Kit',
        'lot_button': 'Ajouter le kit au panier',
        'lot_added': 'Le kit est dans votre panier',
        'lots_cta': 'Découvrir les kits',
        'related_title': 'Pour compléter votre coin vert',
        'story': {
            'eyebrow': 'Les conseils {name}',
            'title': 'Un potager de balcon qui marche',
            'text': 'Quelques règles simples suffisent pour récolter, même sur deux mètres carrés.',
            'steps': [
                ('Regarder le soleil', 'Six heures de soleil pour les tomates, moins pour les herbes et les salades.'),
                ("Ne jamais manquer d'eau", "Une jardinière à réserve ou un goutte-à-goutte évite le stress des vacances."),
                ('Gagner de la place en hauteur', 'Un potager vertical triple la surface cultivable d\'un petit balcon.'),
            ],
        },
        'newsletter_text': 'Recevez le calendrier du balcon, nos nouveautés et nos offres, une à deux fois par mois. Désinscription en un clic.',
        'footer_text': 'Des jardinières, des potagers et des lumières solaires pour balcons, terrasses et petits jardins.',
        'gift_note': '',
        'faq_extra': [
            ('Vendez-vous des plantes ou des graines ?',
             "Non. Elles voyagent mal et les règles sanitaires les limitent, surtout vers les outre-mer. Achetez-les "
             "localement : nos produits servent à les cultiver."),
            ('Quelle garantie ?',
             "Comme tout achat en France, vous bénéficiez de la garantie légale de conformité de deux ans. "
             "En cas de souci, écrivez-nous avec votre numéro de commande."),
        ],
    },

    'arenza': {
        'name': 'Arenza',
        'tagline': "L'arène des brillants athlètes",
        'color': '#2251e0',
        'fonts_href': 'https://fonts.bunny.net/css2?family=Oswald:wght@500;600;700&family=Inter:wght@400;500;600&display=swap',
        'serif': '"Oswald",system-ui,sans-serif',
        'palette': {
            'night': '#0f1117', 'night-2': '#1c2030', 'dawn-soft': '#dbe4ff', 'sand': '#f5f6f8', 'sand-2': '#e9ebf0',
            'ink': '#14161c', 'muted': '#5d6270', 'card': '#fff', 'line': '#dfe2e8', 'ok': '#2f7d5a',
            'dawn-hover': '#1a41b8', 'glow': 'rgba(34,81,224,.6)', 'glow-soft': 'rgba(34,81,224,.28)',
            'header-bg': 'rgba(245,246,248,.92)', 'shadow-ink': 'rgba(15,17,23,.25)',
            'on-dark': '#d3d7e2', 'on-dark-2': '#c4c9d6', 'on-dark-3': '#dfe2ea', 'footer-text': '#9aa1b2',
            'hero-bg': 'linear-gradient(160deg,#08090d 0%,#1c2030 55%,#2a3a80 85%,#c9a227 100%)',
            'hero-glow': 'rgba(240,196,60,.35)',
        },
        'radius': '6px',
        'btn_radius': '4px',
        'topbar_extra': 'Boxe · foot · tennis · padel · fitness',
        'product_extra': [
            ('Taille et sécurité', "Vérifiez le guide des tailles de la fiche avant de commander. Pour les sports de "
             "contact, portez toujours les protections adaptées et changez un équipement abîmé."),
        ],
        'logo': ('<svg width="34" height="34" viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="8" '
                 'fill="{night}"/><path d="M14 48L32 14l18 34" fill="none" stroke="#f5f6f8" stroke-width="5" '
                 'stroke-linejoin="round"/><path d="M22 36h20" stroke="{color}" stroke-width="5"/>'
                 '<circle cx="32" cy="10" r="3" fill="#f0c43c"/></svg>'),
        'favicon': ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='8' "
                    "fill='#0f1117'/><path d='M14 48L32 14l18 34' fill='none' stroke='#f5f6f8' stroke-width='6' "
                    "stroke-linejoin='round'/><path d='M22 36h20' stroke='#2251e0' stroke-width='6'/></svg>"),
        'nav_lots': 'Packs',
        'lots_anchor': 'packs',
        'lot_slug': 'pack',
        'lot_word': 'le pack',
        'hero_eyebrow': 'Équipement de qualité pour tous les sports',
        'hero_title': 'Entre dans l\'arène.',
        'hero_lead': ('Des gants qui tiennent les rounds, des chaussettes qui accrochent au sol, des accessoires de '
                      'raquette qui durent : {name} sélectionne un matériel solide pour s\'entraîner sérieusement.'),
        'hero_cta': 'Découvrir le produit',
        'moments_title': 'Quel est ton sport ?',
        'lots_eyebrow': 'Les packs',
        'lots_title': 'Équipé pour le match',
        'lots_text': 'Du matériel pensé pour aller ensemble. Tu choisis tailles et modèles, on ajoute tout au panier en une fois.',
        'lot_eyebrow': 'Pack',
        'lot_button': 'Ajouter le pack au panier',
        'lot_added': 'Le pack est dans ton panier',
        'lots_cta': 'Découvrir les packs',
        'related_title': 'Pour compléter ton sac de sport',
        'story': {
            'eyebrow': "L'esprit {name}",
            'title': 'Bien équipé, mieux entraîné',
            'text': 'Le bon matériel ne fait pas le champion, mais il évite de se blesser et de perdre du temps.',
            'steps': [
                ('Protéger avant tout', 'Bandes, protège-dents, gants à la bonne taille : la base de tout sport de contact.'),
                ('Tenir au sol', 'Des chaussettes antidérapantes et un bon appui changent les appuis, du foot au padel.'),
                ("Garder un matériel en forme", 'Surgrips, cordes, sacs aérés : un équipement entretenu dure des saisons.'),
            ],
        },
        'newsletter_text': 'Reçois nos nouveautés, nos conseils matériel et nos offres, une à deux fois par mois. Désinscription en un clic.',
        'footer_text': "Du matériel de sport solide, choisi pour s'entraîner sérieusement, de la boxe au padel.",
        'gift_note': '',
        'faq_extra': [
            ('Vendez-vous des articles de grandes marques ?',
             "Non : {name} sélectionne du matériel sans marque connue, au juste prix, et n'imite aucun modèle de "
             "marque. Chaque fiche décrit honnêtement la matière et l'usage."),
            ('Comment choisir la taille de mes gants de boxe ?',
             "Le poids en onces dépend de votre poids et de l'usage : 10 oz pour le sac, 12 à 16 oz pour le sparring. "
             "Le guide de chaque fiche détaille les correspondances."),
        ],
    },
}


def theme_for(code):
    """Thème complet d'un projet : BASE, complété par son entrée de THEMES (palette fusionnée)"""
    own = THEMES.get((code or '').lower(), {})
    theme = {**BASE, **own}
    theme['palette'] = {**BASE['palette'], **own.get('palette', {})}
    return theme
