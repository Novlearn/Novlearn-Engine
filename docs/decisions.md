# Décisions et ADR

## Conserver le zéro swap lors d'un daemon-reload — 2 décembre 2026

Utiliser une propriété systemd d'exécution sur le scope Docker d'Engine,
vérifié contre le cgroup du PID. Pas de règle globale ni de redémarrage.
La propriété survit à un rechargement de systemd sur ce conteneur ;
elle est réappliquée à la qualification d'une promotion production.
Après recréation de staging, utiliser le workflow ciblé si le runtime
Docker/runc du VPS n'intègre pas encore le correctif amont.

## Réappliquer le quota swap de production sans redéployer — 2 décembre 2026

Corriger le quota effectif du seul conteneur Engine v0.2.3 de production
via le workflow manuel, au lieu de recréer le conteneur ou d'assouplir les
contrôles d'isolation. Avant la mise à jour, vérifier le Compose installé
et l'identité de la release. Après, exiger un swap nul, un processus inchangé
et un calcul authentifié. Ne pas modifier les fichiers persistants ni le
conteneur de staging.

## Première promotion production de v0.2.3 — 1er décembre 2026

Ne pas assimiler un audit staging réussi sur `main` à la preuve liée au
tag. Pour tenir compte de l'inactivation automatique GitHub, demander le
succès du dernier déploiement du tag après exclusion des seules entrées
`inactive`, puis vérifier en lecture seule le digest, l'archive et le calcul
du staging en direct. Aucun redéploiement ni changement de statut staging.

La première mise en service utilise uniquement le workflow production
existant. Elle doit pouvoir revenir à l'absence de conteneur production :
conserver l'état des fichiers initiaux séparément de la sauvegarde du
helper. Le token est généré sur le VPS et seul son chiffré RSA-OAEP/SHA-256
est remis au responsable de Novlearn ; aucune écriture transversale
depuis l'Engine et aucune modification du drapeau d'activation.

## D73 — Échantillonner les racines cubiques réelles dans les graphes (17 novembre 2026)

La définition active staging de l'exercice 63 utilise une fonction comportant
`\\sqrt[3]{x}` sur `[-3,3]`. La preuve exacte du snapshot et la reproduction
CortexJS établissent que le refus Engine venait de l'admissibilité des nœuds
`Root` d'indice 3. Autoriser uniquement les indices entiers 2 et 3 dans le
sampler : l'indice 2 garde la contrainte de radicande non négatif ; l'indice 3
est réel sur tout `ℝ`, y compris pour les radicandes négatifs. Refuser les
autres indices comme `unsupported-expression`. Ne pas modifier le parser, le
contrat de sampling, les quotas ou la politique de concurrence. La qualification
du 429 et l'adoption staging restent distinctes.

## D72 — Versionner la correction avant son adoption staging (15 novembre 2026)

Après l'échec de l'exercice 14, publier le correctif D71 dans une nouvelle
version Engine plutôt que de remplacer l'archive 0.2.1 déjà publiée. L'archive
exacte, son SHA-256 et le digest de l'image doivent provenir du workflow de
release réussi. Corriger le workflow pour qu'il dérive le nom de l'archive de la
version du package. Aligner Novlearn uniquement sur les artefacts ainsi publiés,
redéployer, puis vérifier le host et le parcours élève avant de qualifier un
problème résolu. Garder l'archive précédente disponible pour rollback/rejeu.

## Consigner les problèmes de saisie avant correction — 13 novembre 2026

Tenir un [registre unique](problems.md) dans Engine pour les problèmes remontés
par l'utilisateur, sans préjuger du dépôt où les corriger. Conserver les preuves,
séparer les constats des hypothèses et choisir les corrections progressivement.
L'utilisateur souhaite des messages plus précis et une saisie des solutions
sans accolades obligatoires. Cette orientation est consignée, sans changement
immédiat des contrats, du parsing, des verdicts ou du décompte d'essais.

## Collecter avant de corriger et distinguer les preuves — 5 novembre 2026

Un include Certbot ne se réduit pas aux directives préfixées SSL : conserver
le fichier installé, accepter ses conteneurs et sa journalisation, signaler
son routage éventuel sans le réécrire. Inspect est un diagnostic indépendant
du générateur de candidat et n'est pas une preuve de raccordement Admin.
Exiger un test CI avec l'image publiée en complément des services simulés.
Après modification, exiger le refus 401, l'identité de l'archive, un calcul
authentifié public et la préservation des pages staging dans la transaction
de rollback. Les tests de Vercel restent une réception applicative séparée.

## Préserver les blocs Apache imbriqués — 5 novembre 2026

Remplacer le refus global des conteneurs et continuations par une lecture des
lignes logiques et un suivi des blocs. Conserver les octets des directives
existantes, et insérer les exclusions `/run` autour des Redirect/RedirectMatch
et avant les RewriteRule, y compris dans les blocs. Ne pas interpréter les
expressions ou réécrire les règles générales. Les proxys antérieurs restent
après la nouvelle réservation exacte. Refuser les structures déséquilibrées,
les vhosts partagés et les includes non qualifiés. Vérifier le comportement
avec Apache et deux services distincts pour distinguer une réponse Engine du
routage vers Novlearn. Les garde-fous configtest, recharge et rollback restent
applicables ; aucune configuration de production n'est modifiée.

## Sélection du vhost par Apache — 5 novembre 2026

Utiliser le fichier et la ligne annoncés par `apachectl -S` pour sélectionner
le bloc actif, puis vérifier indépendamment son identité staging et le port 443. Ne pas déduire la configuration TLS effective de la présence littérale
de `SSLEngine on` dans le bloc, car elle peut provenir d'un include ou être
héritée. Refuser un `SSLEngine off` explicite et tout nom/alias de production.
Les exemples de régression sont des fixtures représentatives, pas une copie
observée du vhost VPS. Le prochain inspect conserve un diagnostic structurel
sans publier les directives privées ou les chemins de clés.

## Réparation limitée du vhost HTTPS staging — 5 novembre 2026

Préparer un workflow manuel distinct de la release, utilisant les trois secrets
VPS existants et sans accès SSH local. La source du port est le HOST_PORT installé
de staging, recoupé avec le conteneur en cours ; 3151 est observé dans les logs du
bootstrap réussi. Réserver exactement `/run` avant le routage Novlearn et exclure
ce chemin des RewriteRule et Redirect du seul vhost staging. Refuser un vhost
ambigu plutôt que remplacer une configuration inconnue. Sauvegarder le fichier
intégral, vérifier Apache, recharger et restaurer sur erreur. Les autres vhosts,
tokens et services ne sont pas modifiés ; le reload est celui d'Apache partagé.
Le 401 public vérifie le routage, pas le calcul ni la qualification depuis Admin.
Voir [la procédure et le rollback](apache-staging.md).

Les ADR décrivent les raisons et conséquences techniques. Les bilans ne sont
pas des décisions actives supplémentaires. **Active** signifie toujours applicable
avec ses extensions ; **Superseded** signifie remplacée ; **Historical** désigne
une observation ou une autorisation attachée à une mission passée.

Le [journal D01–D47](archive/decisions.md) conserve les formulations et arbitrages
originaux. Il n’autorise pas automatiquement de nouvelles opérations. Les
[capacités](features.md) et [architecture](architecture.md) font référence pour
l’API actuelle, quand un ancien ADR décrit une étape de développement.

## Registre des ADR

| ADR                                                              | Statut actuel                                              | Décision, justification et alternatives                                                                                      |
| ---------------------------------------------------------------- | ---------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| [001 — Cœur portable](adr/001-core-boundary.md)                  | Active                                                     | ESM/TS strict et boxed internes pour partager le moteur ; CJS et microservice sans besoin écartés                            |
| [002 — Preuves](adr/002-mathematical-evidence.md)                | Active                                                     | Source/domaine/forme distincts pour éviter les réductions trompeuses ; heuristique seule insuffisante                        |
| [003 — Autorité](adr/003-server-authority.md)                    | Active                                                     | Snapshot serveur et projection sélectionnée ; client détenteur du verdict/seed/policy écarté                                 |
| [004 — Contrat initial](adr/004-first-contract.md)               | Superseded par 008                                         | Question 103 transcrite manuellement et enveloppe v1 ; conservation/provenance historique utile                              |
| [005 — Parsing](adr/005-math-input.md)                           | Active, étendue par M1/M6/M7                               | Cortex raw et gardes sans réécriture ; noms longs explicites pour préserver la multiplication implicite                      |
| [006 — Génération initiale](adr/006-deterministic-generation.md) | Superseded par 008 pour les contrats                       | Motifs du flux/tuples/calculés conservés ; plus d’enveloppes variables-v1/v2/v3 concurrentes                                 |
| [007 — Instance initiale](adr/007-native-instantiation.md)       | Superseded par 008 pour les contrats                       | Motifs de substitution/atomicité/IDs conservés ; snapshots v1–v4 non admis                                                   |
| [008 — Consolidation](adr/008-canonical-consolidation.md)        | Active                                                     | Schéma 5 et un seul pipeline faute de consommateurs des prototypes ; compatibilité interne expérimentale abandonnée          |
| [009 — Éléments](adr/009-display-elements.md)                    | Active                                                     | Données prescrites validées/substituées ; rendu et calcul analytique non exigé restent externes                              |
| [010 — Numérique/discret](adr/010-numeric-grading.md)            | Active                                                     | Certificats exacts/tolérance officielle/infinis/QCM/texte ; float et égalité heuristique universelle écartés                 |
| [011 — Algèbre/collections](adr/011-algebra-collections.md)      | Active                                                     | Coefficients/produits croisés/solutions bornés et domaines raw ; aucun solveur général                                       |
| [012 — Formes](adr/012-pedagogical-forms.md)                     | Active, étendue par 016                                    | Source originale et factorisation complète sur ℚ bornée ; factorisation sur ℝ/extraction systématique du contenu non exigées |
| [013 — Lycée](adr/013-school-known-answers.md)                   | Active                                                     | Parsing/substitution et attendus connus ; solveurs généraux de limite/dérivée exclus                                         |
| [014 — Hôte Windows](adr/014-isolated-node-host.md)              | Active ; preuves historiques et tests Windows de cet audit | Processus neuf/Job OS/watchdog ; worker partagé ou heap seul insuffisants ; tests natifs Windows de cet audit PASS           |
| [015 — Transport/Linux](adr/015-private-python-transport.md)     | Active                                                     | CLI et superviseurs persistants, contextes neufs, cgroup borné ; service HTTP Node non retenu                                |
| [016 — Adaptation](adr/016-reviewed-legacy-adaptation.md)        | Active                                                     | Recette explicite et rapport complet ; renommage aveugle et JavaScript historique écartés ; profil 106 borné                 |

Les textes historiques restent datés. Leurs mentions « futur », « six exports »
ou « aucune migration » décrivent le lot concerné ; elles n’annulent pas les
livraisons ultérieures. Les preuves M7/M11/M12 sont accessibles depuis progress.

## Décisions de pilotage et arbitrages maintenus

| IDs historiques                 | Applicabilité actuelle                                                                                                                       |
| ------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| D01–D07, D19–D21                | Frontières portables, CortexJS, preuve/source/domaine, autorité et composition toujours applicables                                          |
| D09                             | Choix d’outillage TS 6.0.3 présent ; sa justification est historique, un upgrade exige vérification                                          |
| D10/D13/D14/D27                 | Précisés par D38–D40 / ADR 010–012 : familles et tolérances bornées, mêmes domaines par défaut et factorisation sur ℚ                        |
| D12/D16/D23/D24/D28/D30/D32/D33 | Contrats expérimentaux remplacés par D34/ADR 008 ; noms étendus ensuite par D36                                                              |
| D25/D26                         | Liste plate/sections et IDs communs maintenus, couverture d’éléments élargie en M2                                                           |
| D08/D22/D31/D35                 | Historique des périmètres, ordre moteur avant UI et autorisation de la mission autonome achevée ; aucune autorisation nouvelle               |
| D11/D17/D43/D44                 | CLI/hôte local tranchés par ADR 014–015 ; SLO et provisioning de production toujours séparés                                                 |
| D18/D29                         | Registre/licence/adoption et emplacement d’UI nécessitent encore leur décision applicative                                                   |
| D36–D47                         | Noms, éléments, correction, formes, saisie, isolation, adaptation, démonstration et artefacts livrés sous profils ; ADR et preuves ci-dessus |

### D34 — Consolidation canonique (retenue, 11 octobre 2026)

Active : schéma unique 5, package privé 0.1.0, une génération/instanciation,
pas de `instantiationVersion` redondant ni compatibilité implicite des prototypes.
Justification et conséquences : [ADR 008](adr/008-canonical-consolidation.md).
[Formulation originale](archive/decisions.md#d34--consolidation-canonique-retenue-11-octobre-2026).

### D35 — Mission autonome V1 et référence officielle (11 octobre 2026)

Historical : l’autorisation d’enchaîner et commiter les lots M0–M12 concernait
cette mission, maintenant achevée. Le nom réel `CDC_référence.md` avait été
confirmé ; ses octets restent protégés. La demande initiale interdisait le commit
automatique ; l’utilisateur a ensuite explicitement demandé le commit local de
la documentation, sans autoriser de lot fonctionnel ou push.
[Texte original](archive/decisions.md#d35--mission-autonome-v1-et-référence-officielle-11-octobre-2026).

### D48 — Référence documentaire actuelle (12 octobre 2026)

La présente demande autorise l’audit, fusion/réécriture et archivage documentaire.
Décision : conserver les chemins opérationnels progress/decisions/roadmap et
la matrice CDC ; regrouper le fonctionnement dans architecture/features/usage/
development, avec un index. Les anciens bilans restent datés et consultables,
sans copie active concurrente. Le CDC réel reste à `docs/CDC_référence.md`.

Alternative écartée : conserver toutes les anciennes spécifications comme
références actuelles, car elles annoncent des manques déjà livrés. Aucune nouvelle
fonctionnalité, contrat, fixture, dépendance ou règle AGENTS n’est modifiée.
Les exemples sont vérifiés contre les exports réels ; les preuves anciennes sont
séparées des nouvelles exécutions. Conséquence : reprise courte, historique
préservé, aucun lot suivant ou commit lancé automatiquement.

Les 1533 tests Windows de cet audit passent sans skip, incluant l’isolation
native. Ce résultat actualise le refus observé en M9/M12 sans réécrire leurs
preuves ; aucune cause de changement de politique OS n’est affirmée.

Après livraison de l’audit sans commit, l’utilisateur demande un commit propre et
les instructions pour tester et poursuivre le projet. Le commit regroupe uniquement
les Markdown documentaires, avec revue du staging et contrôles de conservation.
Le guide development précise les niveaux de test ; aucun nouveau lot, push ou
déploiement n’est engagé.

### D49 — Exclure les caches dès le parcours Prettier (12 octobre 2026)

La demande suivante sélectionne la fiabilisation du contrôle global. Avec la CLI
installée Prettier 3.9.10, `expandPatternsInternal` énumère les chemins avant que
le filtre des fichiers ignore soit appliqué. `.cache/` est déjà ignoré, mais un
`scandir` interdit peut donc faire échouer `prettier --check .` avant ce filtre.

Décision : ajouter les globs négatifs quotés `!.cache/**` et `!.npm-cache/**`
aux deux scripts npm `format` et `format:check`. Ils sont intégrés aux exclusions
du parcours lui-même. Garder `.prettierignore` pour les éditeurs et les fichiers
protégés (CDC, corpus, lock, artefacts). Pas de script intermédiaire, dépendance,
changement de permissions ou suppression du cache. Les sources et documents
restent dans le périmètre contrôlé, y compris leurs archives.

Alternatives écartées : modifier les droits Python ou effacer le cache pour faire
passer le contrôle ; un nouvel ajout `.cache/` à `.prettierignore`, déjà présent ;
restreindre le contrôle à une liste fixe de fichiers qui oublierait des ajouts.
La [CLI officielle](https://prettier.io/docs/cli#file-patterns) recommande de
quoter les globs pour que leur expansion reste identique entre plateformes.
Le comportement exact est vérifié dans la version locale et par exécution.

Bilan finalisé le 13 octobre : format PASS, sonde hors cache refusée, contrôle
complet de confirmation 1533 tests/29 fichiers PASS sans skip et pack157 PASS.
Deux timeouts du premier passage et leur rejeu sont conservés dans progress ;
aucun seuil de test modifié pour obtenir le résultat final.

Le 13 octobre, l’utilisateur demande explicitement de commiter tous les changements
de ce complément : package.json et les quatre documents de suivi/maintenance.
Les caches et logs locaux restent hors Git ; aucun push ou lot suivant autorisé.

### D50 — Résultats de certification V1 et statut d’isolation (13 octobre 2026)

La demande de certification autorise l’audit, le banc local et ses rapports,
sans changement du CDC, du corpus ou d’un dépôt applicatif. Ajouter un banc
reproductible sur les huit fixtures adaptées, leurs éléments et questions, quatre
seeds, correction, projection publique et rejeu JSON.

La suite complète a été réellement relancée : build/typecheck/lint/format PASS,
Vitest 1508 PASS / 25 FAIL. Les 23 tests Windows `node-host` et deux tests CLI
retournent `unavailable`; le launcher ne fournit qu’un diagnostic système
générique. Ne pas attribuer une cause qui n’est pas prouvée. Le smoke du tarball
dans un consommateur séparé passe. Le rapport machine consigne les instances et
réponses ; le rapport humain sépare ces observations des anciens benchmarks
Linux/Python/navigateur, non relancés.

Conséquence : CDC-42 à requalifier, CDC-46 non démontré dans cet environnement,
CDC-47 et CDC-48 partiels. Le verdict de certification est « non prêt » pour
pilote/adoption; le cœur portable reste prêt aux tests locaux sur profils exercés.
Un cas faux candidat pour `ln(k)` demeure indéterminé, pas incorrect. La suite
doit repasser dans un environnement où le launcher peut effectivement démarrer
avant toute déclaration de qualification. Aucun commit automatique, CI distante,
publication, production ou migration n’est inclus.

### D51 — Requalification locale et smoke natif du package (13–14 octobre 2026)

L'utilisateur autorise explicitement les corrections locales Engine et leur
certification, sans assouplir les tests ni modifier d'environnement distant.
Ajouter un diagnostic natif borné sans chemin/message privé et son test de
refus. Renforcer le smoke avec une exécution isolée réelle depuis le tarball.
Conserver l'échec sous Smart App Control comme une porte bloquante : le check
source vert ne qualifie pas le launcher installé, pourtant identique en octets.

Les preuves source, Linux et Python positives sont séparées du refus Windows.
Ne pas désactiver ou contourner la politique, ni attribuer aux anciens timeouts
une cause non établie. Choisir le runtime et requalifier l'artefact exact avant
adoption ; [preuves et résultats](certification/windows-requalification.md).

### D52 — Cible Linux bornée et archive installée (14 octobre 2026)

L’utilisateur retient explicitement « Linux avec cgroup v2 borné, testé dans
Docker local ». Qualifier l’archive exacte par installation npm hors ligne,
sept opérations publiques, projection, rejeu et arrêt réel des workers sous
384 MiB, swap 0 et 64 pids. Conserver les refus Windows antérieurs et le
passage du dernier artefact comme des preuves distinctes, sans promettre
l’acceptation des futurs binaires ni modifier Smart App Control.

Le banc permanent tools/check-installed-package.ps1 épingle l’image locale,
le daemon Docker Desktop local, les dépendances existantes et l’archive ;
aucun réseau ou privilège supplémentaire. Les résultats sont dans la
[certification Linux](certification/linux-requalification.md). Cette décision
ne vaut pas adoption applicative, migration distante, publication ou déploiement.

### D53 — Réutilisation locale des nombres de rendu exacts (17 octobre 2026)

L’autorisation humaine D51 / Admin D05 couvre cette correction locale et sa
certification. La charge avancée Admin a dépassé le délai natif de cinq secondes ;
une reproduction inchangée réussit à 4 985 ms, sans marge suffisante pour qualifier
sa disponibilité. Les familles isolées localisent le coût pendant l’instanciation.

Décision : mémoriser uniquement les succès numériques exacts, par source brute
identique, pendant l’unique passage d’une instanciation dont les paramètres et
variables sont déjà résolus. Ne mémoriser ni échec ni formule à scope distinct.
Le validate() final existant recopie chaque occurrence et préserve le détachement
des AST. Ne pas réutiliser de contexte Cortex global, modifier une admission,
augmenter les limites ou réessayer automatiquement pour masquer un refus.

Six tests de sources, chemins, domaine, détachement et isolation complètent les
tests existants. Qualification complète, comparaisons et package Linux borné
requis avant adoption Admin. Le package reste privé ; aucun registre ou
environnement distant n’est modifié. Les résultats sont consignés séparément
dans [le relevé ciblé](certification/numeric-render-cache.md).

### D54 — Sampling local officiel des courbes (21 octobre 2026)

L’utilisateur répond explicitement « Oui, autoriser cette extension locale et sa
certification » à la proposition Admin D10. Autoriser le calcul des fonctions et
suites dans le moteur, sa certification puis l’intégration locale Admin ; garder
quotas, délais et protections. Aucun changement de l’application élève NovLearn,
base distante, publication réelle, push ou déploiement n’est inclus.
Le profil et les limites sont décrits dans [le travail en cours](graph-sampling.md).
Cette capacité s’ajoute au package 0.2.0 sans changer le pipeline des snapshots
schéma 5 / engineVersion 0.1.0, ni réécrire les anciens artefacts.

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

### D56 — CI locale et frontière de déploiement du host (3 novembre 2026)

La CI existante est limitée aux pull requests vers `main` et aux pushs sur
`main`, avec Node lu depuis `.nvmrc`, cache du lockfile, permissions de lecture
seules et concurrence par référence. Elle conserve la matrice Ubuntu/Windows
et les contrôles npm déjà présents.

L'audit demandé constate que `src/node-host/cli.ts` est un transport privé
stdin/stdout, pas un serveur HTTP : aucun port ni endpoint de santé n'existe. Le
host Linux requiert en outre un cgroup v2 borné préexistant. Les exemples FastAPI
sont des démonstrations, pas un service de production. Aucun Dockerfile/service,
registre d'images, Compose, authentification HTTP, secrets GitHub ou procédure
VPS ne sont donc inventés. Le déploiement à deux ports et les workflows qui en
dépendent attendent une décision sur le contrat du service appelable et la
configuration cgroup réelle. Voir [déploiement](DEPLOYMENT.md).

`npm ci` et `npm pack --dry-run` passent localement. `npm run check` passe
build/types/lint/format puis rapporte 1 572 tests passés et un timeout Windows
du host à 10,15 s (limite de calcul native : 5 s) ; les autres 31 fichiers
passent. Aucun workflow distant, release ou déploiement n'a été lancé.

### D57 - Adaptateur HTTP privé et déploiement VPS du host (3 novembre 2026)

À la suite du constat D56, le prompt autorise explicitement un host appelé par
HTTP sur deux ports isolés. Ajouter un adaptateur Node privé versionné
(`/v1/execute`, Bearer token distinct par environnement, `/healthz` avec sonde
réelle du worker), sans modifier les règles de calcul ni les exports publics.
Le conteneur exécute le CLI sous cgroup v2, 384 MiB, swap désactivé et 64 pids.

Ajouter Docker/Compose, bootstrap idempotent sans remplacement des secrets,
utilisateur SSH à commande forcée, wrapper root avec sudo restreint, publication
GHCR par tag SemVer avec digest conservé comme release asset, staging automatique
et promotion/rollback production manuels sous approbation GitHub. Le GITHUB_TOKEN
de lecture GHCR passe par le canal SSH chiffré et n'est conservé que sous `/run`
pendant le pull ; aucun PAT de registre n'est persistant sur le VPS.

Le code n'a pas été déployé : environnements GitHub, clé SSH, ports, vhosts Apache
et capacité cgroup du VPS restent à configurer/confirmer par leurs administrateurs.
Contrôle final local : `npm ci`, check complet **1579/1579**, pack dry-run, smoke
du package, format et configuration Compose passent. Dockerfile, scripts Bash,
CI distante et déploiement réel n'ont pas pu être exécutés dans cet environnement.
Voir [DEPLOYMENT.md](DEPLOYMENT.md).

### D58 - Build et smoke test du conteneur en CI (4 novembre 2026)

La revue du workflow constate que les contrôles du package ne construisent pas
l'image Docker ni ne démarrent le host. Ajouter un job Ubuntu après la matrice de
vérification : construire l'image, la lancer sous les limites de production,
attendre `/healthz`, puis envoyer une requête authentifiée `/v1/execute`. Ce job
utilise un token aléatoire temporaire et `contents: read` ; il ne déploie aucun
environnement et n'utilise aucun secret.

Vérification locale de reprise : `npm ci`, `npm pack --dry-run`, smoke du package,
format et `docker compose config --quiet` avec variables factices passent. Les
tentatives complètes Vitest rencontrent `ENOENT` dans les répertoires temporaires
isolés de Windows ; une relance avec `TEMP` explicite reste bloquée sans résultat
et est interrompue. Le daemon Docker local et Bash ne sont pas disponibles ; le
nouveau build/smoke reste à exécuter sur le runner GitHub. Aucun workflow distant,
release ou déploiement n'a été lancé.

### D59 — Préflight et bootstrap VPS depuis un workflow manuel (4 novembre 2026)

L'utilisateur demande un moyen clair d'initialiser le VPS avec les seuls secrets
déjà disponibles dans le dépôt Engine. Ajouter un workflow_dispatch unique avec
un mode `preflight` sans changement de configuration et un mode `initialize`
protégé par une phrase de confirmation. Réutiliser exclusivement `VPS_HOST`,
`VPS_USERNAME` et `VPS_SSH_KEY`; ne pas ajouter de secrets ni démarrer d'image
ou conteneur pendant l'initialisation. Le bootstrap conserve ses vérifications,
ports par défaut 3151/3152, cgroup v2, configuration idempotente et wrapper
restreint. L'accès à `sudo -n` est un prérequis explicite, non accordé par le
workflow. Le transfert temporaire contient seulement les trois fichiers
nécessaires et est supprimé après l'exécution réussie du bootstrap.

La procédure et les limites sont documentées dans [DEPLOYMENT.md](DEPLOYMENT.md).
La revue YAML, le préflight, l'action SCP, le bootstrap Linux et toute exécution
GitHub restent à faire; aucun VPS n'a été contacté ou modifié dans cette mission.

### D60 — Lancement manuel de la CI (4 novembre 2026)

Après le push du formatage `4e911ea`, la branche distante `main` pointe sur le
commit, le workflow CI est activé et configuré sur les pushs à `main`, mais
l'API GitHub ne retourne aucune exécution pour ce SHA. La raison exacte n'est
pas démontrée. Ajouter `workflow_dispatch` au même workflow pour que la CI
puisse être lancée explicitement depuis Actions sur `main`; ses jobs restent
des contrôles uniquement, sans publication ni déploiement.

### D61 — Autoriser le bootstrap via le compte root existant (4 novembre 2026)

L'utilisateur autorise l'adaptation et le push du workflow et du script pour
réutiliser provisoirement le compte root déjà employé par NovLearn. Accepter
root sans modifier les autres validations du bootstrap, les secrets, les ports
ou la confirmation explicite. Ce choix donne aux workflows utilisant cette clé
tous les droits root sur le VPS jusqu'au remplacement des accès.

Ne pas écrire de règle sudo redondante pour root : le passage ultérieur à un
compte dédié pourra créer la règle limitée au wrapper sans conflit avec une
règle installée pour root. La création du compte, sa clé et le changement des
secrets GitHub restent à réaliser par leurs administrateurs. L'utilisateur
relancera lui-même l'initialisation ; aucune exécution VPS n'est incluse ici.

### D62 — Dépendances Python et init du conteneur CI (4 novembre 2026)

Après le bootstrap VPS réussi, corriger le host-container rouge sans assouplir
le lanceur ni ses contrôles de cgroup ou de parent. Debian `python3-minimal`
sans recommandations omet notamment `ctypes` et `resource` ; installer `python3`
et vérifier les imports du vrai lanceur dans l'image pendant le build.

Aligner le smoke sur `init: true` du Compose avec `docker run --init`, car le
lanceur refuse un parent PID 1. Conserver mémoire, swap, pids et délais. En cas
d'échec de disponibilité, afficher uniquement l'état ciblé du conteneur et les
réponses/logs nécessaires au diagnostic, sans inspecter sa configuration secrète.
Les reproductions et limites locales sont consignées dans progress.

### D63 — Récupération chiffrée du seul token staging (4 novembre 2026)

Réutiliser l'accès SSH GitHub déjà disponible pour répondre à la demande de
récupération sans intervention de l'administrateur. Limiter le workflow manuel
à main et au token staging existant. Valider l'entrée base64 avant le passage
SSH, puis chiffrer sur le VPS avec RSA-OAEP/SHA-256 et MGF1/SHA-256. Ne publier
dans les logs que le ciphertext ; le déchiffrement utilise la clé privée locale,
jamais envoyée à GitHub ou au VPS. Ne pas afficher ni renouveler le token, changer
les droits SSH/sudo ou configurer des services externes dans cette opération.

### D64 — Réconcilier la source publiée avant Engine 0.2.1 (4 novembre 2026)

`main` avait conservé les corrections récentes du serveur HTTP, du worker, de la
CI, de Docker et du VPS, mais pas plusieurs sources et tests inclus dans
l’archive officielle `v0.2.0`. Réintégrer les interfaces `remote-host` et les
modules mathématiques/tests de cette release, sans remplacer le serveur HTTP,
le worker ni les fichiers d’exploitation actuels. La nouvelle version du
package est `0.2.1` et le sous-chemin exporté reste limité à
`novlearn-exercise-engine/remote-host`.

Le job Windows produit une archive npm unique, tests compris, afin que le
lanceur natif Windows soit présent. Il calcule son SHA-256 et transfère le même
fichier au job Linux. Le job Linux vérifie cette empreinte, la passe à l’image
GHCR et attache le tarball exact et le fichier de SHA-256 à la release. Le tag
doit correspondre à `package.json` et provenir de `main`; le seul déploiement
automatique reste `staging`. Novlearn staging doit reprendre le binaire et
l’empreinte de la release, jamais un tarball construit séparément. Les checks
locaux Windows incomplets dus aux restrictions du runner ne remplacent pas les
résultats CI distants, qui restent obligatoires avant le tag.

### D65 — Préserver les limites de `main` dans la réintégration 0.2.0 (4 novembre 2026)

La source `numeric.ts` de l’archive `v0.2.0` admet des exponentielles à exposant
rationnel. Le domaine réel peut donc comparer des formes symboliques exactes
telles que `e^{20}` ou `e^{-1/4}`. Appliquer la borne `[-16, 16]` uniquement au
formulaire pédagogique `power-of-e` déjà contraint par `main`, et garder les
exposants irrationnels hors profil. Sérialiser les puissances rationnelles de
`e` dans une forme que le consommateur peut réadmettre. Au rejeu vertical,
garder intacte la fixture observée ; vérifier séparément les valeurs
interpolées de son texte et les autres champs du snapshot, car le moteur
sérialise désormais la présentation mathématique de façon normalisée.

### D66 — Valider le jeton GHCR sans supposer son alphabet (4 novembre 2026)

Le déploiement v0.2.1 staging a confirmé que l'action SSH transmettait une valeur
masquée et le wrapper récent acceptait l'entrée. Le helper root installé lors du
bootstrap conservait néanmoins le validateur antérieur. Ajouter au workflow
staging un helper séparé, dont le chemin d'exécution impose `staging`, évite de
remplacer le helper partagé de production. Le workflow transfère le script dans
un répertoire temporaire privé, vérifie son empreinte, l'installe au chemin
stage-only, puis déploie le digest immuable 0.2.1. Aucun secret n'est lu ni
affiché ; aucune modification au service de production n'est requise.

### D67 - Vérifier le token et le calcul du seul staging (5 novembre 2026)

Conserver le nom serveur `ENGINE_API_TOKEN` et le secret staging existant.
`ENGINE_TOKEN` est un nom côté consommateur ; son absence dans Docker ne
prouve pas une absence du secret serveur. Comparer sans divulgation le token
staging à celui du conteneur et exiger un calcul authentifié HTTP 200 en plus
de `/healthz`. Recréer uniquement `engine` dans `novlearn-engine-staging`, sans
nouvelle release, sans toucher à Compose partagé ni à la production.

### D68 — Maintenir la documentation alignée sur les artefacts actifs (5 novembre 2026)

Après la publication 0.2.1, les guides opérationnels ne doivent plus présenter
les workflows d’initialisation et de récupération du token supprimés comme des
procédures disponibles, ni confondre l’API publique livrée avec un état de
migration des applications. Garder une référence actuelle par sujet : contrat
et client public, construction, release, host HTTP et diagnostic staging.

Retirer l’ancien rapport d’audit documentaire seulement après vérification de
ses références entrantes. Préserver les archives, manifestes, empreintes,
rapports de certification et fixtures encore requis par provenance, publication,
rejeu ou rollback ; leur âge seul n’établit pas leur inutilité.

### D69 — Diagnostiquer le refus du lanceur staging sans l’assouplir (13 novembre 2026)

Un `/healthz` vert ne prouve pas qu’un nouveau calcul peut encore démarrer.
Après un échec de l’audit HTTP staging, instrumenter uniquement en mémoire le
lanceur de l’image en cours, avec une requête synthétique, ses quotas et son
environnement vide habituels. Exposer les lignes et codes système, jamais les
messages d’exception, les logs bruts ou les secrets. Garder un parent vivant et
stdin ouvert jusqu’à la fin du calcul, ainsi qu’un délai externe de terminaison.
Le contrôle initial reste en échec ; le succès éventuel de la sonde supplémentaire
ne qualifie pas à lui seul le service HTTP ni la disponibilité applicative.

### D70 — Réappliquer le quota swap du seul staging avant toute évolution du lanceur (13 novembre 2026)

Après observation de `memory.swap.max=max`, conserver l’exigence de swap nul du
lanceur. Ajouter une option manuelle de réparation au workflow existant, fausse
par défaut. Vérifier les labels staging, le port, le token, l’archive, les quotas
attendus, le support Docker et la configuration Compose persistante avant un
`docker update` limité à l’identifiant sélectionné. Ne pas réécrire le Compose
partagé, recréer le conteneur, déployer une image ni changer les secrets. Vérifier
les quotas réels et un calcul après l’opération, plutôt que conclure au seul
succès de Docker ou du healthcheck.

### D71 — Accepter les solutions non accoladées dans le profil `set` (14 novembre 2026)

Pour une question dont le contrat officiel est `response.kind: set`, traiter
l'AST CortexJS d'une séquence séparée par `;` comme un ensemble fini, en plus
des accolades existantes. Une expression scalaire complète est interprétée
comme un singleton dans ce seul profil, afin qu'une racine oubliée puisse être
comparée et jugée incorrecte au lieu d'être déclarée invalide. Les réponses
restent comparées par les preuves exactes existantes : une preuve absente reste
`indeterminate`; une syntaxe incomplète reste `invalid`.

Conserver la chaîne originale sans découpage ni réécriture. Les intervalles et
réponses scalaires gardent leur interprétation propre. N'utiliser que la
structure MathJSON analysée par CortexJS ; pas de parseur LaTeX parallèle, de
comparaison numérique approximative ni de fallback transformant l'inconnu en
faux. Cette correction locale ne qualifie pas à elle seule l'adoption Novlearn
ou le parcours staging.

### D74 — Aligner l'audit staging sur l'archive Engine 0.2.3 (20 novembre 2026)

Après la publication et l'installation vérifiée d'Engine 0.2.3, le garde-fou de
réparation du workflow staging comparait encore l'archive à l'empreinte 0.2.1.
Cela bloquait la correction du seul quota swap runtime avant toute mutation. Mettre
à jour l'empreinte et le libellé de version avec le digest observé 0.2.3, et couvrir
ce contrat par un test. Ne pas lancer le workflow de réparation, modifier staging
ou déployer dans le cadre de cette correction locale.

### Radicaux imbriqués et exponentielles dans les ensembles finis

Conserver les radicaux dans la sérialisation interne CortexJS des éléments
d'une collection. La notation automatique pouvait créer une puissance
fractionnaire que le profil numérique rejetait à la relecture.

Pour les ensembles finis, comparer les racines carrées signées par leurs
signes et radicandes, et les exponentielles d'exposants algébriques admis par
leurs exposants. Réutiliser les preuves numériques exactes existantes. Une
exponentielle d'exposant algébrique non nul est transcendante (Lindemann) et
ne peut donc pas égaler un rationnel ou radical exact. Une différence non
prouvée reste indéterminée. La source et le contrat de réponse sont inchangés.
