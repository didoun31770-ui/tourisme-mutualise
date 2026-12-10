# Registre à faire — Tourisme mutualisé

| ID | Priorité | Statut | Tâche |
|---|---|---|---|
| DT-017-A | Haute | Réalisé | Initialiser dépôt et registres |
| DT-017-B | Haute | Test réussi | Audit des données existantes 60 km, UUID et volumes |
| DT-017-C | Haute | En cours | Audit médias, droits, liens et doublons |
| DT-017-D | Haute | À faire | Base normalisée et exports compatibles V9.9.1 |
| DT-017-E | Haute | À faire | Collecte quotidienne en staging et promotion contrôlée |
| DT-017-F | Haute | À faire | Sauvegarde, restauration et simulation de panne |
| DT-018 | Haute | À faire | Vérifier spécifications API 2027 et isoler adaptateur |
| DT-008 | Haute | À faire | Moteur unique, héritage graphique et intégration trois sites |

Aucun test ni validation utilisateur de la nouvelle infrastructure à ce stade.

## Audit initial — 10 décembre 2026
CI 48638272711 réussie : https://github.com/didoun31770-ui/tourisme-mutualise/actions/runs/48638272711. Source figée pour cet audit : ispagnac-demo f9ff9ba0460e95d1598913073f0d1c3c218eb964. 21634 entrées, 21334 UUID uniques, 300 partagés, 210684465 octets, 92805 références médias, 90674 URL uniques, 87163 références créditées, aucun indicateur de droits vérifiés. Contrôles UUID, chemins internes et anti-encodage des détails réussis. Pas de téléchargement, ni contrôle HTTP distant, ni validation juridique. Prochaine étape : construire une base SQLite de staging à partir des exports existants, conserver les variantes territoriales et la provenance, vérifier conflits UUID et compatibilité des exports avant toute publication. Audit média complémentaire à faire. Aucune modification Ispagnac.
