-- =====================================================
-- SUPPRESSION DES ANCIENS CLIENTS DE DEMONSTRATION
-- =====================================================

DELETE FROM clients
WHERE domaine IN (
    'demo-lyon.fr',
    'demo-roanne.fr'
);


-- =====================================================
-- CLIENT A - ROANNE
-- =====================================================

INSERT INTO clients (
    nom,
    email,
    domaine,
    telephone
)
SELECT
    'Client A',
    'contact@client-a.example',
    'client-a.example',
    '04 00 00 00 01'
WHERE NOT EXISTS (
    SELECT 1
    FROM clients
    WHERE domaine = 'client-a.example'
);


UPDATE clients
SET
    nom = 'Client A',
    email = 'contact@client-a.example',
    telephone = '04 00 00 00 01'
WHERE domaine = 'client-a.example';


INSERT INTO sites (
    client_id,
    nom,
    adresse,
    ip_publique,
    operateur,
    systeme_telephonique
)
SELECT
    id,
    'Site A',
    'Roanne',
    '192.0.2.10',
    'Orange',
    'Alcatel-Lucent OXO Connect'
FROM clients
WHERE domaine = 'client-a.example'
AND NOT EXISTS (
    SELECT 1
    FROM sites
    WHERE client_id = clients.id
    AND nom = 'Site A'
);


UPDATE sites
JOIN clients
    ON sites.client_id = clients.id
SET
    sites.adresse = 'Roanne',
    sites.ip_publique = '192.0.2.10',
    sites.operateur = 'Orange',
    sites.systeme_telephonique = 'Alcatel-Lucent OXO Connect'
WHERE clients.domaine = 'client-a.example'
AND sites.nom = 'Site A';


-- =====================================================
-- CLIENT B - LYON
-- =====================================================

INSERT INTO clients (
    nom,
    email,
    domaine,
    telephone
)
SELECT
    'Client B',
    'contact@client-b.example',
    'client-b.example',
    '04 00 00 00 02'
WHERE NOT EXISTS (
    SELECT 1
    FROM clients
    WHERE domaine = 'client-b.example'
);


UPDATE clients
SET
    nom = 'Client B',
    email = 'contact@client-b.example',
    telephone = '04 00 00 00 02'
WHERE domaine = 'client-b.example';


INSERT INTO sites (
    client_id,
    nom,
    adresse,
    ip_publique,
    operateur,
    systeme_telephonique
)
SELECT
    id,
    'Site B',
    'Lyon',
    '198.51.100.20',
    'SFR',
    'Asterisk'
FROM clients
WHERE domaine = 'client-b.example'
AND NOT EXISTS (
    SELECT 1
    FROM sites
    WHERE client_id = clients.id
    AND nom = 'Site B'
);


UPDATE sites
JOIN clients
    ON sites.client_id = clients.id
SET
    sites.adresse = 'Lyon',
    sites.ip_publique = '198.51.100.20',
    sites.operateur = 'SFR',
    sites.systeme_telephonique = 'Asterisk'
WHERE clients.domaine = 'client-b.example'
AND sites.nom = 'Site B';


-- =====================================================
-- CLIENT C - PARIS
-- =====================================================

INSERT INTO clients (
    nom,
    email,
    domaine,
    telephone
)
SELECT
    'Client C',
    'contact@client-c.example',
    'client-c.example',
    '04 00 00 00 03'
WHERE NOT EXISTS (
    SELECT 1
    FROM clients
    WHERE domaine = 'client-c.example'
);


UPDATE clients
SET
    nom = 'Client C',
    email = 'contact@client-c.example',
    telephone = '04 00 00 00 03'
WHERE domaine = 'client-c.example';


INSERT INTO sites (
    client_id,
    nom,
    adresse,
    ip_publique,
    operateur,
    systeme_telephonique
)
SELECT
    id,
    'Site C',
    'Paris',
    '203.0.113.30',
    'Bouygues Telecom',
    'Asterisk'
FROM clients
WHERE domaine = 'client-c.example'
AND NOT EXISTS (
    SELECT 1
    FROM sites
    WHERE client_id = clients.id
    AND nom = 'Site C'
);


UPDATE sites
JOIN clients
    ON sites.client_id = clients.id
SET
    sites.adresse = 'Paris',
    sites.ip_publique = '203.0.113.30',
    sites.operateur = 'Bouygues Telecom',
    sites.systeme_telephonique = 'Asterisk'
WHERE clients.domaine = 'client-c.example'
AND sites.nom = 'Site C';


-- =====================================================
-- SUPPRESSION DES ANCIENNES INFORMATIONS TECHNIQUES
-- DE NOS 3 CLIENTS DE DEMONSTRATION
-- =====================================================

DELETE infos_techniques
FROM infos_techniques
JOIN sites
    ON infos_techniques.site_id = sites.id
JOIN clients
    ON sites.client_id = clients.id
WHERE clients.domaine IN (
    'client-a.example',
    'client-b.example',
    'client-c.example'
);


-- =====================================================
-- INFORMATIONS TECHNIQUES CLIENT A
-- =====================================================

INSERT INTO infos_techniques (
    site_id,
    type_info,
    valeur,
    commentaire
)
SELECT
    sites.id,
    'Connexion principale',
    'FTTO',
    NULL
FROM sites
JOIN clients
    ON sites.client_id = clients.id
WHERE clients.domaine = 'client-a.example'
AND sites.nom = 'Site A';


INSERT INTO infos_techniques (
    site_id,
    type_info,
    valeur,
    commentaire
)
SELECT
    sites.id,
    'Connexion de secours',
    'FTTH',
    NULL
FROM sites
JOIN clients
    ON sites.client_id = clients.id
WHERE clients.domaine = 'client-a.example'
AND sites.nom = 'Site A';


INSERT INTO infos_techniques (
    site_id,
    type_info,
    valeur,
    commentaire
)
SELECT
    sites.id,
    'Mot de passe système',
    'client26',
    NULL
FROM sites
JOIN clients
    ON sites.client_id = clients.id
WHERE clients.domaine = 'client-a.example'
AND sites.nom = 'Site A';


-- =====================================================
-- INFORMATIONS TECHNIQUES CLIENT B
-- =====================================================

INSERT INTO infos_techniques (
    site_id,
    type_info,
    valeur,
    commentaire
)
SELECT
    sites.id,
    'Connexion principale',
    'FTTH',
    NULL
FROM sites
JOIN clients
    ON sites.client_id = clients.id
WHERE clients.domaine = 'client-b.example'
AND sites.nom = 'Site B';


INSERT INTO infos_techniques (
    site_id,
    type_info,
    valeur,
    commentaire
)
SELECT
    sites.id,
    'Connexion de secours',
    'Aucune',
    NULL
FROM sites
JOIN clients
    ON sites.client_id = clients.id
WHERE clients.domaine = 'client-b.example'
AND sites.nom = 'Site B';


INSERT INTO infos_techniques (
    site_id,
    type_info,
    valeur,
    commentaire
)
SELECT
    sites.id,
    'Mot de passe système',
    'client26',
    NULL
FROM sites
JOIN clients
    ON sites.client_id = clients.id
WHERE clients.domaine = 'client-b.example'
AND sites.nom = 'Site B';


-- =====================================================
-- INFORMATIONS TECHNIQUES CLIENT C
-- =====================================================

INSERT INTO infos_techniques (
    site_id,
    type_info,
    valeur,
    commentaire
)
SELECT
    sites.id,
    'Connexion principale',
    'FTTO',
    NULL
FROM sites
JOIN clients
    ON sites.client_id = clients.id
WHERE clients.domaine = 'client-c.example'
AND sites.nom = 'Site C';


INSERT INTO infos_techniques (
    site_id,
    type_info,
    valeur,
    commentaire
)
SELECT
    sites.id,
    'Connexion de secours',
    'FTTH',
    NULL
FROM sites
JOIN clients
    ON sites.client_id = clients.id
WHERE clients.domaine = 'client-c.example'
AND sites.nom = 'Site C';


INSERT INTO infos_techniques (
    site_id,
    type_info,
    valeur,
    commentaire
)
SELECT
    sites.id,
    'Mot de passe système',
    'client26',
    NULL
FROM sites
JOIN clients
    ON sites.client_id = clients.id
WHERE clients.domaine = 'client-c.example'
AND sites.nom = 'Site C';