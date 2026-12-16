# Registre à faire — Tourisme mutualisé

| ID | Priorité | Statut | Tâche |
|---|---|---|---|
| DT-017-A | Haute | Réalisé | Initialiser dépôt et registres |
| DT-017-B | Haute | Test réussi | Audit des données existantes 60 km, UUID et volumes |
| DT-017-C | Basse | Reporté | Photothèque Drive 2 Go, audit approfondi et acquisition |
| DT-017-D | Haute | Test réussi | Base normalisée et exports compatibles V9.9.1 |
| DT-017-E | Haute | À faire | Collecte quotidienne en staging et promotion contrôlée |
| DT-017-F | Haute | En cours | Sauvegarde, restauration et simulation de panne |
| DT-018 | Haute | À faire | Vérifier spécifications API 2027 et isoler adaptateur |
| DT-008 | Haute | À faire | Moteur unique, héritage graphique et intégration trois sites |

Tests techniques SQLite, export et restauration réussis ; intégration production non validée.

## Audit initial — 10 décembre 2026
CI 48638272711 réussie : https://github.com/didoun31770-ui/tourisme-mutualise/actions/runs/48638272711. Source figée pour cet audit : ispagnac-demo f9ff9ba0460e95d1598913073f0d1c3c218eb964. 21634 entrées, 21334 UUID uniques, 300 partagés, 210684465 octets, 92805 références médias, 90674 URL uniques, 87163 références créditées, aucun indicateur de droits vérifiés. Contrôles UUID, chemins internes et anti-encodage des détails réussis. Pas de téléchargement, ni contrôle HTTP distant, ni validation juridique. Prochaine étape : construire une base SQLite de staging à partir des exports existants, conserver les variantes territoriales et la provenance, vérifier conflits UUID et compatibilité des exports avant toute publication. Audit média complémentaire à faire. Aucune modification Ispagnac.

DT-017-D : constructeur SQLite staging tools/build_staging.py et workflow staging.yml commit 3967a957ecaec14afe5f0667237286d999598ad3. Source épinglée à la révision auditée. UUID, variantes par empreinte, relations territoriales, médias et provenance. Vérification des détails par comparaison JSON, intégrité SQLite et clés étrangères. CI à vérifier ; base temporaire uniquement, aucun export ni publication persistante. Prochaine étape : vérifier CI puis export et restauration.

DT-017-D : CI 48639372857 réussie, 21334 variantes, 0 conflit, SQLite 305033216 octets. Construction temporaire validée. Export territorial, stockage durable et restauration restent à réaliser. Ne pas publier de médias sans droits vérifiés. https://github.com/didoun31770-ui/tourisme-mutualise/actions/runs/48639372857

DT-017-D : export_verify.py et workflow commit 9d4aad6edb083c34046cfff66ba2fe2ecb486503. Reconstruction depuis SQLite en lecture seule, segmentation avec outil historique épinglé, comparaison de tous les JSON et chemins, audit final. CI à vérifier. Pas de publication ni stockage permanent ; prochaine étape sauvegarde et restauration après validation.

DT-017-D : CI 48639754099 réussie, 21661 fichiers JSON identiques sémantiquement (6790 Ispagnac, 9234 Jalberterie, 5637 Savignac). DT-017-F : workflow b39ac9e10c55b69e7d4070095bacb4f617918018 ajoute compression gzip, SHA256, restauration et comparaison binaire puis reconstruction JSON. Test à vérifier. Pas encore de stockage durable ni simulation de panne réseau réelle ; aucune modification des sites.

DT-017-F : CI 48640119364 réussie, archive gzip 43210523 octets, SHA256 conforme, restauration binaire identique, 21661 JSON identiques après restauration. Stockage durable et simulation de panne réelle restent à faire. Prochaine étape : sauvegarde versionnée persistante après vérification des droits de redistribution et stratégie de rétention. https://github.com/didoun31770-ui/tourisme-mutualise/actions/runs/48640119364

Décision utilisateur — rétention DT-017-F : conserver uniquement la dernière base validée et la version validée immédiatement précédente (pas nécessairement la veille calendaire si collecte échouée). Aucun historique quotidien, hebdomadaire ou mensuel. Construire le candidat en staging temporaire, vérifier intégrité et complétude, promouvoir atomiquement, puis supprimer la sauvegarde devenue obsolète. En cas d'échec, conserver les deux versions intactes. Prévoir test de rotation, échec et rollback ; politique actée, implémentation et stockage durable encore à faire.

Orientations validées par utilisateur : collecte intégrale quotidienne sous réserve des modalités API ; filtrage des événements expirés indépendant de la collecte, gestion des occurrences récurrentes et dates incertaines, protection contre suppressions massives, favoris indépendants. Photothèque progressive mutualisée pour sites pérennes (cascades, sentiers, panoramas, patrimoine, villages), indépendante de la rotation SQLite. Pas de téléchargement massif ; droits de stockage et redistribution à vérifier avant acquisition, crédits et provenance conservés, déduplication et ressources séparées. Proposition à valider : quota, nombre de photos par site, résolution, stockage et traitement des médias temporaires. Développement et tests à faire.

Décision utilisateur photothèque : plafond initial 2 Go (2000000000 octets), aucune limite arbitraire de photos par site pérenne. Abandon des propositions 1 Go et 3 photos/site. Prioriser couverture des sites, qualité, diversité et droits ; optimiser sans dégradation excessive, dédupliquer, ne pas dépasser le quota. Proposition technique : alerte à 80 et 90 %, pas de suppression automatique des photos existantes sans politique validée. Stockage et droits à vérifier, aucun téléchargement engagé.

Décision utilisateur : photothèque 2 Go sur Google Drive personnel, dossier PHOTOTHÈQUE TOURISTIQUE MUTUALISÉE créé et vérifié. Référence privée conservée hors dépôt public. Les sites continuent à utiliser les URL sources autorisées ; aucun changement de diffusion ni partage public Drive. Préparer catalogue des candidats pérennes, vérifier droits, dédupliquer et tester transfert par petit lot avant acquisition progressive. Aucun fichier photo acquis à ce stade. Hébergement définitif différé.

## Décision de priorité — 10 décembre 2026
DT-017-C : REPORTÉ à une phase ultérieure sur demande utilisateur. Dossier Drive conservé, quota 2 Go, pas de limite par site, aucun téléchargement. Priorité au moteur/site mutualisé DT-008 et à la continuité DT-017-E/F. Les URL médias sont conservées dans SQLite et les exports ; disponibilité distante non garantie. Finaliser stockage durable des deux versions valides, export autonome, rotation et test de panne avant de déclarer la continuité opérationnelle. Filtrage temporel à implémenter. Aucun changement de site dans cette étape.

DT-017-F priorité exclusive jusqu'à clôture : export autonome commit 27433f1c160787655b6a0e9e0c817e5b8643251d ; CI 48643529310 en cours au contrôle. Workflow commit 629cc0e7c5b6496a9210ed7112a423cef16ff56c ajoute restauration sans réseau (unshare) et sans checkout source, comparaison binaire des exports. Tests à confirmer. Stockage durable, rotation, collecte quotidienne et validation navigateur restent à faire. Aucun changement des sites existants.

DT-017-F : CI hors réseau 48643631775 réussie. Rotation locale single-writer tools/rotation.py commit 7c1a195f66a45b3a0affa7fffa3a2a32a1d40082, test CI commit 6e64c44d48e69060e37e54e9e9057f592567f614. Manifeste atomique local, deux archives, rejet candidat invalide, repli sur précédente si corruption. Seuil provisoire baisse 20 % par territoire, à calibrer. Test en attente ; stockage permanent distant, collecte et intégration non réalisés.

DT-017-F : CI rotation locale 48644220256 réussie. Bootstrap stockage durable GitHub Releases (données déjà publiques, aucun fichier photo) workflow backup-bootstrap.yml commit 4ea5083da15d2cf986b50af538d1a898f197e845. Publication initiale adressée par SHA256, téléchargement et restauration hors réseau testés par le workflow ; résultat à confirmer. Pas encore de pointeur distant actif/précédent ni de rotation distante. Choix technique Releases, sans expiration automatique des artefacts Actions. Collecte quotidienne et intégration restent ouvertes.

DT-017-F : stockage permanent initial CI 48644876554 réussie. tools/remote_rotation.py commit cb8af7dd5eeb6f5f91b0e79af6aed2b4e2c4e7fa et workflow 7efa67f11bfad24bbaf1496c985d020c57ecff3f : publication par empreinte, téléchargement et validation avant promotion du manifeste snapshots/active.json par push Git, suppression de l'ancienne génération après promotion. Initialisation à vérifier ; une seule génération réelle initialement, rotation distante à tester sur générations distinctes, reprise des suppressions échouées et restauration distante automatique à finaliser. Collecte quotidienne et intégration restent ouvertes.

DT-017-F : CI 48645444387 réussie, manifeste actif vérifié (21634 entrées). remote_restore.py commit 39b8e162918d5f9d7a95af7c16bf9c1bae025931 ; workflow remote-recovery.yml commit 096ee2ac5b0f2074dab7d073cd7b92fac7801b12. Seconde copie initiale redondante du même contenu (compression différente), test de repli distant par manifeste temporaire simulant une release inaccessible, export hors réseau. Ce n'est pas une nouvelle collecte ; test à confirmer. Rotation de troisième génération distante et collecte quotidienne restent à valider.

DT-017-F : CI 48646107473 réussie, deux copies permanentes du même instant initial vérifiées, repli distant et reconstruction hors réseau réussis. DT-017-E : daily-refresh.yml commit 2ed6b2c911d89cbeed852addcb3b37d714041a6a, collecte complète quotidienne 03:15 UTC, pagination et export vérifiés avant promotion. BLOQUANT : secret DATATOURISME_API_KEY à configurer dans tourisme-mutualise (ne pas transmettre en chat). Première collecte réelle, rotation distante troisième génération, publication des exports consommables et test navigateur restent à valider. Photothèque reportée.

DT-017-E/F : première collecte réelle CI 48646671158 réussie après configuration du secret. Manifeste vérifié : active add5ebbbb1513b0ac96a86ca8be4bf4092f87558c6a195c3e3fc7a26094c737e (6792/9238/5655, total 21685), précédente 05ae21cba7b5e0a2fa5ba238740de733e0f437694444a1afaa33e21bb2afbd7f (21634). Promotion et suppression ancienne génération étape réussie. Planification quotidienne configurée, déclenchement planifié réel à observer. Publication des exports et validation navigateur restent ouvertes. Reprise : lire les deux registres, vérifier main et manifeste, finaliser publication indépendante et tests de panne sans toucher aux versions validées.

Publication : workflow publish-pages.yml commit b1053097c4ccca789832ffcb6d546189b7354a09. Restauration depuis Releases, export hors réseau, audit et déploiement GitHub Pages après collecte réussie. Source Pages GitHub Actions à vérifier/configurer ; CI et URL publique non encore validées. Aucun site existant modifié. Prochaine étape : vérifier déploiement, tester navigateur et raccordement sans régression.

Publication Pages : utilisateur a activé GitHub Actions, CI 48650624547 réussie. URL https://didoun31770-ui.github.io/tourisme-mutualise/. Test public HTTP/CORS, index, bandes et échantillon détails workflow test-publication.yml commit 88c452be61f19c1913b6bb09b2e5698297a2af6b ; résultat à confirmer avant raccordement. Aucun changement des sites existants.

CI 48652242040 : HTTP/CORS et premier index accessibles ; erreur du test TypeError car bandes JSON sont des listes, format historique confirmé dans export_verify.py. Correction du test uniquement commit c2463e980e1ae958dd0d65a80ca7badb5fcd57cd. Nouvelle CI à vérifier ; aucune modification des données ou sites.

DT-017 — V9.9.2 publiée Ispagnac : CI après fusion 48654788390 réussie ; capture smartphone utilisateur confirme version, carte et 1471 résultats à 30 km. Validation visuelle initiale uniquement. Reste première collecte déclenchée par cron et chaîne publication automatique ; autres portails non raccordés. Photothèque reportée. Reprise : lire les deux registres des deux dépôts, vérifier exécution cron et publication, traiter anomalies de continuité avant clôture.

## DT-PHOTO-001 — Campagne photographique Savignac-Mona
Priorité : haute. Statut : audit développé, exécution et validation à faire.
- Audit indépendant en lecture seule : `tools/audit_photos.py`, workflow manuel `.github/workflows/audit-photos-savignac.yml`.
- Inventaire des fiches avec/sans médias, URL distinctes, crédits, domaines et échantillon de fiches sans images. Source historique épinglée ; aucun média téléchargé et aucune fiche modifiée.
- Étapes suivantes : exécuter workflow, examiner résultats, comparer avec l'export courant et le rendu des fiches, puis concevoir la collecte complémentaire par UUID avec contrôles HTTP, droits et dédoublonnage. Ne pas déclencher de téléchargement massif ni publier de photos sans droits vérifiés.

### Audit exécuté — run 49906180833 (16/12/2026)
Résultat : 5 628 fiches Savignac, 2 511 avec candidats médias (44,6 %), 3 117 sans (55,4 %), 21 901 références, 21 749 URL distinctes, 21 900 références créditées, 1 non créditée. Sources quasi exclusivement cdt31.media.tourinsoft.eu. Aucun contrôle HTTP ou des droits, aucun téléchargement. **Anomalie importante** : `ispagnac-demo/tools/datatourisme_collect_radius.py` utilise encore l'ancien centre Savignac (43.52,0.98) ; la régénération du catalogue autour du château (43.48883,1.00875) doit être préparée avec précaution, sans écraser les données valides. Prochaine étape : audit comparatif des métadonnées API actuelles et de l'index existant, vérification des liens sur échantillon, enrichissement différentiel sans modification des fiches avant validation.

### Savignac — géographie et photographies (16/12/2026)
- Origine du château confirmée pour la collecte et l'index : (43.48883, 1.00875), fichiers `ispagnac-demo/tools/datatourisme_collect_radius.py` et `datatourisme_index_extended.py`, commits `fa323685` et `8c80a559`. L'ancienne base publiée et le workflow quotidien épinglé à une ancienne révision sont volontairement inchangés.
- Campagne préparée dans `tourisme-mutualise` : `tools/compare_savignac_photos.py` (`2884345e`) et workflow manuel `.github/workflows/savignac-photos-rayon-staging.yml` (`83207d5a`). Collecte API uniquement Savignac 60 km depuis le château en zone temporaire, comparaison des UUID, couverture géographique et nouvelles URL médias ; aucun téléchargement ni publication.
- **À faire, priorité haute :** exécuter workflow manuel, examiner rapport et éventuelles anomalies, vérifier liens et droits, produire une génération candidate complète, contrôler non-régression puis seulement actualiser la publication et la collecte quotidienne. Ne pas prétendre que le site est déjà actualisé. Aucune validation utilisateur encore.
