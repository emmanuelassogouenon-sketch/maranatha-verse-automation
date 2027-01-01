# MARANATHA GOSPEL — automatisation du verset quotidien

Ce dépôt récupère le visuel PNG original depuis le bouton « Télécharger l'image » du site public MARANATHA GOSPEL, puis le publie sur la Page Facebook à minuit, heure du Bénin.

- Site : https://maranatha1.base44.app
- Fuseau : Africa/Porto-Novo
- Planification GitHub Actions : 23:00 UTC, soit 00:00 au Bénin.
- Déclenchement manuel : onglet Actions → « MARANATHA GOSPEL — Verset quotidien » → Run workflow.

GitHub Actions peut démarrer avec quelques minutes de décalage ; le cron ne garantit pas une exécution à la seconde.

## Secret GitHub indispensable

Dans Settings → Secrets and variables → Actions → New repository secret, créer le secret :

- Nom : `FB_PAGE_ACCESS_TOKEN`
- Valeur : un jeton d'accès de Page Facebook valide, avec les permissions Meta `pages_manage_posts`, `pages_read_engagement` et `pages_show_list`.

L'identifiant de la Page MARANATHA GOSPEL est déjà configuré dans le workflow. Le jeton doit être un jeton de Page, pas un jeton utilisateur.

Ne jamais placer le jeton dans le code, un commit, un journal ou une conversation. Ne pas le communiquer à qui que ce soit.

## Fonctionnement

Le script ouvre le site avec Chromium, lit le texte et la référence affichés dans la carte du jour, clique sur le vrai bouton « Télécharger l'image », contrôle le nom du fichier (date locale) et la signature PNG, puis transmet le fichier téléchargé au point de terminaison Page Photos de Meta. L'image n'est ni recréée ni remplacée.

Si la date, la référence, le bouton ou le PNG ne peuvent pas être vérifiés, le script s'arrête sans publier.

## Mise en service

Après ajout du secret `FB_PAGE_ACCESS_TOKEN`, lancer une exécution manuelle depuis l'onglet Actions. Une exécution réussie affiche l'identifiant du post Facebook dans les logs. Vérifier ensuite le post sur la Page.

La première exécution doit servir de test supervisé. Le script et les sélecteurs du site doivent être validés dans les logs avant de considérer l'automatisation comme opérationnelle.
