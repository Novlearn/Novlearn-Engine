# Déploiement du host Engine

Ce guide décrit le service HTTP privé, sa configuration et les workflows actuellement présents dans le dépôt. Les détails du diagnostic du vhost staging sont dans [apache-staging.md](apache-staging.md).

## Contrat HTTP

L’image GHCR exécute `novlearn-engine-server` derrière le host Node isolé.

| Route          | Accès                       | Fonction                                                        |
| -------------- | --------------------------- | --------------------------------------------------------------- |
| `GET /healthz` | Contrôle de santé local     | Retourne l’état du host après un calcul de démarrage réussi.    |
| `POST /run`    | Serveur autorisé uniquement | Accepte une requête JSON du protocole Engine v1, jusqu’à 1 MiB. |

Chaque appel `POST /run` porte `Authorization: Bearer <token>` et
`x-engine-archive-sha256: <sha256>`. Le host compare l’empreinte reçue à celle
de l’archive Engine qu’il exécute et refuse les versions différentes. N’appelle
pas cette route depuis le navigateur. Le sous-chemin public
`novlearn-exercise-engine/remote-host` fournit le client serveur
`createRemoteHost`; sa configuration exige une URL HTTPS terminant par `/run`
(HTTP est accepté seulement sur loopback), un token et une empreinte SHA-256.

Le staging est joignable via `https://staging.novlearn.fr/run`, derrière Apache.
La production reste liée à son port loopback et est appelée depuis les serveurs
autorisés. Les ports hôtes par défaut sont 3151 (staging) et 3152 (production).

## Configuration et isolation

Les fichiers de configuration actifs sont root-only sur le VPS :

- `/opt/novlearn-engine/staging/.env`
- `/opt/novlearn-engine/production/.env`

Chaque fichier définit `ENGINE_IMAGE` par digest GHCR immuable,
`HOST_PORT` et `ENGINE_API_TOKEN`. Les tokens des deux environnements sont
distincts ; ne les ajoute ni à Git, ni aux logs, ni à une variable exposée au
client. Les applications appelantes gardent leur propre secret serveur.

Compose utilise les projets `novlearn-engine-staging` et
`novlearn-engine-production`. Le service écoute dans le conteneur sur 8080,
publié uniquement sur `127.0.0.1`. Il tourne en utilisateur non-root, avec
système de fichiers en lecture seule, sans capabilities, sans swap, et avec
384 MiB, 64 processus et 1,5 CPU au maximum. Le healthcheck appelle `/healthz`.
Les logs JSON sont limités à trois fichiers de 10 MiB par conteneur.

## Workflows actifs

| Workflow                                 | Déclenchement et effet                                                                                                                                                                                  |
| ---------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `CI`                                     | Push et PR vers `main`, ou lancement manuel. Vérifie Windows/Linux, le package et le host conteneurisé.                                                                                                 |
| `Engine release`                         | Push d’un tag `v*`. Vérifie le tag et le package, publie l’archive exacte avec son SHA-256 et l’image GHCR par digest, puis déploie cette release en staging.                                           |
| `Deploy Engine release to staging`       | Lancement manuel depuis `main` pour redéployer une release publiée en staging, avec confirmation du tag exact.                                                                                          |
| `Promote or roll back Engine production` | Lancement manuel depuis `main`. Une promotion vérifie le succès du tag et le staging en direct ; un rollback cible une release publiée. L’environnement production applique son approbation configurée. |
| `Test staging Apache repair`             | PR/push modifiant les scripts, tests ou workflow Apache. Teste sur un runner jetable ; ne contacte pas le VPS.                                                                                          |
| `Repair Engine staging Apache route`     | Lancement manuel depuis `main`, environnement staging. Modes inspect/apply/rollback limités au vhost HTTPS staging.                                                                                     |

Les anciens workflows d’initialisation du VPS et de récupération du token ont
été retirés. Il ne reste aucun workflow de bootstrap général ;
la configuration existante du VPS est gérée par l’administrateur. Le workflow
Apache ne déploie aucune image Engine.

## Publier, déployer et revenir en arrière

1. Depuis un commit de `main`, mettre à jour la version SemVer et son lock si
   nécessaire, puis pousser le tag correspondant (`vX.Y.Z`).
2. `Engine release` exécute la CI et le smoke du vrai tarball, produit une seule
   archive npm sous Windows, calcule son SHA-256, puis publie cette archive et
   l’image GHCR par digest. Le déploiement staging utilise le digest de cette
   même release et attend le healthcheck.
3. Pour redéployer en staging une release déjà publiée, lancer
   `Deploy Engine release to staging`, depuis `main`, avec le tag publié et
   la confirmation exacte demandée par le formulaire.
4. Pour la production, lancer `Promote or roll back Engine production`.
   `promote` exige un succès staging pour ce tag et une preuve en direct ; `rollback`
   sélectionne une release publiée. Le workflow utilise le digest de release,
   attend l’approbation de l’environnement production et vérifie la santé.
5. Mettre à jour chaque consommateur avec le SHA-256 du tarball attaché à la
   release. Le serveur doit envoyer cette empreinte dans chaque requête ; la
   version seule ne suffit pas pour identifier un build privé.

Ne remplace pas une image par un tag mutable comme `latest`. Garde l’archive et
l’empreinte exactes nécessaires au rejeu des tentatives historiques.

## Première mise en service de la production

Le workflow exige un succès historique du tag **et** vérifie sur le VPS que
le staging sert toujours le même digest et la même archive, avec un calcul
authentifié. GitHub peut marquer un ancien déploiement `inactive` lorsqu'un
audit du même environnement réussit. Le workflow ignore uniquement les
entrées `inactive` du dernier déploiement du tag ; un échec, un déploiement en
cours ou un désaccord avec l'image en service bloque avant toute mutation.
Il ne change aucun statut ni service staging.

1. Le responsable Novlearn génère une clé de remise dédiée, hors du dépôt,
   sous Bash (Git Bash sous Windows convient) :

   ```bash
   umask 077
   openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:3072 \
     -out engine-handoff-private.pem
   openssl pkey -in engine-handoff-private.pem -pubout -out engine-handoff-public.pem
   gh variable set ENGINE_TOKEN_RECIPIENT_PUBLIC_KEY \
     --repo Novlearn/Novlearn-Engine --env production < engine-handoff-public.pem
   ```

   Seule la clé **publique** va dans GitHub. La clé privée reste chez la
   personne autorisée à écrire les secrets de `Novlearn/Novlearn`.

2. Une fois le workflow intégré à `main`, demander la promotion :

   ```bash
   gh workflow run deploy-production.yml --repo Novlearn/Novlearn-Engine --ref main \
     -f version=v0.2.3 -f operation=promote -f 'confirmation=PROMOTE v0.2.3'
   ```

   Les secrets SSH existants du dépôt Engine doivent joindre le VPS avec
   droit de préflight root et autorisation d'appeler le helper production.
   Le préflight vérifie le port 3152, le helper et le Compose installé. Si
   le helper partagé est ancien, le déploiement exécute une copie temporaire
   du helper revu, limitée à `production`, sans remplacer le helper installé.
   Lors du premier démarrage, le VPS génère 32 octets aléatoires, vérifie que
   le token diffère du staging et écrit les 64 caractères hex dans
   `/opt/novlearn-engine/production/.env` (root-only).

3. Dans le run, contrôler le digest effectif, la publication
   `127.0.0.1:3152`, le `GET /healthz` à 200, le verdict `correct` avec
   l'empreinte attendue, les refus 401/409 et le contrôle staging final.
   Si une sonde échoue, le workflow restaure la production. Pour la première
   mise en service, il retire seulement le projet `novlearn-engine-production`
   et remet les fichiers dans leur état initial. Si Docker est indisponible
   et que la restauration échoue, le run le signale : l'administrateur du
   VPS devra intervenir sur ce seul projet.
4. Sur un run réussi, télécharger l'artefact `engine-production-token`
   (rétention un jour). Il ne contient qu'un chiffré RSA-OAEP/SHA-256.
   Le responsable le déchiffre en mémoire et alimente `gh` sans afficher
   le token en clair. Remplacer `RUN_ID` par l'identifiant du run :

   ```bash
   gh run download RUN_ID --repo Novlearn/Novlearn-Engine \
     --name engine-production-token --dir engine-handoff
   (
     set +x
     set -euo pipefail
     token="$(openssl pkeyutl -decrypt -inkey engine-handoff-private.pem \
       -in engine-handoff/engine-token.oaep -pkeyopt rsa_padding_mode:oaep \
       -pkeyopt rsa_oaep_md:sha256 -pkeyopt rsa_mgf1_md:sha256)"
     [[ "$token" =~ ^[0-9a-f]{64}$ ]]
     printf '%s' "$token" | gh secret set ENGINE_TOKEN --repo Novlearn/Novlearn --env production
   )
   gh secret set ENGINE_URL --repo Novlearn/Novlearn --env production \
     --body 'http://127.0.0.1:3152/run'
   ```

   L'URL est réservée aux serveurs sur le VPS. Renseigner les secrets ne
   déploie pas l'application et ne change pas `NOVLEARN_ENGINE_ENABLED`.
   Si l'artefact a expiré, relancer la promotion de la même version avec la
   clé publique du responsable : le workflow réutilise le token existant.

## Diagnostic

- Pour réparer le refus lié à `memory.swap.max=max`, lancer **Audit Engine
  staging** sur `main` avec `repair_swap=true`. Le défaut `false` conserve
  l’audit en lecture seule. La réparation vérifie le conteneur staging, le
  token et l’archive, le support Docker du swap et les limites Compose
  persistantes. Elle réapplique uniquement `memory=384m` et
  `memory-swap=384m` au conteneur existant, sans redémarrage, puis exige les
  quotas cgroup effectifs, la même image et le même processus. Le calcul HTTP
  authentifié doit ensuite réussir ; un simple `docker update` réussi ne
  constitue pas une réception. Une absence de support Docker ou une dérive du
  Compose partagé bloque avant écriture et demande un diagnostic supplémentaire.
- Pour le 503 staging avec `/healthz` encore vert, utiliser le workflow manuel
  **Audit Engine staging** (`audit-engine-staging.yml`, branche `main`). Après
  un échec du contrôle initial, une sonde supplémentaire relève les compteurs
  de processus et le refus du lanceur Linux : `CGROUP_…`, `LAUNCHER_TRACE` et
  `LAUNCHER_RESULT`. Elle utilise le lanceur installé, instrumenté en mémoire,
  un calcul synthétique et un environnement sans secrets. Aucun fichier du
  conteneur, quota ou contrôle d’isolation n’est modifié ; aucun service n’est
  redémarré. Cette sonde ajoute des processus temporaires au même cgroup et ne
  remplace pas le contrôle HTTP initial. Une exception tracée peut être traitée
  normalement par le lanceur : lire aussi son résultat final. Le job reste en
  échec si le contrôle HTTP a échoué, même si cette sonde réussit.
- Vérifier `/healthz` sur le port loopback de l’environnement concerné et
  l’état Compose avec le bon fichier `.env`.
- Pour diagnostiquer un refus 401, un 503 ou une empreinte incompatible,
  vérifier côté serveur les noms de variables et le digest attendu sans afficher
  les valeurs secrètes. Le token serveur est nommé `ENGINE_API_TOKEN`.
- Pour une redirection publique ou une erreur de routage staging, lancer le mode
  `inspect` du workflow Apache et suivre
  [la procédure staging](apache-staging.md). N’appliquer une réparation
  qu’après revue du diagnostic ; conserver l’identifiant de sauvegarde pour un
  rollback.
- Les logs d’un service se consultent dans son projet isolé. Sur le VPS partagé,
  n’utilise jamais `docker system prune` ni un nettoyage global : ils pourraient
  supprimer les images d’autres services.

Aucun workflow de déploiement ou de réparation n’est déclenché par les contrôles
locaux de ce dépôt.
