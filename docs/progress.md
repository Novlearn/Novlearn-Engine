# État et reprise

## Limite de swap réinitialisée après rechargement systemd — 2 décembre 2026

Les réparations ciblées ont rétabli les calculs sur les deux hôtes.
L'écart revient malgré une configuration Docker inchangée : c'est le
comportement décrit par [opencontainers/cgroups #74](https://github.com/opencontainers/cgroups/issues/74).
Le workflow porte maintenant le zéro sur le scope systemd du seul conteneur
Engine sélectionné ; il vérifie aussi le quota noyau et le calcul authentifié.

## Réparation du swap Engine production — 2 décembre 2026

La promotion échoue avec `Effective production swap limit is not zero` après
validation de staging. Le workflow manuel **Repair Engine production swap**
cible la release v0.2.3 sur `3152`. Il vérifie l'image, le Compose installé,
la publication loopback et l'isolation, puis réapplique les limites Docker
si nécessaire. Il confirme le swap nul, le même processus et un calcul
authentifié ; il ne redémarre ni ne redéploie.

## Quota staging rétabli, retour arrière production confirmé — 1er décembre 2026

Le [run de réparation](https://github.com/Novlearn/Novlearn-Engine/actions/runs/46628746338)
a réappliqué le quota au seul conteneur staging : swap effectif zéro, même
image, même processus, santé et calcul authentifié HTTP 200.
La [nouvelle promotion](https://github.com/Novlearn/Novlearn-Engine/actions/runs/46628867723)
a confirmé un verdict `correct` en staging avant et après la tentative.
Le helper production a échoué avant qualification ; `PRODUCTION_RESTORED`
confirme le retrait du projet et le retour à l'état initial. Aucun artefact
de token n'a été publié et aucun service Novlearn n'a été modifié.

Le correctif local place la copie du helper dans un répertoire privé sous
production plutôt que sous `/run`, sans présumer la cause du premier échec.
Il remonte la phase de l'échec, sans sortie brute du helper, et ferme la
capture SSH avant de propager le statut d'échec au runner.

## Première promotion Engine refusée au contrôle staging — 1er décembre 2026

Le [run production](https://github.com/Novlearn/Novlearn-Engine/actions/runs/46627850625)
confirme un port 3152 libre et le helper installé et autorisé. Il s'arrête
sur le calcul staging, avant génération du token ou écriture en production.
L'erreur de délimiteur `EOF` est secondaire : l'action SSH a échoué avant
de fermer son bloc de capture de sortie.

L'[audit staging en lecture seule](https://github.com/Novlearn/Novlearn-Engine/actions/runs/46628226586),
lancé avec `repair_swap=false`, confirme la bonne empreinte et le bon token,
mais `/healthz` à 200 ne se traduit pas par un host apte au calcul : `POST /run`
retourne 503 `unavailable`. Le cgroup expose `memory.swap.max=max` et le
lanceur sort sur la conversion de cette valeur, avant démarrage du worker.
Aucun conteneur n'a été changé. La réparation du seul quota staging doit
être autorisée avant toute relance de promotion.

## Préparation de la promotion production sans SSH local — 1er décembre 2026

L'API GitHub indique que le [déploiement staging du tag](https://github.com/Novlearn/Novlearn-Engine/actions/runs/44165765404)
est passé à `inactive` le 23 novembre à 10:28:52 UTC, quatre secondes après
le `success` du [run d'audit staging](https://github.com/Novlearn/Novlearn-Engine/actions/runs/45156440918)
dans le même environnement. C'est cohérent avec
[l'inactivation automatique documentée par GitHub](https://docs.github.com/en/rest/deployments/statuses#create-a-deployment-status),
pas avec un arrêt du conteneur : le dernier audit du 29 novembre restait sain.
Le filtre sur le dernier statut non `inactive` renvoie `success` pour le tag.

Le workflow de promotion existant vérifie maintenant cette preuve historique
et exige la preuve en direct sur le VPS avant toute écriture. Il prépare
uniquement l'environnement production, qualifie son host local et effectue
le retour arrière si les sondes échouent. Après qualification, le responsable
Novlearn reçoit uniquement un chiffré. Comme pour staging, le script
PowerShell déchiffre avec la clé privée locale et copie `ENGINE_TOKEN`
dans le presse-papiers sans affichage. Voir
[la procédure](DEPLOYMENT.md#première-mise-en-service-de-la-production).
Aucun run production ni transfert de secret n'a été exécuté ; la clé
publique du destinataire doit être configurée avant le premier run.

Contrôles locaux : cinq tests Python ciblés réussis (sondes, restauration,
identité, loopback et aller-retour RSA avec OpenSSL), syntaxe YAML/Bash,
Prettier, `git diff --check`, `npm.cmd ci` et `npm.cmd pack --dry-run`.
Le parcours PowerShell avec GitHub et presse-papiers simulés confirme la
préparation, la copie sans affichage et le refus d'un run en échec.
`npm.cmd run check` passe build, types, lint et format ; Vitest a signalé
des échecs du host natif Windows. Aucun changement de protections ni
qualification distante n'est déduit de ces contrôles.

## Première mise en service Engine production — bloquée — 1er décembre 2026

Le [run de release staging](https://github.com/Novlearn/Novlearn-Engine/actions/runs/44165765404)
a réussi. Le [dernier audit staging](https://github.com/Novlearn/Novlearn-Engine/actions/runs/46260596616)
confirme le 29 novembre sur le port 3151 : santé HTTP 200, calcul authentifié
HTTP 200 et empreinte attendue
`3068549e521d1f643ced8564e94ad645dbccace22a9ec173c912530af3766028`.
Le SHA-256 a été recalculé en mémoire sur l'archive npm publiée de v0.2.3
et correspond à cette empreinte. La référence
d'image publiée, non déployée en production par cette intervention, est
`ghcr.io/novlearn/novlearn-engine-host@sha256:52cd0f85fb6cbee0c91f3cc60e793f43af8e75ee5ce95d439115f4adf221596d`.

Les commandes de lecture `gh run view`, `gh run list`, `gh api`,
`gh release view`, `gh release download` et `gh workflow view` confirment
que le seul déploiement staging associé au tag (`7865101249`) est désormais
`inactive`, et que le workflow production sur `main` exige `success` pour
ce tag. L'audit réussi est associé à `main`, pas au tag. L'inventaire SSH
local n'a trouvé ni clé ni agent utilisable ; les secrets de déploiement
GitHub existent, mais le workflow production ne fournit pas d'accès de
préflight au VPS. Port 3152, helper installé et droits sudo non vérifiés.

Aucun run production lancé, aucun token généré ou transmis, aucune sonde
production exécutée et aucun service ou secret distant modifié. La
[procédure de première mise en service et de retour arrière](DEPLOYMENT.md#première-mise-en-service-de-la-production)
prépare la reprise. Aucun contrôle npm ni navigateur n'a été exécuté pour
ce constat d'infrastructure.

## Diagnostic staging et correction locale PB-007 — 17 novembre 2026

La définition active staging de l'exercice 63 a été lue en mode consultation :
version `ab854a70-88f5-4455-8960-fec693ad7359`, révision 1, empreinte
`72b6b7781d692a3d0c9d1b3198bdaa3d364ba761a0f433c43ef71a4f16434d5b`. Le graphe
sur `[-3,3]` utilise `(x/3)\\sqrt[3]{x^2}-2\\sqrt[3]{x}`. CortexJS le représente
avec des nœuds `Root` d'indice 3 ; le profil Engine précédent n'admettait que
l'indice 2, ce qui causait le refus `unsupported-expression` repris par
l'intégration en HTTP 422.

Le sampler accepte maintenant les racines réelles d'indices 2 et 3 seulement.
La racine carrée garde son contrôle de domaine ; la racine cubique est définie
sur les radicandes réels négatifs aussi. Le test ciblé `tests/graph-sampling.test.ts`
passe (31/31) après compilation.

`npm.cmd run check` passe build, typecheck, lint et format, puis la suite globale
échoue dans les processus natifs Windows et deux tests CLI. Le contrôle isolé
du host retourne `unavailable`, et le test CLI n'obtient pas le résultat moteur
attendu. Aucun ajustement du watchdog ou des protections n'a été fait. La
commande complète n'a pas produit de rapport final exploitable et a été
interrompue après les premiers résultats ; ces tests ne sont pas déclarés
passants. La vérification staging reste à refaire après une release Engine et
une adoption Novlearn ; le HTTP 429 de la capture demande encore une preuve
distincte côté Novlearn.

## Release corrective 0.2.2 — achevée — 15 novembre 2026

À la suite de l'échec staging de l'exercice 14, l'archive attendue par Novlearn
ne correspond pas à celle annoncée par le host staging. L'utilisateur a autorisé
une release Engine distincte puis le réalignement du consommateur. La PR Engine
#8 est fusionnée, sa CI passe, et `v0.2.2` est publiée et déployée sur le staging
Engine (workflow `43724930613`). La PR Novlearn #21 est fusionnée ; l'application
est réalignée sur le tarball exact SHA-256
`0a691f331ac1fb6c5cc33157414998a7907ab1e362385d6a4720230ae36a98e6` et son
déploiement staging `43740176640` passe.

En parcours élève, l'exercice 14 s'ouvre et accepte les racines sans accolades ;
l'exercice 49 valide et révèle son intervalle en notation française. L'exercice
63 demeure indisponible, cause diagnostiquée dans la section PB-007 ci-dessus.
Ces vérifications ne qualifient pas la production.

## Audit des problèmes PB-001 à PB-007 — 14 novembre 2026

L'audit croisé des sept signalements est consigné dans
[le registre](problems.md), avec un prompt de transmission à Novlearn. Les
captures ont été lues ; elles restent des preuves visuelles, sans le LaTeX
exact, la définition officielle complète ni l'identité de la version staging.
Les sources locales de Novlearn ont été inspectées en lecture seule.

PB-001 : la règle serveur locale compte uniquement `incorrect` et termine une
question ouverte après deux réponses incorrectes ; la demande porte donc sur
l'explication visuelle côté Novlearn. PB-002 : Engine expose déjà des états et
codes de correction distincts ; le renderer local regroupe `indeterminate` et
`error`, sans besoin démontré de nouveau contrat Engine. Aucun de ces deux
problèmes n'est déclaré résolu sur staging.

PB-003/004 : le profil `set` Engine accepte une liste CortexJS `a;b` ou un
singleton non entouré d'accolades, conserve la source, et garde l'interprétation
distincte des profils scalaire et intervalle. Les comparaisons exactes rejettent
`12;3`, une racine seule ou une valeur supplémentaire ; les comparaisons
indéterminées restent telles quelles ; une syntaxe incomplète est invalide.
Tests de régression ajoutés. Reproduction de la capture reconstruite, pas
requête MathLive/staging enregistrée.

PB-005 : valeur officielle et chemin de rendu exact non disponibles ; pas de
changement Engine attribuable. PB-006 : source de choix non retrouvée ; la
réécriture des options pourrait affecter la forme pédagogique et créer des
collisions, donc correction de donnée ou renderer à qualifier côté Novlearn.
PB-007 : aucune définition staging ni sortie du sampler accessibles ; aucun
défaut Engine établi. Le 429 local Novlearn confond un travail du même
propriétaire avec une saturation des deux places globales. Aucun quota n'est
modifié. Les preuves nécessaires et critères de transfert figurent dans le
registre.

Contrôles réalisés : `npm.cmd ci` passe après une première tentative bloquée
par DNS (`registry.npmjs.org`), puis autorisation d'accès réseau.
Dans `npm.cmd run check`, build, TypeScript strict, lint et format passent ;
Vitest termine avec 37 fichiers passés, un fichier échoué, 1 643 tests réussis
et un échec : le test
de host Windows reçoit `timeout` après 7,1 s sous la charge de la suite. Le
rejeu isolé `npm.cmd exec vitest -- run tests/node-host.test.mjs` passe (31/31).
Avec le répertoire temporaire Vitest redirigé vers `.cache/vitest-tmp`, le
fichier de régression collections passe (98/98), y compris la conservation des
octets source ; la sélection ciblée précédente
passe aussi (8/8). `npm.cmd pack --dry-run` passe et inclut 189 fichiers ; aucune
release, empreinte publiable ou archive de livraison n'est créée. Pas de test
navigateur, parcours staging, publication ni CI distante lancés. La commande
`check` complète reste notée comme ayant un échec de délai transitoire, même si
son rejeu isolé réussit.

## Registre des problèmes utilisateur — 13 novembre 2026

Création de [problems.md](problems.md) à la demande de l'utilisateur pour
consigner les problèmes avant correction : décompte des essais, précision des
messages, bonnes racines rejetées sans accolades et réponse `12 ; 3` sans
verdict. Les deux captures originales sont conservées dans `docs/assets/problems`.
La préférence pour une saisie des solutions sans accolades est enregistrée ;
son implémentation et le dépôt responsable restent à déterminer après diagnostic.
Les observations staging, les lectures de code local et les appels locaux de
préparation sur le package installé 0.2.1 sont explicitement distingués.
Aucun code fonctionnel, dépôt consommateur ou environnement distant n'est modifié.
Le signalement suivant PB-005 ajoute l'affichage d'une borne de réponse attendue
peu simplifiée et le mélange de conventions de parenthèses d'intervalle, avec
une capture conservée. Sa formule interne et la responsabilité de rendu restent
à diagnostiquer.
Un HTTP 409 sur la soumission d'un DS avait été ajouté provisoirement au registre,
puis retiré après reclassement : il concerne le flux backend/RPC de NovLearn et
ne doit pas figurer parmi les problèmes Engine. La capture copiée dans ce dépôt
a aussi été retirée. L'analyse locale du code NovLearn est restée en lecture
seule ; aucun appel staging ni changement dans NovLearn ou la base n'est effectué.
Le signalement PB-006 consigne ensuite les facteurs multiplicatifs égaux à 1
visibles dans les propositions d'un QCM sur les suites géométriques. La capture
est conservée ; l'origine des chaînes et la responsabilité du renderer restent
à établir.
Lecture croisée du code local Engine/NovLearn : l'adaptateur historique et
l'instanciation Engine préservent le texte des options (avec substitution des
paramètres), puis le renderer NovLearn le transmet à KaTeX sans simplification.
La source exacte de l'exercice n'a pas été retrouvée ; la cause la plus probable
est une proposition LaTeX rédigée avec des facteurs 1. Une correction globale
relèverait du renderer et d'une décision pédagogique, tandis qu'une correction
de ce seul QCM relève de sa donnée source. Aucun code fonctionnel n'a été changé.
Le signalement PB-007 documente l'échec de rendu du graphique de l'exercice 63
(422), suivi d'un refus de concurrence (429). Le code local attribue le premier
au contrôle de résultat du sampling graphique dans l'intégration NovLearn et le
second à son verrou de calcul. La définition effectivement utilisée sur staging
et le résultat du sampler restent à relever pour savoir si le tracé est hors
profil ou invalide.
Contrôles documentaires : Prettier ciblé (`--write` puis `--check`) et
`git diff --check` passent ; `Get-FileHash -Algorithm SHA256` confirme que les
copies des captures sont identiques aux originaux. `npm.cmd ci`,
`npm.cmd run check` et `npm.cmd pack --dry-run` ne sont pas exécutés pour cette
modification documentaire ; aucune suite navigateur ni CI distante n'est lancée.

## Réparation ciblée de la limite swap staging — 13 novembre 2026

La trace fournie relève `memory.swap.max=max` puis un `ValueError` ligne 92 du
lanceur, avant création du worker. Le refus est cohérent avec la lecture entière
de cette valeur et l’exigence de swap nul. Le motif de l’écart entre la limite
attendue et la limite effective n’est pas encore établi.

Sur demande explicite de réparation, le workflow existant reçoit une option
`repair_swap`, désactivée par défaut. Elle réapplique les limites mémoire/swap au
seul conteneur staging après contrôles de support et de persistance Compose,
sans changer d’image, de token ou de processus. La réception exige les valeurs
cgroup réelles puis un calcul authentifié. Le lanceur et ses protections ne sont
pas modifiés. Quatorze tests Python locaux passent, dont le refus de la
production, l’absence de support swap, la dérive Compose, la vérification de la
limite effective et l’idempotence. Le parsing YAML, la compilation des programmes
Python embarqués, le format et le diff sont vérifiés ; la syntaxe Bash des deux
étapes est vérifiée localement sans exécution de leurs commandes.

Après autorisation explicite de publier `3312f10` sur `main` et de lancer
`repair_swap=true`, le run [43470947643](https://github.com/Novlearn/Novlearn-Engine/actions/runs/43470947643)
réussit. Docker annonçait déjà mémoire/swap à 402653184 octets et le Compose
persistant correspondait, mais la limite cgroup swap était `max`. La
réapplication ciblée donne `memory.max=402653184`, `memory.swap.max=0` et
`pids.max=64`, avec la même image et le même processus. Le calcul authentifié
répond HTTP 200, transport et calcul valides, identifiant et archive vérifiés,
sans redirection ; `AUDIT_RESULT=PASS`. Le motif initial de la dérive cgroup
malgré la configuration Docker correcte n’est pas établi par cette réparation.

La vérification navigateur sur la session staging existante confirme ensuite le
chargement réel de `/exercices?id=8`, titre « Limite », énoncé et champ de réponse
affichés après actualisation. Aucune réponse d’élève n’est soumise. Aucun
redémarrage, changement de version, secret, fichier Compose partagé ou service
de production n’a été nécessaire. La réparation ne livre pas les corrections
PWA préparées dans la PR Novlearn #19.

## Sonde du lanceur Engine staging — 13 novembre 2026

Les traces fournies par l’utilisateur montrent un conteneur healthy, une
configuration staging cohérente et aucun événement OOM, mais un calcul
authentifié HTTP 503 / `unavailable` en environ 39 ms. Le contrôle `/healthz`
conserve le résultat du calcul de démarrage ; il ne rejoue pas chaque calcul.
La cause système précise reste à identifier.

Le workflow d’audit existant reçoit une seconde étape, exécutée après échec de
l’audit initial sauf annulation. Elle relève les compteurs cgroup de processus
et instrumente en mémoire le lanceur installé pour afficher fonction, ligne,
type d’exception et errno, sans message privé ni environnement. Les protections
du lanceur, les quotas et les fichiers du conteneur sont préservés. Le délai du
job passe à huit minutes pour couvrir les deux étapes bornées à trois minutes.

Contrôles locaux : six tests Python réussis (refus, errno sans message privé,
succès, sélection staging et collecte filtrée), parsing YAML et compilation des
programmes Python embarqués réussis, Prettier ciblé et `git diff --check` réussis.
Le comportement Linux/Docker réel et la sonde sur VPS restent à vérifier.
L’utilisateur demande explicitement de conserver seulement `main` parmi les
branches locales et d’y committer ce changement. Aucun workflow distant, accès
VPS, redémarrage, déploiement ou push n’est exécuté pour cette préparation.

## Documentation d’exploitation après publication 0.2.1 — 5 novembre 2026

L’audit de `main` (commit `566bb64`) confirme six workflows actifs :
CI, release/staging, redéploiement staging, promotion/rollback production,
tests Apache sur runner et réparation Apache staging. Les anciens workflows de
bootstrap et de récupération chiffrée du token sont déjà absents de la branche
courante. Les guides de déploiement, release, roadmap et API ont été réconciliés
avec cet état ; le rapport documentaire isolé a été retiré après vérification de
ses références. Les archives de release, manifestes, empreintes, fixtures et
captures référencés par les scénarios de rejeu ou certification sont conservés.

Aucun merge, publication de release ni déploiement n’est réalisé par ce nettoyage.
Cette entrée décrit l’état du dépôt et ne constitue pas un relevé des fichiers
locaux ni des ressources Docker du poste.

## Diagnostic indépendant et qualification de l'image publiée — 5 novembre 2026

Le run `42063541954` s'arrête avant écriture sur une hypothèse incorrecte du
validateur : toutes les directives de l'include Certbot devaient commencer par
SSL. Cette règle est supprimée. LogFormat et les conteneurs sont acceptés ;
les includes restent intacts et leur routage éventuel est signalé pour revue.
Inspect affiche désormais le diagnostic masqué et les sondes avant de tenter
de préparer un candidat ; un candidat refusé n'interrompt plus la collecte.

Apply vérifie l'identité de l'archive, un calcul local et un calcul public
authentifiés, les deux refus 401 HTTPS et la stabilité HTTP de `/` et `/accueil`.
Une erreur de réception dans la transaction restaure Apache. Le client de sonde
ne suit aucune redirection et ne passe pas le token en argument de processus.
La CI ajoute l'image Engine 0.2.1 publiée, épinglée par digest, au banc Apache.
La réception VPS et la qualification Admin restent distinctes de cette CI.

Contrôles de cette correction : 19 tests Python locaux PASS ; Prettier ciblé,
parsing YAML et `git diff --check` PASS. La CI Apache du run `42073232683`
(job `127406483254`) passe : première phase 20 PASS / 1 skip explicite du
conteneur non encore démarré, puis deux tests d'intégration PASS après démarrage
de l'image publiée 0.2.1, dont le test avec cette image. Le réseau, TLS et la
configuration complète du VPS ne sont pas remplacés par cette preuve runner.
La session ne dispose pas d'un moyen opérationnel de lancer un nouveau workflow
GitHub ; aucun run VPS, merge ou déploiement n'est effectué dans cette mission.

## Blocs Apache imbriqués — 5 novembre 2026

Le run `42060507764` confirme le vhost staging ligne 74 et HOST_PORT=3151,
puis refuse sa structure imbriquée avant toute écriture Apache. La correction
conserve les blocs et les lignes continuées, suit les ouvertures/fermetures et
applique l'exclusion exacte `/run` aux redirections à chaque profondeur.
Les autres directives, les autres vhosts, les sauvegardes et le rollback sont
préservés. Les fixtures couvrent des structures représentatives ; les logs
ne contiennent pas le texte intégral du vhost VPS. Treize tests locaux passent ;
le test avec Apache réel est exécuté séparément par la CI Linux. Aucun workflow
VPS n'est déclenché et aucun accès SSH direct n'est utilisé dans cette correction.

La CI dédiée de la PR #5 passe les 14 tests sans skip, dont Apache réel,
job `127363811939`. Cette preuve porte sur le runner, pas sur le VPS ni Admin.

## Refus du mode inspect — 5 novembre 2026

Le run `42056334750` trouve le vhost actif dans
`/etc/apache2/sites-available/novlearn.fr-le-ssl.conf` et confirme le port
3151, puis échoue avant toute écriture Apache : la seconde recherche textuelle
exige un ServerName littéral et un `SSLEngine on` dans le même bloc. Les logs
ne donnent pas le contenu du vhost et ne permettent pas d'identifier laquelle
de ces hypothèses est fausse. La sélection utilise désormais le numéro de ligne
fourni par `apachectl -S`, avec vérification du nom staging et du port 443.
Un nom quoted/schéma/port et TLS hérité sont admis ; les vhosts partagés avec
la production restent refusés. Un diagnostic structurel limité aux lignes,
noms et présence des directives TLS aide à qualifier un éventuel nouveau refus.
Le contenu complet et les secrets ne sont pas journalisés. Aucun workflow VPS
n'est relancé par cette correction ; sauvegarde et rollback restent inchangés.

## Route publique Engine staging — préparation du 5 novembre 2026

Le constat utilisateur est un POST `/run` public redirigé en 307 vers
`/accueil`. Le bootstrap réussi `41818738477` utilisait le port staging 3151.
Le nouveau workflow manuel `repair-staging-apache.yml` vérifie ce port contre
le `.env` staging et Docker, puis cible uniquement le vhost HTTPS staging.
Sauvegarde, configtest, reload gracieux et retour automatique sur erreur sont
prévus, avec restauration manuelle par identifiant de sauvegarde.
Procédure et limites : [réparation Apache staging](apache-staging.md).

Six tests Python locaux passent (patch exact, préservation, refus et erreurs
de transaction) après avoir dirigé TEMP/TMP vers un dossier autorisé du dépôt.
La première tentative utilisait un répertoire temporaire Windows inaccessible.
`npm.cmd run check` passe build/types/lint/format puis échoue au chargement de
33 suites sur leurs caches sandbox ENOENT ; 151 tests passent dans 5 fichiers.
`npm.cmd pack --dry-run` passe (189 fichiers). Le test Apache réel est préparé
en CI sur runner jetable, pas exécuté localement. Aucun workflow VPS déclenché,
aucun accès SSH direct, aucun merge ou déploiement production. La réception
publique 401 puis la qualification Admin Vercel restent à réaliser.

La CI dédiée de la PR #3, run `42050956362`, job `127326603914`, passe
les sept tests sans skip, dont le routage sur un vrai Apache de runner Linux
et les cas de retour arrière. Elle ne contacte pas le VPS.

## Diagnostic et recréation Engine staging - 5 novembre 2026

Le run Engine `41924601043` a déployé le digest 0.2.1 avec succès.
Le run Novlearn `42006269028` observe ensuite HTTP 503 sur un calcul
authentifié. Son diagnostic inspecte `ENGINE_TOKEN`, alors que bootstrap,
Compose et serveur Engine utilisent `ENGINE_API_TOKEN`. Cette absence ne
prouve donc pas un défaut de chargement du token.

Le workflow manuel staging ajoute une comparaison privée du token du fichier
staging avec celui du conteneur, une sonde `/run`, puis la recréation du seul
service `engine` du projet staging avec le digest et le token existants.
La sonde est répétée après disponibilité. Aucun token n'est affiché, aucun
fichier/service de production ni dépôt consommateur n'est modifié.
Le workflow Engine `42007563347`, exécuté depuis
`fix/staging-authenticated-redeploy` au commit `37e7612`, est PASS.
Avant recréation : `ENGINE_API_TOKEN_present=true staging_env_match=true`,
puis HTTP 503 / `unavailable`. Après recréation : même token, HTTP 200 et
`ok=true`. Le problème n'était donc pas un token absent ; la cause interne de
l'indisponibilité initiale n'est pas établie par ces sondes.

Le rejeu du contrôle Novlearn `42006269028` (tentative 2, job `127178686928`)
confirme `/healthz=200`, `authenticatedCalculation=true` et des empreintes
requête/réponse identiques à la release 0.2.1. Il échoue ensuite sur le contrôle
Apache `/api/exercises` vers Next port 3001, hors du périmètre Engine demandé.
Apache et les sources Novlearn restent inchangés ; aucun merge dans main,
aucune nouvelle image/release, aucun déploiement production.

Contrôles locaux : `git diff --check`, Prettier ciblé et
`npm.cmd pack --dry-run` PASS. `npm.cmd run check` passe build, types, lint et
format, puis échoue : 33 suites ne chargent pas leur cache temporaire sandbox
(ENOENT), un test host Windows dépasse son délai ; 172 tests passent.
Bash local est refusé et Docker Desktop indisponible ; le script Bash a été
réellement exécuté avec succès par le workflow staging distant.

## Publication Engine 0.2.1 et relance staging — 4 novembre 2026

Le run CI `41887866785` passe sur Ubuntu et Windows, ainsi que le job
`host-container`. Le tag `v0.2.1` cible `8513666` et la release GitHub est
publiée. L'asset exact `novlearn-exercise-engine-0.2.1.tgz` porte le SHA-256
`6d1d52f38297d6f91be0eaa4aea57eb63f61973eae4cc83d86fd0aa6651dd85a` ; l'image
GHCR publiée est épinglée par digest
`sha256:d1916edf981fd23b57f543937d83411df77b7dc5da290e24db9f41cbf544a4ea`.

Le job de déploiement initial `41889427068` a échoué avant toute modification
du VPS staging : l'action SSH a reçu une valeur masquée, le validateur dans le
checkout a accepté l'entrée et le helper root déjà installé a refusé son ancien
format de jeton. Le workflow de relance `41920817429` a ensuite confirmé que le
helper root déjà installé sur le VPS conserve l'ancien validateur ; aucun
conteneur n'a été mis à jour. Le VPS confirme une session root issue du workflow
de bootstrap. Le correctif ajoute donc un exécutable séparé
`novlearn-engine-deploy-staging`,
strictement limité à staging, installé après transfert temporaire et vérification
de son SHA-256. Le helper partagé de production n'est pas remplacé. La migration
Novlearn attend toujours un déploiement staging sain. Aucun secret n'a été lu ni
affiché et aucun conteneur de production n'a été touché.

Le correctif `11254b5` et la CI `41921624551` sont verts sur Ubuntu et Windows,
avec le job `host-container` et les nouveaux contrôles de syntaxe/format du
jeton. Le run staging `41920817429`, lancé sur la version précédente, reste en
échec ; il doit être relancé depuis le workflow mis à jour avant d'engager la
migration Novlearn.

## Contexte initial de réconciliation Engine 0.2.1 — historique

L’audit distant confirme `main` à `968696a9929614f04021dc53f7669e8c305adf4e`,
avec la CI de ce commit réussie, la release `v0.2.0` publiée et `v0.2.1`
encore absente à l'audit initial. Le tag publié contient des modules
`remote-host`, mathématiques et tests qui n’avaient pas été réintégrés dans
`main`. Le package Novlearn staging consomme ces interfaces et épingle
l’archive `v0.2.0` par SHA-256.

Le commit `63b7235` restaure ces sources et tests, garde le serveur HTTP et le
worker de `main`, et ajoute un test du client exporté contre le gestionnaire
HTTP actuel.
Le workflow de release empaquette une seule fois sur Windows pour inclure le
lanceur natif, puis vérifie et transfère ces mêmes octets au job Linux, qui bâtit
l’image GHCR et attache le tarball exact et son SHA-256 à la release. Le seul
déploiement automatique reste l’environnement GitHub `staging`.

Contrôles locaux réellement exécutés : `npm.cmd ci` PASS ; tests ciblés des
interfaces restaurées et du package, **66/66 PASS** ; `npm.cmd pack --dry-run`
PASS, 189 fichiers ; `npm.cmd run smoke:package` PASS. Les empreintes des
tarballs construits localement diffèrent entre builds Windows, car le build
compile le lanceur natif ; elles ne sont donc pas déclarées comme l’empreinte de
release. Le run CI `41881350792` a révélé 6 assertions en conflit avec les
limites d’admissibilité de `main` et une assertion de replay qui comparait à
l’identique le texte mathématique historique et sa nouvelle présentation
normalisée. Les limites d’exposant de `main` sont rétablies pour le formulaire
pédagogique `power-of-e`, et le replay conserve la fixture observée en séparant
champs fonctionnels et présentation normalisée. Le run CI `41885496618` a
ensuite échoué sur les cas `e^{20}`, `e^{-1/4}` et `e^{-1/5}` : la borne ne doit
pas restreindre les exponentielles rationnelles exactes du domaine réel général,
et leur affichage doit rester réadmissible. La borne `[-16, 16]` est maintenant
appliquée uniquement selon le formulaire `power-of-e` ; la sérialisation garde
les puissances rationnelles de `e` sous une forme réadmissible. **241 tests
ciblés** catalogue/grading/log-affine/replay passent localement ; build, types,
lint, formatage, `npm.cmd pack --dry-run` (189 fichiers) et le smoke test package
passent. L’empreinte du smoke local est variable et n’est pas celle de la
release. Vitest complet reste bloqué sans résultat observable dans le runner
Windows local. Le run CI `41887866785` a ensuite passé la suite complète sur
Ubuntu et Windows, et le job `host-container`. La release, l'archive et l'image
sont détaillées en tête de ce document. Le correctif du filtre a été poussé dans
`505e181` ; son CI `41892821636` est vert. Le déploiement staging doit encore
être déclenché manuellement avec le nouveau workflow dédié, puis sa santé vérifiée
avant de reprendre la migration Novlearn.

## Lecture chiffrée du token staging — 4 novembre 2026

L'utilisateur cherche à récupérer le token staging sans demander l'accès SSH à
l'administrateur. Ajout d'un workflow manuel sur main et d'un script qui utilisent
les trois secrets VPS existants. Le token est lu sur le VPS et chiffré avec la
clé publique RSA fournie ; seuls les octets chiffrés sont affichés dans Actions.
La clé privée reste locale, hors Git, dans un répertoire à accès Windows limité.
Les configurations VPS, les tokens et les services ne sont pas modifiés ; seul
un dossier temporaire contenant la clé publique est créé puis supprimé.

Vérifications locales : syntaxe Bash, chiffrement et déchiffrement RSA-OAEP
SHA-256 sur un token factice, absence de sa valeur claire dans la sortie et refus
de clé/token malformés passent. La lecture réelle du VPS reste à effectuer après
publication. Aucun token n'est affiché dans la conversation ni ajouté à Vercel.

## Bootstrap réussi et correction du conteneur CI — 4 novembre 2026

Le run GitHub `Initialize Engine VPS #4` a terminé le bootstrap avec le compte
existant : les fichiers de déploiement et tokens sont installés, aucun conteneur
n'a démarré et Apache n'a pas été modifié. La CI `#13` du commit `33adc4b` a
réussi sa matrice Ubuntu/Windows mais échoué à la disponibilité du host Docker.

Deux causes ont été reproduites localement. L'image installe `python3-minimal`
sans les modules standard requis par le lanceur (`ModuleNotFoundError: ctypes`).
Après installation de `python3`, le smoke reste non sain sans `--init` : Node
est PID 1 et le lanceur refuse ce parent pour garantir sa terminaison. Compose
utilise déjà `init: true`. Le Dockerfile installe désormais Python complet et
importe le vrai lanceur pendant le build sans exécuter sa fonction principale.
Le smoke CI utilise `--init` et affiche l'état limité du conteneur, ses logs et
la réponse de santé en cas de refus, sans afficher sa configuration ni son token.

Vérifications locales : construction de l'ancienne image, reproduction du module
manquant, build corrigé, reproduction du 503 sans init et smoke CI corrigé avec
`/healthz` puis calcul authentifié réussis sous 384 MiB / swap 0 / 64 pids.
Le profil Compose passe également (read-only, utilisateur 1000, capacités retirées,
no-new-privileges, tmpfs) avec refus 401 sans token et 409 pour mauvaise archive.
La création d'un nouveau réseau Docker local est bloquée par l'épuisement de ses
plages ; ce contrôle Compose utilise donc un override local `network_mode: bridge`.
Le fichier de déploiement n'est pas modifié. Les conteneurs de test sont supprimés.
La nouvelle CI distante reste à observer après push ; aucune image GHCR ni aucun
déploiement VPS n'est effectué par ce correctif.

## Bootstrap avec le compte root existant — 4 novembre 2026

Le run GitHub `Initialize Engine VPS #3` a validé le préflight et copié les
fichiers, puis échoué avant le bootstrap : le compte SSH observé est UID 0 et
la validation refusait root. À la demande de l'utilisateur, le workflow et le
script acceptent désormais ce compte existant. La validation du nom reste
active et son erreur déclenche le nettoyage du dossier temporaire du run.
Le bootstrap n'ajoute aucune règle sudo pour root ; une initialisation ultérieure
avec un compte dédié peut donc créer sa propre règle limitée au wrapper.

La CI `#12` a réussi les vérifications Ubuntu et Windows, mais son job Docker a
échoué en attendant `/healthz`. Ce problème reste distinct et non corrigé ici.
Le présent changement ne lance aucun workflow ni aucune commande sur le VPS.

Vérifications ciblées : syntaxe Bash du bootstrap et du bloc SSH du workflow,
admission des noms root/non-root, refus des noms malformés, absence de règle sudo
créée pour root, création pour un compte dédié, réexécution et refus d'une règle
existante différente passent dans un dossier temporaire local. Format Prettier
des fichiers YAML/Markdown modifiés vérifié. Aucun bootstrap complet ni nouveau
build Docker exécuté ; le smoke conteneur rouge reste à diagnostiquer.

## Lancement manuel du CI — 4 novembre 2026

Le commit `4e911ea` de formatage est bien sur `main`, mais l'API GitHub ne
retourne aucune exécution CI associée. Le workflow est activé et écoute les pushs
sur `main`; la cause exacte de l'absence d'événement n'est pas établie. Ajout de
`workflow_dispatch` au CI pour permettre de contrôler un commit via Actions sans
modifier les workflows de release ou de déploiement. Aucun lancement manuel
supplémentaire effectué depuis ce correctif.

## Workflow manuel de pré-vérification et bootstrap VPS — 4 novembre 2026

Ajout local d'un workflow `workflow_dispatch` unique qui réutilise les secrets
du dépôt `VPS_HOST`, `VPS_USERNAME` et `VPS_SSH_KEY`. Le mode `preflight` vérifie
SSH, sudo non interactif, Docker/Compose, cgroup v2, outils, ports et état Engine
sans modifier la configuration ou démarrer de service. Le mode `initialize`
exige une phrase de confirmation, copie les trois scripts/configurations utiles
dans un dossier temporaire privé, puis lance le bootstrap VPS existant. Les ports
par défaut restent 3151/3152. La documentation précise les droits requis et le
fait que l'initialisation ne publie ni image ni conteneur et ne modifie pas Apache.

Aucun workflow distant n'a été lancé. Le compte VPS, son droit `sudo -n`, les
prérequis et les secrets réels ne sont pas observables localement. Le workflow,
les actions SSH/SCP, le bootstrap Linux et le préflight attendent une revue et une
exécution contrôlée sur GitHub; aucun déploiement n'a été effectué.

## Livraison locale CI/CD du host — 3 novembre 2026

La CI vise maintenant les PR vers `main` et les pushs sur `main`. Le host dispose
d'un adaptateur HTTP privé versionné avec token par environnement et sonde de
disponibilité. Docker/Compose, scripts bootstrap/déploiement/rollback, publication
GHCR par digest, staging automatique et promotion/rollback prod sous approbation
sont ajoutés. Instructions pour Alexandre dans [DEPLOYMENT.md](DEPLOYMENT.md).

Aucun secret GitHub, release, publication ou déploiement distant créé. Le VPS,
ses ports/cgroup, Apache et les GitHub Environments restent à configurer. Check
complet final : 1579/1579 tests ; `npm.cmd pack --dry-run`, smoke du package et
`docker compose config --quiet` passent. Le daemon Docker est inaccessible et
Bash est bloqué par l'isolation Windows ; image, scripts Linux et CI distante
non exécutés.

La revue du 4 novembre a ajouté au workflow CI un job Ubuntu qui construit
l'image et exerce le host conteneurisé sous limites mémoire/processus, avec
health check et requête authentifiée. Il attend le succès de la matrice
Node/Windows et n'utilise aucun secret. Contrôle local de reprise : `npm ci`,
pack dry-run, smoke du package et configuration Compose passent. Vitest n'a
pas terminé dans ce sandbox Windows : 26 suites ne trouvent pas les fichiers
temporaires Vitest (`ENOENT`), 7 suites et 158 tests passent avant l'échec ;
une relance avec `TEMP` explicite reste bloquée et a été interrompue. Le daemon
Docker local et Bash ne sont pas disponibles, donc le nouveau job conteneur
attend son exécution sur GitHub Actions. Aucun déploiement ni release réel.

## Extension locale des courbes — 21 octobre 2026

[Sampling D54 / Admin D10](graph-sampling.md) autorisé, en cours : 109 tests ciblés passent, dont 28 nouveaux cas de sampling ; build/types stricts passent. Le premier contrôle complet a terminé avec dix échecs conservés ; les correctifs ciblés passent et le second contrôle complet reste à exécuter. Host Linux et tarball restent à qualifier avant adoption Admin. Aucun critère, protection ou environnement distant modifié.

## Régression de disponibilité des figures Admin — 17 octobre 2026

La [correction ciblée](certification/numeric-render-cache.md), autorisée par
l’accord humain D51 / Admin D05, réduit les recalculs numériques exacts identiques
pendant une seule instanciation. Le profil Linux et son délai de cinq secondes
restent inchangés. Ni formule, diagnostic d’erreur, génération suivante ni autre
contexte n’utilisent ce cache. Le détachement final existant est conservé.

**1 540 tests / 30 fichiers, zéro skip**, build/types/lint/format et smoke du
tarball passent. Linux : six générations complètes en 2,41–2,64 s sous le délai
natif inchangé de cinq secondes, projections identiques, dix comparaisons
privées/diagnostiques exactes, sept opérations, 12 contrôles OS et huit parcours
historiques passent. L’archive qualifiée commence par d4d3abc4 ; la preuve garde
son SHA256 complet. L’Admin conserve son archive antérieure jusqu’à migration
locale de son empreinte SQL et adoption coordonnée ; aucun reçu n’est réécrit.
Aucune publication distante ni modification de protection Windows.

## Certification locale du profil Linux — 14 octobre 2026

L’utilisateur choisit Linux sous cgroup v2 borné. La [certification locale](certification/linux-requalification.md)
valide l’archive exacte 650128cd…9190290 : installation hors ligne, sept opérations
publiques, rejeu privé, projection et arrêt des workers. Les preuves source
Windows (1534 sans skip), Linux OS (12), historiques (8), Python/FastAPI (13) et
ESM/types/bundle passent séparément. Aucune nouvelle CI distante ou session
navigateur n’est annoncée. L’adoption applicative reste extérieure à ce bilan.

Les observations suivantes, notamment les refus Windows, restent historiques.

## Requalification locale — 13–14 octobre 2026

La [reprise autorisée](certification/windows-requalification.md) valide la suite
source standard : **1 534 PASS, 29 fichiers, aucun skip**, 377,21 s. Le smoke
renforcé du tarball installé reste **FAIL** : Smart App Control bloque le
launcher Windows non signé (Code Integrity 3077). La certification de l'artefact
Windows n'est pas acquise. Linux : 12 contrôles OS, 8 parcours historiques et
13 tests Python/FastAPI passent dans Docker local borné et sans réseau.

Aucune limite ou protection Windows n'est modifiée ; aucun environnement
distant ou CDC n'est touché. Le choix du runtime est demandé avant adoption.
Les sections suivantes conservent les observations historiques du 13 octobre.

## État actuel — 13 octobre 2026

### Audit de certification fonctionnelle V1 — 13 octobre 2026

Demande de certification exécutée dans le dépôt seulement. Rapport :
[certification/report.md](certification/report.md), résultats complets :
[corpus-report.json](certification/corpus-report.json). Le nouveau banc
`tools/certify-corpus.mjs` vérifie les huit adaptations autorisées sur quatre
seeds chacune : validation, éléments/questions, attendus, réponses simulées,
projection, sérialisation et rejeu. Il relève zéro réponse correcte rejetée sur
les cas certifiés ; les réponses invalides sont rejetées. Pour la ligne 6,
répondre `0` à `ln(k)` donne `indeterminate` aux quatre seeds, ce qui préserve
l’absence de preuve plutôt que d’affirmer `incorrect`.

Vérifications réelles : build, typecheck, lint et format PASS ; smoke du vrai
tarball dans un projet consommateur séparé PASS (Node/ESM/types/bundle browser).
`npm.cmd run check` échoue avec **1508 PASS / 25 FAIL**, 29 fichiers, 359,49 s.
Les 23 tests `node-host` et 2 tests CLI échouent avec `unavailable` au lancement
du worker isolé Windows. Le rapport du launcher est générique ; cause système
précise non établie. CDC-42 passe à « à requalifier », CDC-46 « non démontré ici »
et CDC-47/48 « partiel » dans la matrice. **Verdict courant : non prêt pour pilote
ni adoption**, malgré le cœur portable prêt à tester localement.

`npm.cmd pack --dry-run` PASS (157 fichiers). Python/FastAPI, nouveau navigateur
MathLive, cgroup Linux et CI distante non exécutés dans cette mission. CDC et trois copies
historiques sont restés inchangés en octets. Détails et correctifs priorisés dans
le rapport. Cette nouvelle preuve remplace les affirmations antérieures de
passage Windows pour l’état courant, sans réécrire leur chronologie.

**Dernier lot fonctionnel terminé : M12**, commit
`008d0ce78c93ae698f794180618d38402f87a216`. Le package privé 0.1.0, schéma 5,
est qualifié comme **V1 locale sur les profils documentés**. La
[matrice CDC](feature-coverage.md) conserve 48 lignes : 46 exigences P0/P1
qualifiées et deux exclusions explicites. Cela ne vaut pas adoption en production.

**Lot fonctionnel en cours : aucun.** Le complément d’outillage Prettier est
terminé après l’audit documentaire au commit `19bf028` ; aucun comportement
du moteur modifié. L’intervention initiale était un audit documentaire. Aucun
Goal actif dans cette session à l’ouverture ; arbre Git initial propre au commit
`0db2304`. L’audit a d’abord été livré sans commit. L’utilisateur demande ensuite
explicitement son commit documentaire local et un guide des tests/restes à faire.
Aucun push, publication, SQL ou déploiement autorisé par cette demande.

Les principaux livrables sont génération commune, données d’éléments,
multiquestions/QCM, correction sous preuve, formes, hôte/transport privés,
adaptations locales et preuves de distribution/rejeu. Les
[capacités et limites](features.md) décrivent leur portée exacte.

## Fiabilisation Prettier — complément d’outillage

Les scripts npm `format` et `format:check` ajoutent les globs négatifs quotés
`!.cache/**` et `!.npm-cache/**` pour exclure les caches dès leur énumération.
`.prettierignore` les filtrait déjà, mais après le parcours de la CLI 3.9.10,
trop tard pour éviter le `scandir` Python interdit. [D49](decisions.md#d49--exclure-les-caches-dès-le-parcours-prettier-12-octobre-2026).

`npm.cmd ci --cache .npm-cache --no-audit --no-fund` PASS, 132 packages, lock inchangé.
`npm.cmd run format:check` passe avec le cache Python toujours présent. Les sondes
confirment qu’un JSON mal formaté dans le cache est ignoré, mais qu’un JSON mal
formaté hors cache est signalé et retourne exit 1 ; sondes ensuite retirées.
`format` et `format:check` partagent les mêmes exclusions. Références protégées
inchangées, sans ajout de dépendance ou modification de droits/cache Python.

**Complément terminé ; bilan finalisé le 13 octobre 2026.** Le contrôle complet
de confirmation passe : build/types/lint/format puis **1533 tests / 29 fichiers
PASS sans skip**, en **595,96 s**, avec le timeout Vitest habituel et sans filtre.
Log : `.cache/prettier-fix-check-confirmation.log` (exécution du 12 octobre).

Le premier passage avait franchi Prettier puis terminé avec 1531 tests PASS et
deux timeouts à 5000 ms dans le groupe des infinis (570 s). Le rejeu ciblé des
sept cas passe en 2,58 s ; les 142 autres cas du fichier étaient hors sélection.
Le contrôle complet de confirmation ci-dessus passe ensuite sans cette sélection.
Aucun test désactivé, timeout relevé ou comportement mathématique modifié ;
la cause des fluctuations de durée reste à surveiller séparément.

`npm.cmd pack --dry-run` du 13 octobre PASS (157 fichiers). Les références
protégées et le lock restent inchangés. La correction concerne seulement les deux
scripts et leur documentation ; l’utilisateur demande explicitement leur commit
local le 13 octobre. Ce bilan accompagne le commit, sans push ni nouveau lot.
Les résultats de l’audit
documentaire ci-dessous restent historiques, notamment son échec de format.

**Points d’attention pour l’adoption :** les tests natifs Windows passent dans
cet audit, après un refus historique M9/M12 dont la cause d’évolution n’est pas
établie. Linux nécessite un cgroup v2 borné, avec mémoire partagée
et nettoyage sans SLO strict. Authentification/store/rendu des bancs restent
de démonstration. Registre/licence, production et catalogue complet sont séparés.
**Prochaine étape :** choisir explicitement une mission de la
[roadmap](roadmap.md#travaux-restants--non-engagés), sans relancer automatiquement
les lots livrés.

## Preuves de la livraison M12 — historiques

| Contrôle livré en M12      | Résultat consigné et limite                                                                                              |
| -------------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| Check complet Linux        | 1501 tests PASS, 32 tests Windows SKIP ; build/types/lint/format inclus, 478,61 s                                        |
| Python/FastAPI             | 13 tests PASS ; [tests](../tests/integration/python/test_vertical.py) et parcours HTTP infini                            |
| Isolation Linux            | 12 contrôles OS PASS sous 384 MiB/swap 0/pids 64 ; quota et récupération documentés                                      |
| Distribution               | Vrais tarballs Windows/Linux, Node/TS/bundle et navigateur réel ; [rapports](../tests/fixtures/release)                  |
| Persistance/rejeu/rollback | Deux archives réellement consommées, 11 corruptions refusées ; [rapport](../tests/fixtures/release/rollback-report.json) |
| Saisie/intégration         | 45 observations MathLive M7 et 17 M11 ; [MathLive](mathlive-compatibility.md), [banc vertical](demo.md)                  |

Ces suites et captures ne sont pas toutes réexécutées par la mission documentaire.
Les empreintes de tarballs précédents dans [release](release.md) identifient des
artefacts historiques ; changer le README peut changer l’archive suivante.
Le [journal archivé](archive/progress.md) conserve les commandes, échecs
intermédiaires, arbitrages, mesures, chemins de cache et preuves de chaque lot.

## Contrôles de la réorganisation documentaire

| Commande / contrôle réellement exécuté               | Résultat                                                                                                                       |
| ---------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------ |
| `npm.cmd ci --cache .npm-cache --no-audit --no-fund` | PASS, 132 packages installés, Node 24.19.0/npm 11.17.0, lock inchangé                                                          |
| `npm.cmd run check`                                  | Build/typecheck/lint PASS ; arrêt au format : `EPERM` lors du parcours du cache Python ; Vitest non atteint par cette commande |
| `npx.cmd vitest run` séparément                      | **1533 tests PASS / 29 fichiers**, sans skip, **502,23 s** ; Windows natif exécuté                                             |
| Prettier ciblé sur les 45 Markdown concernés         | PASS ; CDC/AGENTS/CHANGELOG préservés, aucun parcours des caches                                                               |
| Exemples                                             | README et usage compilés stricts avec imports publics puis exécutés ; exemple d’hôte compilé uniquement                        |
| Liens et conservation                                | Liens/cibles/ancres locaux vérifiés ; 12 archives préservées modulo repère/liens/format, 48 exigences inchangées               |
| `npm.cmd pack --dry-run`                             | PASS, 157 fichiers ; aucune publication                                                                                        |
| Git / empreintes                                     | Diff documentaire uniquement, `git diff --check` PASS ; CDC et corpus inchangés                                                |

Au moment de la livraison documentaire, le contrôle ciblé du format contournait
le parcours inaccessible du cache, sans modifier configuration ou permissions.
Le `check` global était alors **non passant** ; ce résultat historique n’est pas
présenté comme PASS. Le complément Prettier ci-dessus décrit le correctif ultérieur.
Les tests Windows qualifient les scénarios exécutés aujourd’hui ; les benchmarks
Python/Linux, captures navigateur et installations externes ne sont pas relancés.
Les scripts de vérification ad hoc et logs sont dans `.cache/docs-audit` et
`.cache/docs-audit-*.log`, hors distribution et Git.

Références protégées à comparer en fin de mission :

- CDC présent à `docs/CDC_référence.md` : SHA-256
  `ffb97d8f1b3401e462da6411d4dde671a06d9522a6d745e28d06fb2f2e9459ae`.
- Corpus et copie originale : SHA-256
  `0f4d1173a78f9bd41e88678704c212c5147627e7e5a42ee28eb398f25f41c3ae`.

Le [rapport d’audit](audit.md) donne inventaire, corrections et périmètre du diff.

## Reprendre après interruption

1. Lire [AGENTS](../AGENTS.md), [README](../README.md), ce document,
   [décisions](decisions.md) et le lot concerné dans [roadmap](roadmap.md).
2. Contrôler `git status --short` et `git log -5 --oneline`. Ne pas écraser un
   travail existant ; si une autre session développe sur cette branche, isoler
   l’intervention ou attendre sa stabilisation.
3. Identifier la mission et son autorisation actuelles. D35 décrit une ancienne
   mission autonome achevée ; elle n’autorise pas de nouveaux lots. Le commit
   documentaire est maintenant explicitement demandé par l’utilisateur.
   Le CDC demeure la cible fonctionnelle.
4. Consulter les profils, IDs CDC, tests et ADR pertinents. Rechercher une preuve
   historique dans les archives seulement si nécessaire ; ses anciennes listes
   de tâches ne constituent pas l’état courant.
5. Cette réorganisation et ses contrôles sont terminés ; le commit documentaire
   demandé regroupe guides, archives, ADR et preuves locales. Pour développer
   ensuite, sélectionner un seul lot explicitement demandé.
   Le complément Prettier exclut les caches dès leur parcours ; consulter ses
   résultats ci-dessus pour le dernier contrôle global.
6. Exécuter les commandes appropriées, rapporter environnement et résultats
   effectifs, puis mettre à jour décisions/progress/matrice. Respecter les règles
   de commit de la nouvelle mission ; aucune CI distante présumée.

## Commits repères

| Étape                             | Commit                                        |
| --------------------------------- | --------------------------------------------- |
| Consolidation canonique           | `6c7a9d1`                                     |
| M0 / M1 / M2                      | `e072a57` / `8ef7de5` / `d8a39a2`             |
| M3 / M4 / M5 / M6                 | `5d45d77` / `1836dbb` / `b64ae3d` / `066bca8` |
| M7 / M8 / M9                      | `2c970d0` / `6f62be7` / `00e9a1a`             |
| M10 / M11 / M12                   | `63e43f7` / `41a8ef2` / `008d0ce`             |
| Enregistrement de livraison / CDC | `82f6b0e` / `0db2304`                         |

Le détail des livraisons et critères figure dans la roadmap ; ce tableau sert
uniquement à retrouver les états Git et les preuves de reprise.

### D55 — Sérialisation des attendus numériques Admin (30 octobre 2026)

La mission Admin/Engine autorisée reproduit un attendu rendu par Cortex avec des
séparateurs de groupes, puis refusé par le profil numérique inchangé. Les deux
chemins numériques sérialisent désormais avec digitGroup: 0. Aucune admission,
contrainte, forme, limite, source originale ou autorité mathématique n'est relâchée.
Le test numeric-display-roundtrip couvre rationnels/réels, négatifs, grands nombres,
rejeu et maintien du refus des entrées groupées hors profil.

L'archive distribuée Admin 0.1.1 est construite depuis baa48c45 et ce correctif,
sans les travaux 0.2.0 préexistants. SHA256 :
c7116f9310da49478deb43ca64e04b974efd34765b45a22294c13b5235bdf927.
Schéma 5 et pipeline 0.1.0 conservés ; les octets de présentation peuvent changer.
Conserver l'archive exacte pour le rejeu et renouveler les reçus. Les sources de
développement restent en 0.2.0 ; aucun tarball ancien n'est remplacé.

Qualification candidate : build/types/lint ; 1542/1544 tests au premier passage,
deux timeouts algébriques à 5 s pendant des builds concurrents ; relance complète
du fichier algébrique 126/126 sans concurrence, même délai. Le contrôle composé
s'arrête au format d'un ancien CDC de la copie de référence, conservé. Le banc
officiel du package installé Linux passe sous 384 Mio / swap 0 / 64 pids et réseau
coupé, avec arrêt des workers et rejeu. Cela ne qualifie pas Vercel ni NovLearn.
Les manifests, patch exact de release et anciennes archives sont conservés dans
Novlearn-admin/vendor ; aucune dépendance applicative au dossier voisin.

## Audit CI/CD et déploiement VPS — 3 novembre 2026

La CI GitHub existante est resserrée sur PR vers `main` et push sur `main`, avec
concurrence par référence, Node depuis `.nvmrc` et permissions minimales. Le
déploiement VPS demandé est bloqué par l'état du dépôt : le host est un CLI
stdin/stdout, sans HTTP, ports ni endpoint de santé ; le profil Linux exige un
cgroup v2 préconfiguré. Pas de service, secrets, Docker/Compose ou déploiement
fictifs ajoutés. Voir [D56](decisions.md#d56--ci-locale-et-frontière-de-déploiement-du-host-3-novembre-2026)
et [déploiement](DEPLOYMENT.md).

Contrôles locaux : `npm.cmd ci` PASS ; `npm.cmd run check` passe
build/types/lint/format, puis **1572 tests PASS / 1 FAIL**. Le seul échec est le
test Windows du host, timeout après 10,15 s au lieu de la limite native de 5 s ;
31 autres fichiers passent. Un premier Vitest séparé a échoué sur le chemin
temporaire des workers ; le contrôle complet suivant a utilisé le répertoire
temporaire autorisé. `npm.cmd pack --dry-run` PASS. CI distante et déploiement
non exécutés.

## Garde-fou de réparation aligné sur Engine 0.2.3 — 20 novembre 2026

Le run staging avec `repair_swap=true` a été arrêté avant toute mise à jour :
`REPAIR_STAGING_CONFIGURATION_GUARD_FAILED`. Son propre audit observe le digest
Engine 0.2.3 `3068549e521d1f643ced8564e94ad645dbccace22a9ec173c912530af3766028`,
mais le garde-fou attendait encore l'archive 0.2.1. Le diagnostic de repli confirme
que `memory.swap.max=max` reste en place et que le worker ne démarre toujours pas.

Le workflow de cette branche compare désormais le digest 0.2.3. Test ciblé
`python -m unittest discover -s tests/deploy -p test_engine_audit.py` : **15 tests
PASS**. Aucun changement staging, redéploiement ou suite complète n'a été effectué.
Après fusion, relancer explicitement la réparation staging pour appliquer le quota
et valider un calcul HTTP 200.

## Exercices 46 et 47 : correction des réponses libres

Les révisions publiées échouaient à la préparation de leur ensemble de
solutions dans Engine 0.2.3. Les régressions couvrent la racine imbriquée,
les exponentielles d'exposants algébriques, les formes équivalentes, les
ensembles faux ou incomplets, et les comparaisons hors profil. Aucun énoncé,
contenu du catalogue, contrat ou déploiement n'est modifié.
