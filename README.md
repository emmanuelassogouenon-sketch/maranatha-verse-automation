# MARANATHA GOSPEL — automatisation du verset quotidien

Ce dépôt récupère le visuel PNG original depuis le bouton « Télécharger l'image » du site public MARANATHA GOSPEL, puis le publie sur la Page Facebook à minuit, heure du Bénin.

- Site : https://maranatha1.base44.app
- Fuseau : Africa/Porto-Novo
- Planification GitHub Actions : 23:00 UTC, soit 00:00 au Bénin.
- Déclenchement manuel : onglet Actions → « MARANATHA GOSPEL — Verset quotidien » → Run workflow.

GitHub Actions peut démarrer avec quelques minutes de décalage ; le cron ne garantit pas une exécution à la seconde.

## Secrets GitHub indispensables

Dans Settings → Secrets and variables → Actions → New repository secret, créer :

Créer uniquement le secret `FB_PAGE_ACCESS_TOKEN` : jeton d'accès de Page valide, avec les permissions Meta `pages_manage_posts`, `pages_read_engagement` et `pages_show_list`, demandé par une personne ayant la tâche de création de contenu sur la Page. L'identifiant de la Page MARANATHA GOSPEL est déjà configuré dans le workflow.

Ne jamais placer le jeton dans le code, un commit, un journal ou une conversation. Ne pas utiliser un jeton utilisateur à la place du jeton de Page.

## Fonctionnement

Le script ouvre le site avec Chromium, lit le texte et la référence affichés dans la carte du jour, clique sur le vrai bouton « Télécharger l'image », contrôle le nom du fichier (date locale) et la signature PNG, puis transmet le fichier téléchargé au point de terminaison Page Photos de Meta. L'image n'est ni recréée ni remplacée.

Si la date, la référence, le bouton ou le PNG ne peuvent pas être vérifiés, le script s'arrête sans publier.

## Mise en service

Après ajout des deux secrets, lancer une exécution manuelle depuis l'onglet Actions. Une exécution réussie affiche l'identifiant du post Facebook dans les logs. Vérifier ensuite le post sur la Page.
