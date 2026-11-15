INSERT INTO clients (nom, email, domaine, telephone)
SELECT 'Client Demo Lyon', 'contact@demo-lyon.fr', 'demo-lyon.fr', '0400000001'
WHERE NOT EXISTS (
    SELECT 1
    FROM clients
    WHERE domaine = 'demo-lyon.fr'
);

INSERT INTO clients (nom, email, domaine, telephone)
SELECT 'Client Demo Roanne', 'contact@demo-roanne.fr', 'demo-roanne.fr', '0400000002'
WHERE NOT EXISTS (
    SELECT 1
    FROM clients
    WHERE domaine = 'demo-roanne.fr'
);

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
    'Site Lyon',
    'Lyon',
    '203.0.113.10',
    'Operateur Demo',
    'OXO Connect'
FROM clients
WHERE domaine = 'demo-lyon.fr'
AND NOT EXISTS (
    SELECT 1
    FROM sites
    WHERE nom = 'Site Lyon'
);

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
    'Site Roanne',
    'Roanne',
    '203.0.113.20',
    'Operateur Demo',
    'Asterisk'
FROM clients
WHERE domaine = 'demo-roanne.fr'
AND NOT EXISTS (
    SELECT 1
    FROM sites
    WHERE nom = 'Site Roanne'
);
