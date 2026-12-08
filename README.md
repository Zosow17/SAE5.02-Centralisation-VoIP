1. **Définition du besoin et du sujet**  
   On est parti d’un problème réel rencontré en support téléphonie : les informations techniques des clients sont dispersées dans différents fichiers. Pour traiter un incident, un technicien peut devoir chercher le client, le site, l’opérateur, l’IP publique, le système téléphonique, etc.  
   On a donc défini **Centralis**, une application web de centralisation des informations clients, complétée par une **maquette VoIP** pour reproduire des incidents téléphoniques.

2. **Choix de l’architecture générale**  
   On a décidé d’utiliser trois VM Ubuntu 24.04 :
   ```text
   VM Manager      192.168.34.10
   → Ansible + Git

   VM Application  192.168.34.20
   → Docker
   → Flask
   → MariaDB

   VM VoIP         192.168.34.30
   → Docker
   → Asterisk B
   → Asterisk C
   ```
   Le réseau retenu est finalement le réseau NAT VMware `192.168.34.0/24`.

3. **Configuration réseau des VM**  
   On a configuré des adresses IP fixes avec Netplan.  
   On a ensuite rencontré un problème : les VM pouvaient communiquer en IP mais ne résolvaient pas correctement les noms Internet.  
   On a identifié que le DNS `1.1.1.1 / 8.8.8.8` ne fonctionnait pas correctement dans notre contexte VMware.  
   On a donc utilisé :
   ```text
   DNS : 192.168.34.2
   ```
   qui correspond au relais DNS du NAT VMware.

4. **Mise en place de SSH**  
   Depuis la VM Manager, on a généré une clé SSH :
   ```text
   ~/.ssh/id_ed25519
   ```
   Puis on a copié la clé publique sur :
   ```text
   VM Application
   VM VoIP
   ```
   Résultat : Ansible peut se connecter aux machines sans demander le mot de passe SSH à chaque fois.

5. **Création et utilisation du dépôt Git**  
   On a utilisé le dépôt :
   ```text
   SAE5.02-Centralisation-VoIP
   ```
   On a travaillé depuis la VM Manager puis fait régulièrement :
   ```text
   git add
   git commit
   git push
   ```
   On a aussi créé un `.gitignore` pour éviter de pousser certains secrets ou fichiers inutiles.

6. **Création de l’inventaire Ansible**  
   On a créé :
   ```text
   inventory/hosts.ini
   ```
   avec deux groupes :
   ```text
   [application]
   vm-app → 192.168.34.20

   [voip]
   vm-voip → 192.168.34.30
   ```
   Puis on a vérifié la communication avec :
   ```text
   ansible all -m ping
   ```
   et obtenu `pong`.

7. **Création du rôle `common`**  
   Le premier rôle Ansible installé sert à préparer les machines.  
   Il installe par exemple :
   ```text
   curl
   ca-certificates
   gnupg
   unzip
   ```
   On l’a lancé une première fois avec des changements puis une deuxième fois avec `changed=0`.  
   C’était notre première vérification de l’**idempotence**.

8. **Création du rôle `docker`**  
   On a créé un rôle dédié qui :
   ```text
   installe Docker
   installe Docker Compose
   démarre Docker
   active Docker au démarrage
   vérifie la version
   ```
   On a obtenu Docker `29.1.3` sur les VM.  
   Là encore, une seconde exécution ne refaisait pas inutilement l’installation.

9. **Mise en place d’Ansible Vault**  
   On ne voulait pas mettre les vrais mots de passe MariaDB directement dans Git.  
   On a donc créé :
   ```text
   inventory/group_vars/application/vault.yml
   ```
   contenant les mots de passe MariaDB sous forme chiffrée.  
   On a ensuite utilisé :
   ```text
   --ask-vault-pass
   ```
   pendant l’exécution du playbook.  
   On a aussi bien distingué :
   ```text
   BECOME password
   → sudo / droits administrateur

   Vault password
   → déchiffrer les secrets Ansible
   ```

10. **Déploiement de MariaDB avec Docker**  
    On a créé le rôle :
    ```text
    roles/database/
    ```
    qui génère un Docker Compose et déploie :
    ```text
    sae502-mariadb
    ```
    MariaDB utilise un volume Docker pour conserver les données même si le conteneur est supprimé ou recréé.  
    On a vérifié que la base :
    ```text
    centralis_db
    ```
    existait bien.

11. **Création de la structure de la base de données**  
    On a créé `database/schema.sql`.  
    On y a créé plusieurs tables :
    ```text
    clients
    sites
    infos_techniques
    tickets
    ```
    On a ensuite automatisé l’exécution de ce fichier SQL avec Ansible.  
    On a vérifié les tables directement dans MariaDB avec `SHOW TABLES` et `DESCRIBE`.

12. **Ajout de données de démonstration**  
    On a créé :
    ```text
    database/seed.sql
    ```
    pour insérer des clients fictifs.  
    On a utilisé `WHERE NOT EXISTS` afin d’éviter de recréer les mêmes données à chaque exécution Ansible.  
    Ensuite on a retenu trois clients :
    ```text
    Client A → Roanne → Orange
    Client B → Lyon → SFR
    Client C → Paris → Bouygues Telecom
    ```
    Pour la suite du projet, **Client B est devenu notre scénario principal**.

13. **Création de l’application Flask**  
    On a créé :
    ```text
    app/app.py
    app/requirements.txt
    app/Dockerfile
    ```
    L’application Flask a d’abord simplement affiché :
    ```text
    Centralis
    Application Flask opérationnelle
    Connexion à MariaDB : OK
    ```
    Cela nous a permis de prouver la chaîne :
    ```text
    navigateur
       ↓
    Flask
       ↓
    MariaDB
    ```

14. **Création du rôle `webapp`**  
    On a créé :
    ```text
    roles/webapp/
    ```
    qui :
    ```text
    copie l’application
    construit l’image Flask
    démarre le conteneur
    vérifie que le conteneur fonctionne
    vérifie la page HTTP
    ```
    On a eu une erreur HTTP `500` parce que le dossier `templates` n’était pas copié dans l’image Docker.  
    On a corrigé le `Dockerfile` avec :
    ```text
    COPY templates/ ./templates/
    ```
    et ensuite Flask a répondu correctement.

15. **Ajout de la recherche client**  
    On a ajouté une barre permettant de chercher :
    ```text
    nom
    email
    domaine
    ```
    Flask récupère le texte saisi et fait une requête SQL avec `LIKE`.  
    On a utilisé des paramètres SQL `%s` au lieu de construire la requête directement, ce qui est plus propre et plus sécurisé.

16. **Création des fiches clients**  
    On a ensuite rendu les clients cliquables.  
    Une URL comme :
    ```text
    /client/1
    ```
    permet d’afficher les informations du client.  
    Au début, on avait séparé `Client` et `Site`, puis on a simplifié l’interface pour afficher directement les informations du site dans la fiche client.

17. **Amélioration de l’interface web**  
    On a ajouté du CSS avec :
    ```text
    app/static/style.css
    ```
    pour obtenir une interface plus propre.  
    On a aussi modifié le Dockerfile pour copier :
    ```text
    templates/
    static/
    ```
    La fiche affiche maintenant notamment :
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

18. **Début de la partie tickets**  
    On a créé la logique permettant d’associer un ticket à un client.  
    Ensuite on a réfléchi à un fonctionnement plus proche du support réel : le technicien saisit par exemple :
    ```text
    prenom.nom@client-b.example
    ```
    Centralis récupère :
    ```text
    client-b.example
    ```
    et peut identifier automatiquement **Client B**.  
    Pour le scénario prévu :
    ```text
    Client B ne peut plus appeler Client C
    et ne reçoit plus les appels de Client C.
    ```
    On a décidé de ne pas développer davantage les échanges dans les tickets pour l’instant afin de garder du temps pour les parties importantes.

19. **Création de la maquette VoIP**  
    On est ensuite passé à la VM VoIP.  
    On a créé deux conteneurs :
    ```text
    asterisk-b
    asterisk-c
    ```
    qui utilisent Asterisk 20.6.0.  
    Asterisk B représente :
    ```text
    Client B - Lyon
    ```
    et Asterisk C :
    ```text
    Client C - Paris
    ```

20. **Création du rôle Ansible `voip`**  
    On a automatisé :
    ```text
    copie des fichiers Asterisk
    génération du Docker Compose
    construction de l’image
    démarrage des deux Asterisk
    vérification des conteneurs
    vérification de la version Asterisk
    ```
    Au début, Ansible vérifiait Asterisk trop rapidement.  
    Asterisk B avait répondu :
    ```text
    No such command 'core show version'
    ```
    Quelques secondes après, la commande fonctionnait.  
    On a donc ajouté :
    ```text
    retries
    delay
    until
    ```
    pour attendre réellement qu’Asterisk soit prêt.

21. **Création du réseau Docker VoIP**  
    On a créé :
    ```text
    centralis-voip-net
    172.30.0.0/24
    ```
    avec des IP fixes :
    ```text
    Asterisk B → 172.30.0.10
    Asterisk C → 172.30.0.20
    ```

22. **Création du trunk SIP**  
    On a configuré PJSIP sur les deux Asterisk :
    ```text
    trunk-client-c
    trunk-client-b
    ```
    Asterisk B sait que Client C est :
    ```text
    172.30.0.20:5060
    ```
    et Asterisk C sait que Client B est :
    ```text
    172.30.0.10:5060
    ```
    Au début, les trunks apparaissaient :
    ```text
    Unavail
    NonQual
    ```
    On a vérifié les IP Docker avec `docker inspect`, puis `pjsip show aor`.  
    Quelques secondes plus tard, les deux étaient :
    ```text
    Avail
    ```
    Donc le trunk fonctionne dans les deux sens.

23. **Création des postes SIP**  
    On a créé :
    ```text
    Client B :
    201
    202

    Client C :
    301
    302
    ```
    Chaque poste possède :
    ```text
    endpoint
    auth
    aor
    ```
    dans `pjsip.conf`.

24. **Création du dialplan**  
    On a configuré les règles dans `extensions.conf`.  
    Pour Client B :
    ```text
    2XX → postes internes Client B
    3XX → trunk vers Client C
    ```
    Pour Client C :
    ```text
    3XX → postes internes Client C
    2XX → trunk vers Client B
    ```
    Donc quand `201` appelle `301` :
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

25. **Ajout du RTP pour l’audio**  
    On a également préparé les ports RTP :
    ```text
    Asterisk B :
    10000-10099

    Asterisk C :
    10100-10199
    ```
    et publié ces ports dans Docker.

26. **Configuration des softphones MicroSIP**  
    Sur Windows, on a utilisé deux instances MicroSIP.  
    Pour Client B :
    ```text
    Poste : 201
    Serveur : 192.168.34.30
    Port SIP : 5060
    Mot de passe : client26
    ```
    Pour Client C :
    ```text
    Poste : 301
    Serveur : 192.168.34.30
    Port SIP : 5061
    Mot de passe : client26
    ```

27. **Vérification des enregistrements SIP**  
    Avec :
    ```text
    pjsip show contacts
    ```
    on a obtenu :
    ```text
    201 → Avail
    trunk-client-c → Avail
    ```
    sur Asterisk B, et :
    ```text
    301 → Avail
    trunk-client-b → Avail
    ```
    sur Asterisk C.

28. **Test réel des appels**  
    Tu as ensuite testé réellement :
    ```text
    201 → 301
    ```
    et :
    ```text
    301 → 201
    ```
    Les téléphones sonnent correctement.  
    Donc on a validé :
    ```text
    enregistrement SIP
    dialplan
    trunk SIP
    routage B ↔ C
    ```

29. **Travail sur l’idempotence globale**  
    À plusieurs reprises, on a relancé :
    ```text
    ansible-playbook ...
    ```
    et obtenu :
    ```text
    changed=0
    failed=0
    ```
    quand aucune modification n’était nécessaire.  
    C’est une preuve importante d’idempotence pour la démonstration.

30. **État actuel et prochaines étapes**  
    Aujourd’hui, la base fonctionnelle du projet est là :
    ```text
    Flask → OK
    MariaDB → OK
    Ansible → OK
    Docker → OK
    Vault → OK
    Recherche clients → OK
    Fiches clients → OK
    2 Asterisk → OK
    Trunk SIP → OK
    201 et 301 enregistrés → OK
    appels 201 ↔ 301 → OK
    ```
    Ce qu’il reste surtout après la présentation :
    ```text
    scénarios de panne VoIP
    sauvegarde/restauration MariaDB
    rôle sécurité / pare-feu
    finalisation éventuelle des tickets
    documentation finale
    préparation de la démonstration technique
    ```

Pour demain, tu n’as évidemment **pas besoin de raconter les 30 étapes une par une pendant 6 minutes**. Mais tu dois connaître cette chronologie, parce que si le professeur te demande par exemple *« Comment avez-vous commencé ? », « Quel problème avez-vous rencontré avec Asterisk ? », « Comment avez-vous vérifié le trunk ? »*, tu sauras raconter précisément ce que tu as fait.

Pour l’oral de 6 minutes, on va maintenant transformer toute cette chronologie en **6 étapes très claires : besoin → architecture → application → automatisation → VoIP → difficultés et suite**.
