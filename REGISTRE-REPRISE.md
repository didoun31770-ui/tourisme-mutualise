# Registre de reprise — Tourisme mutualisé
10 décembre 2026 — initialisation

Source : didoun31770-ui/ispagnac-demo, moteur V9.9.1, CI 48632872328. Préserver la version et les favoris existants. Décision utilisateur : moteur unique, thèmes hérités des sites destinataires, base indépendante, dernière collecte valide conservée, adaptateur API 2027 isolé. Dépôt public ; secrets exclusivement GitHub Secrets, données privées hors dépôt. Photos : audit préalable des URL, doublons, volumes et droits ; stockage uniquement autorisé. Aucun Base64/data URI graphique ; ressources externes, chemins relatifs, données utilisateurs séparées. Contrôles automatisés intégrité, liens, non-régression avant livraison. Ne jamais charger les gros JSON dans le chat. Communiquer les liens CI.

## Prompt de reprise
Reprendre didoun31770-ui/tourisme-mutualise. Lire les deux registres intégralement, vérifier main et Actions, puis auditer les données 60 km existantes dans ispagnac-demo sans appeler l’API. Préserver V9.9.1. Construire base normalisée, exports territoriaux, staging, sauvegarde et restauration ; tester panne et migration API. Actualiser les registres à chaque jalon. Distinguer développement, tests et validation utilisateur.

## État
Initialisation documentaire ; aucune collecte ni migration effectuée.

## Audit initial — 10 décembre 2026
CI 48638272711 réussie : https://github.com/didoun31770-ui/tourisme-mutualise/actions/runs/48638272711. Source figée pour cet audit : ispagnac-demo f9ff9ba0460e95d1598913073f0d1c3c218eb964. 21634 entrées, 21334 UUID uniques, 300 partagés, 210684465 octets, 92805 références médias, 90674 URL uniques, 87163 références créditées, aucun indicateur de droits vérifiés. Contrôles UUID, chemins internes et anti-encodage des détails réussis. Pas de téléchargement, ni contrôle HTTP distant, ni validation juridique. Prochaine étape : construire une base SQLite de staging à partir des exports existants, conserver les variantes territoriales et la provenance, vérifier conflits UUID et compatibilité des exports avant toute publication. Audit média complémentaire à faire. Aucune modification Ispagnac.
