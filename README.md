# 1. Définition du besoin et du sujet

Je suis parti d’un problème réel rencontré dans le support en téléphonie d’entreprise : les informations techniques des clients peuvent être dispersées dans différents fichiers.

Pour traiter un incident, un technicien peut devoir rechercher plusieurs informations avant de commencer son diagnostic :

- le client ;
- le site ;
- l’opérateur ;
- l’adresse IP publique ;
- le système téléphonique ;
- le type de connexion.

J’ai donc défini **Centralis**, une application web permettant de centraliser les informations techniques des clients.

J’ai également décidé de compléter cette application avec une **maquette VoIP** permettant de reproduire des communications et des incidents téléphoniques.

---

# 2. Choix de l’architecture générale

J’ai décidé d’utiliser trois machines virtuelles Ubuntu 24.04.

```text
VM Manager
192.168.34.10
→ Ansible
→ Git


VM Application
192.168.34.20
→ Docker
→ Flask
→ MariaDB


VM VoIP
192.168.34.30
→ Docker
→ Asterisk B
→ Asterisk C
```

Le réseau utilisé est le réseau NAT VMware :

```text
192.168.34.0/24
```

J’ai séparé les différents composants afin d’avoir une architecture plus claire et de faciliter le déploiement et le diagnostic.

---

# 3. Configuration réseau des VM

J’ai configuré des adresses IP fixes sur les trois VM avec Netplan.

J’ai ensuite rencontré un problème : les VM pouvaient communiquer entre elles avec leurs adresses IP mais elles ne résolvaient pas correctement les noms Internet.

Au départ, j’utilisais :

```text
1.1.1.1
8.8.8.8
```

comme serveurs DNS.

Dans mon environnement VMware, cela ne fonctionnait pas correctement.

J’ai donc utilisé :

```text
DNS : 192.168.34.2
```

qui correspond au relais DNS du réseau NAT VMware.

Après cette modification, les VM ont pu résoudre correctement les noms Internet.

---

# 4. Mise en place de SSH

Depuis la VM Manager, j’ai généré une clé SSH :

```text
~/.ssh/id_ed25519
```

J’ai ensuite copié la clé publique sur :

```text
VM Application
VM VoIP
```

Grâce à cela, la VM Manager peut se connecter aux deux autres VM sans demander le mot de passe SSH à chaque connexion.

C’est particulièrement utile pour Ansible, car Ansible utilise SSH pour exécuter les tâches sur les machines distantes.

---

# 5. Création et utilisation du dépôt Git

J’ai utilisé le dépôt :

```text
SAE5.02-Centralisation-VoIP
```

Je travaille principalement depuis la VM Manager.

Après chaque étape importante, j’utilise :

```text
git add
git commit
git push
```

afin de sauvegarder l’évolution du projet.

J’ai également créé un fichier :

```text
.gitignore
```

pour éviter de versionner certains fichiers sensibles ou inutiles.

---

# 6. Création de l’inventaire Ansible

J’ai créé :

```text
inventory/hosts.ini
```

avec deux groupes principaux :

```text
[application]
vm-app → 192.168.34.20


[voip]
vm-voip → 192.168.34.30
```

J’ai ensuite vérifié qu’Ansible pouvait communiquer avec les machines avec une commande de ping Ansible.

Le résultat obtenu était :

```text
pong
```

Cela a validé la communication entre la VM Manager et les deux machines distantes.

---

# 7. Création du rôle `common`

J’ai créé un premier rôle Ansible appelé :

```text
common
```

Son objectif est de préparer les machines en installant les paquets de base nécessaires au projet.

Il installe notamment :

```text
curl
ca-certificates
gnupg
unzip
```

Lors de la première exécution, Ansible a installé les paquets.

Lors de la deuxième exécution, les tâches étaient déjà réalisées et j’ai obtenu :

```text
changed=0
```

Cela m’a permis de commencer à vérifier l’**idempotence** du déploiement.

---

# 8. Création du rôle `docker`

J’ai ensuite créé le rôle :

```text
docker
```

Ce rôle :

```text
installe Docker
installe Docker Compose
démarre Docker
active Docker au démarrage
vérifie la version de Docker
```

J’ai obtenu :

```text
Docker 29.1.3
```

sur les machines concernées.

Là encore, une deuxième exécution ne réinstalle pas inutilement Docker.

---

# 9. Mise en place d’Ansible Vault

Je ne voulais pas mettre les vrais mots de passe MariaDB directement dans mon dépôt Git.

J’ai donc utilisé **Ansible Vault**.

J’ai créé :

```text
inventory/group_vars/application/vault.yml
```

Ce fichier contient notamment les mots de passe MariaDB sous forme chiffrée.

Lors de l’exécution du playbook, j’utilise :

```text
--ask-vault-pass
```

Il est important de distinguer deux mots de passe différents.

```text
BECOME password
→ permet à Ansible d’utiliser sudo
→ permet d’obtenir les droits administrateur
```

Alors que :

```text
Vault password
→ permet de déchiffrer les secrets Ansible Vault
```

Ce sont donc deux mécanismes différents.

---

# 10. Déploiement de MariaDB avec Docker

J’ai créé le rôle :

```text
roles/database/
```

Ce rôle génère un fichier Docker Compose et déploie un conteneur MariaDB appelé :

```text
sae502-mariadb
```

MariaDB utilise également un volume Docker afin de conserver les données même si le conteneur est supprimé ou recréé.

J’ai ensuite vérifié que ma base :

```text
centralis_db
```

était bien créée.

---

# 11. Création de la structure de la base de données

J’ai créé :

```text
database/schema.sql
```

Ce fichier contient les tables principales de Centralis :

```text
clients
sites
infos_techniques
tickets
```

J’ai ensuite automatisé l’exécution de ce fichier SQL avec Ansible.

J’ai vérifié directement dans MariaDB la création des tables avec des commandes comme :

```text
SHOW TABLES;
DESCRIBE clients;
DESCRIBE sites;
```

---

# 12. Ajout de données de démonstration

J’ai créé :

```text
database/seed.sql
```

afin d’insérer automatiquement des données fictives dans la base.

J’ai utilisé notamment :

```text
WHERE NOT EXISTS
```

pour éviter de recréer les mêmes données à chaque lancement du playbook.

J’ai créé trois clients fictifs :

```text
Client A
→ Roanne
→ Orange


Client B
→ Lyon
→ SFR


Client C
→ Paris
→ Bouygues Telecom
```

Pour la suite du projet, **Client B est devenu mon scénario principal**.

---

# 13. Création de l’application Flask

J’ai ensuite créé l’application web avec :

```text
app/app.py
app/requirements.txt
app/Dockerfile
```

La première version de l’application affichait simplement :

```text
Centralis

Application Flask opérationnelle.

Connexion à MariaDB : OK
```

Cette première version m’a permis de vérifier la chaîne :

```text
Navigateur
    ↓
Flask
    ↓
MariaDB
```

---

# 14. Création du rôle `webapp`

J’ai créé :

```text
roles/webapp/
```

Ce rôle :

```text
copie les fichiers Flask
construit l’image Docker
démarre le conteneur
vérifie le conteneur
teste la page HTTP
```

Pendant cette étape, j’ai rencontré une erreur :

```text
HTTP 500
```

Flask fonctionnait mais ne trouvait pas le fichier HTML.

J’ai identifié que le dossier :

```text
templates/
```

n’était pas copié dans l’image Docker.

J’ai donc ajouté dans le Dockerfile :

```text
COPY templates/ ./templates/
```

Après cette modification, la page Flask a fonctionné correctement.

---

# 15. Ajout de la recherche client

J’ai ajouté une fonction permettant de rechercher un client par :

```text
nom
email
domaine
```

Flask récupère le texte saisi et effectue une requête SQL avec :

```text
LIKE
```

J’ai utilisé des paramètres SQL `%s` au lieu d’insérer directement le texte de l’utilisateur dans la requête.

Cela rend la requête plus propre et limite notamment le risque d’injection SQL.

---

# 16. Création des fiches clients

J’ai ensuite rendu les clients cliquables.

Une URL comme :

```text
/client/1
```

permet d’ouvrir la fiche d’un client.

Au début, j’avais prévu une page Client puis une deuxième page Site.

J’ai finalement simplifié cette architecture pour afficher directement les informations du site dans la fiche du client.

---

# 17. Amélioration de l’interface web

J’ai créé :

```text
app/static/style.css
```

afin d’améliorer l’apparence de Centralis.

J’ai également modifié mon Dockerfile pour copier :

```text
templates/
static/
```

La fiche d’un client peut maintenant afficher notamment :

```text
Nom
Ville
Email
Domaine
Téléphone

Opérateur
IP publique
Système téléphonique
Connexion principale
Connexion de secours
Mot de passe de démonstration
```

---

# 18. Début de la partie tickets

J’ai commencé à développer une fonction permettant de créer un ticket lié à un client.

J’ai ensuite réfléchi à un fonctionnement plus proche du support réel.

Par exemple, si une personne du Client B contacte le support avec une adresse :

```text
prenom.nom@client-b.example
```

Centralis peut récupérer automatiquement :

```text
client-b.example
```

et identifier :

```text
Client B
```

Le scénario que j’ai retenu pour la suite est :

```text
Client B ne peut plus appeler Client C
et ne reçoit plus les appels provenant de Client C.
```

J’ai décidé de ne pas développer davantage les échanges dans les tickets pour l’instant, afin de me concentrer sur l’automatisation et la VoIP.

---

# 19. Création de la maquette VoIP

Je suis ensuite passé à la partie VoIP.

Sur la VM VoIP, j’ai créé deux conteneurs Docker :

```text
asterisk-b
asterisk-c
```

Ils utilisent :

```text
Asterisk 20.6.0
```

Asterisk B représente :

```text
Client B - Lyon
```

et Asterisk C représente :

```text
Client C - Paris
```

---

# 20. Création du rôle Ansible `voip`

J’ai créé un rôle Ansible :

```text
voip
```

qui automatise :

```text
la copie des fichiers Asterisk
la génération du Docker Compose
la construction de l’image
le démarrage des deux conteneurs
la vérification des conteneurs
la vérification de la version Asterisk
```

J’ai rencontré un problème pendant cette étape.

Ansible vérifiait Asterisk trop rapidement après le démarrage du conteneur.

Asterisk B avait retourné :

```text
No such command 'core show version'
```

Quelques secondes après, la commande fonctionnait correctement.

J’ai donc ajouté :

```text
retries
delay
until
```

dans Ansible.

Ansible attend maintenant qu’Asterisk soit réellement prêt avant de continuer.

---

# 21. Création du réseau Docker VoIP

J’ai créé un réseau Docker spécifique :

```text
centralis-voip-net
```

avec le réseau :

```text
172.30.0.0/24
```

J’ai attribué des IP fixes aux deux serveurs :

```text
Asterisk B
172.30.0.10

Asterisk C
172.30.0.20
```

Ces adresses sont utilisées pour permettre aux deux Asterisk de communiquer de manière stable.

---

# 22. Création du trunk SIP

J’ai configuré PJSIP sur les deux serveurs.

Sur Asterisk B :

```text
trunk-client-c
```

permet de joindre :

```text
172.30.0.20:5060
```

Sur Asterisk C :

```text
trunk-client-b
```

permet de joindre :

```text
172.30.0.10:5060
```

Au début, les trunks apparaissaient avec les états :

```text
Unavail
NonQual
```

J’ai donc vérifié les adresses des conteneurs avec :

```text
docker inspect
```

puis les informations PJSIP avec :

```text
pjsip show aor
```

Après vérification, les deux trunks sont passés en :

```text
Avail
```

Le trunk SIP fonctionne donc dans les deux sens.

---

# 23. Création des postes SIP

J’ai créé plusieurs comptes SIP.

Pour Client B :

```text
201
202
```

Pour Client C :

```text
301
302
```

Chaque poste utilise dans PJSIP :

```text
endpoint
auth
aor
```

L’`endpoint` définit le comportement du poste.

L’`auth` contient les informations d’authentification.

L’`aor` permet à Asterisk de connaître la localisation du poste enregistré.

---

# 24. Création du dialplan

J’ai ensuite configuré :

```text
extensions.conf
```

Pour Client B :

```text
2XX
→ postes internes Client B

3XX
→ trunk vers Client C
```

Pour Client C :

```text
3XX
→ postes internes Client C

2XX
→ trunk vers Client B
```

Par exemple, lorsque le poste 201 appelle 301 :

```text
201
 ↓
Asterisk B
 ↓
trunk-client-c
 ↓
Asterisk C
 ↓
301
```

Dans l’autre sens :

```text
301
 ↓
Asterisk C
 ↓
trunk-client-b
 ↓
Asterisk B
 ↓
201
```

---

# 25. Ajout du RTP pour l’audio

J’ai également configuré RTP pour transporter l’audio des communications.

Pour Asterisk B :

```text
10000-10099/UDP
```

Pour Asterisk C :

```text
10100-10199/UDP
```

J’ai publié ces plages de ports dans Docker.

Le protocole SIP sert principalement à établir la communication, alors que RTP transporte le flux audio.

---

# 26. Configuration des softphones MicroSIP

Sur mon PC Windows, j’ai utilisé deux instances MicroSIP.

Pour Client B :

```text
Poste : 201
Serveur : 192.168.34.30
Port SIP : 5060
Mot de passe de démonstration : client26
```

Pour Client C :

```text
Poste : 301
Serveur : 192.168.34.30
Port SIP : 5061
Mot de passe de démonstration : client26
```

---

# 27. Vérification des enregistrements SIP

J’ai utilisé :

```text
pjsip show contacts
```

Sur Asterisk B, j’ai obtenu :

```text
201 → Avail
trunk-client-c → Avail
```

Sur Asterisk C :

```text
301 → Avail
trunk-client-b → Avail
```

Cela confirme que les deux softphones sont enregistrés et que les deux Asterisk communiquent correctement.

---

# 28. Test réel des appels

J’ai ensuite réalisé de vrais tests d’appels.

J’ai testé :

```text
201 → 301
```

Le poste 301 sonne correctement.

J’ai également testé :

```text
301 → 201
```

Le poste 201 sonne correctement.

Ces tests valident :

```text
l’enregistrement SIP
le dialplan
le trunk SIP
le routage entre Client B et Client C
```

---

# 29. Travail sur l’idempotence globale

À plusieurs reprises, j’ai relancé mon playbook Ansible principal.

Quand aucune modification n’était nécessaire, j’ai obtenu :

```text
changed=0
failed=0
```

Cela démontre que mon déploiement est idempotent.

Ansible vérifie l’état des machines et évite de refaire inutilement les opérations déjà réalisées.

---

# 30. État actuel du projet

Aujourd’hui, les éléments suivants sont fonctionnels :

```text
Flask → OK
MariaDB → OK
Ansible → OK
Docker → OK
Ansible Vault → OK

Recherche clients → OK
Fiches clients → OK

Asterisk B → OK
Asterisk C → OK

Trunk SIP → OK

Poste 201 → enregistré
Poste 301 → enregistré

Appel 201 → 301 → OK
Appel 301 → 201 → OK
```

Les principaux éléments qu’il me reste à réaliser sont :

```text
scénarios de panne VoIP
sauvegarde/restauration MariaDB
sécurité / pare-feu
finalisation éventuelle des tickets
documentation finale
préparation de la démonstration technique
```

---

# 31. Sécurité et pare-feu — évolution prévue

La sécurité n’est pas encore complètement mise en place.

J’ai déjà quelques éléments de sécurité :

```text
Ansible Vault
→ protection des mots de passe MariaDB

Clés SSH
→ connexion entre Manager et les VM

MariaDB
→ port 3306 non publié vers l’extérieur

Réseaux Docker séparés
→ centralis-net
→ centralis-voip-net
```

Je prévois maintenant d’ajouter un rôle Ansible dédié :

```text
roles/security/
```

Son objectif sera d’automatiser le filtrage réseau des deux VM.

## Pare-feu de la VM Application

Je souhaite appliquer une politique du type :

```text
Entrant par défaut : interdit

SSH 22/TCP
→ autorisé depuis la VM Manager

Flask 5000/TCP
→ autorisé depuis le réseau utilisé pour la démonstration

MariaDB 3306/TCP
→ non exposé vers l’extérieur
```

Cela signifie que MariaDB restera accessible uniquement depuis le réseau Docker utilisé par Flask.

Le chemin restera donc :

```text
Utilisateur
   ↓
Flask : 5000
   ↓
centralis-net
   ↓
MariaDB : 3306
```

MariaDB n’a pas besoin d’être directement accessible depuis les autres machines.

## Pare-feu de la VM VoIP

Pour la VM VoIP, je dois conserver uniquement les ports nécessaires au fonctionnement de la téléphonie.

Je prévois donc :

```text
SSH 22/TCP
→ administration

SIP Client B
5060/UDP

SIP Client C
5061/UDP

RTP Asterisk B
10000-10099/UDP

RTP Asterisk C
10100-10199/UDP
```

Tout le reste sera bloqué par défaut.

Le principe sera :

```text
deny incoming par défaut
        ↓
j’autorise uniquement
les flux nécessaires
```

## Automatisation du pare-feu

Je souhaite intégrer ces règles dans Ansible afin qu’elles soient reproductibles.

Le playbook principal deviendra par exemple :

```text
common
   ↓
docker
   ↓
security
   ↓
database / webapp / voip
```

ou bien le rôle `security` pourra être appliqué après le déploiement des services, en fonction de la manière dont je vais gérer les règles liées à Docker.

Je devrai également vérifier l’interaction entre Docker et le pare-feu, car Docker crée lui-même des règles réseau lorsqu’il publie des ports.

L’objectif ne sera donc pas simplement d’activer un pare-feu, mais de vérifier réellement que :

```text
les ports nécessaires fonctionnent
les ports inutiles sont bloqués
les communications Flask ↔ MariaDB restent fonctionnelles
les communications SIP/RTP restent fonctionnelles
```

Je pourrai ensuite tester les règles avec des commandes réseau et vérifier que les services attendus restent accessibles.

---

# 32. Suite prévue du projet

Après la première présentation, je prévois de continuer dans cet ordre :

```text
1. Créer les scénarios de panne VoIP

2. Ajouter la sauvegarde et la restauration MariaDB

3. Ajouter le rôle de sécurité / pare-feu

4. Vérifier les règles réseau

5. Finaliser les fonctions importantes des tickets

6. Vérifier une nouvelle fois l’idempotence

7. Compléter la documentation

8. Préparer le scénario de démonstration technique
```

Pour la démonstration finale, mon objectif est de pouvoir montrer une chaîne complète :

```text
état initial
     ↓
commande Ansible
     ↓
déploiement automatique
     ↓
Flask / MariaDB opérationnels
     ↓
Asterisk B / C opérationnels
     ↓
trunk SIP opérationnel
     ↓
postes SIP enregistrés
     ↓
tests
     ↓
deuxième exécution Ansible
     ↓
changed=0
```
