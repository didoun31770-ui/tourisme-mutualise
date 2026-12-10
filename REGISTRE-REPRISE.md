# Registre de reprise — Tourisme mutualisé
10 décembre 2026 — initialisation

Source : didoun31770-ui/ispagnac-demo, moteur V9.9.1, CI 48632872328. Préserver la version et les favoris existants. Décision utilisateur : moteur unique, thèmes hérités des sites destinataires, base indépendante, dernière collecte valide conservée, adaptateur API 2027 isolé. Dépôt public ; secrets exclusivement GitHub Secrets, données privées hors dépôt. Photos : audit préalable des URL, doublons, volumes et droits ; stockage uniquement autorisé. Aucun Base64/data URI graphique ; ressources externes, chemins relatifs, données utilisateurs séparées. Contrôles automatisés intégrité, liens, non-régression avant livraison. Ne jamais charger les gros JSON dans le chat. Communiquer les liens CI.

## Prompt de reprise
Reprendre didoun31770-ui/tourisme-mutualise. Lire les deux registres intégralement, vérifier main et Actions, puis auditer les données 60 km existantes dans ispagnac-demo sans appeler l’API. Préserver V9.9.1. Construire base normalisée, exports territoriaux, staging, sauvegarde et restauration ; tester panne et migration API. Actualiser les registres à chaque jalon. Distinguer développement, tests et validation utilisateur.

## État
Initialisation documentaire ; aucune collecte ni migration effectuée.

## Audit initial — 10 décembre 2026
CI 48638272711 réussie : https://github.com/didoun31770-ui/tourisme-mutualise/actions/runs/48638272711. Source figée pour cet audit : ispagnac-demo f9ff9ba0460e95d1598913073f0d1c3c218eb964. 21634 entrées, 21334 UUID uniques, 300 partagés, 210684465 octets, 92805 références médias, 90674 URL uniques, 87163 références créditées, aucun indicateur de droits vérifiés. Contrôles UUID, chemins internes et anti-encodage des détails réussis. Pas de téléchargement, ni contrôle HTTP distant, ni validation juridique. Prochaine étape : construire une base SQLite de staging à partir des exports existants, conserver les variantes territoriales et la provenance, vérifier conflits UUID et compatibilité des exports avant toute publication. Audit média complémentaire à faire. Aucune modification Ispagnac.

DT-017-D : constructeur SQLite staging tools/build_staging.py et workflow staging.yml commit 3967a957ecaec14afe5f0667237286d999598ad3. Source épinglée à la révision auditée. UUID, variantes par empreinte, relations territoriales, médias et provenance. Vérification des détails par comparaison JSON, intégrité SQLite et clés étrangères. CI à vérifier ; base temporaire uniquement, aucun export ni publication persistante. Prochaine étape : vérifier CI puis export et restauration.

DT-017-D : CI 48639372857 réussie, 21334 variantes, 0 conflit, SQLite 305033216 octets. Construction temporaire validée. Export territorial, stockage durable et restauration restent à réaliser. Ne pas publier de médias sans droits vérifiés. https://github.com/didoun31770-ui/tourisme-mutualise/actions/runs/48639372857

DT-017-D : export_verify.py et workflow commit 9d4aad6edb083c34046cfff66ba2fe2ecb486503. Reconstruction depuis SQLite en lecture seule, segmentation avec outil historique épinglé, comparaison de tous les JSON et chemins, audit final. CI à vérifier. Pas de publication ni stockage permanent ; prochaine étape sauvegarde et restauration après validation.

DT-017-D : CI 48639754099 réussie, 21661 fichiers JSON identiques sémantiquement (6790 Ispagnac, 9234 Jalberterie, 5637 Savignac). DT-017-F : workflow b39ac9e10c55b69e7d4070095bacb4f617918018 ajoute compression gzip, SHA256, restauration et comparaison binaire puis reconstruction JSON. Test à vérifier. Pas encore de stockage durable ni simulation de panne réseau réelle ; aucune modification des sites.

DT-017-F : CI 48640119364 réussie, archive gzip 43210523 octets, SHA256 conforme, restauration binaire identique, 21661 JSON identiques après restauration. Stockage durable et simulation de panne réelle restent à faire. Prochaine étape : sauvegarde versionnée persistante après vérification des droits de redistribution et stratégie de rétention. https://github.com/didoun31770-ui/tourisme-mutualise/actions/runs/48640119364

Décision utilisateur — rétention DT-017-F : conserver uniquement la dernière base validée et la version validée immédiatement précédente (pas nécessairement la veille calendaire si collecte échouée). Aucun historique quotidien, hebdomadaire ou mensuel. Construire le candidat en staging temporaire, vérifier intégrité et complétude, promouvoir atomiquement, puis supprimer la sauvegarde devenue obsolète. En cas d'échec, conserver les deux versions intactes. Prévoir test de rotation, échec et rollback ; politique actée, implémentation et stockage durable encore à faire.
