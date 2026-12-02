CREATE TABLE IF NOT EXISTS clients (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nom VARCHAR(150) NOT NULL,
    email VARCHAR(150),
    domaine VARCHAR(150),
    telephone VARCHAR(30),
    date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


CREATE TABLE IF NOT EXISTS sites (
    id INT AUTO_INCREMENT PRIMARY KEY,
    client_id INT NOT NULL,
    nom VARCHAR(150) NOT NULL,
    adresse VARCHAR(255),
    ip_publique VARCHAR(45),
    operateur VARCHAR(100),
    systeme_telephonique VARCHAR(100),

    FOREIGN KEY (client_id)
        REFERENCES clients(id)
        ON DELETE CASCADE
);


CREATE TABLE IF NOT EXISTS infos_techniques (
    id INT AUTO_INCREMENT PRIMARY KEY,
    site_id INT NOT NULL,
    type_info VARCHAR(100) NOT NULL,
    valeur TEXT,
    commentaire TEXT,

    FOREIGN KEY (site_id)
        REFERENCES sites(id)
        ON DELETE CASCADE
);


CREATE TABLE IF NOT EXISTS tickets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    client_id INT NOT NULL,
    site_id INT,
    contact_email VARCHAR(150),
    objet VARCHAR(255) NOT NULL,
    description TEXT,
    statut VARCHAR(50) DEFAULT 'Ouvert',
    date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (client_id)
        REFERENCES clients(id)
        ON DELETE CASCADE,

    FOREIGN KEY (site_id)
        REFERENCES sites(id)
        ON DELETE SET NULL
);


ALTER TABLE tickets
ADD COLUMN IF NOT EXISTS contact_email VARCHAR(150) AFTER site_id;