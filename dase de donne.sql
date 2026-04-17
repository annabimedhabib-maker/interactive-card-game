-- Création de la base de données
CREATE DATABASE IF NOT EXISTS jeu_pyramide;
USE jeu_pyramide;

-- Table des utilisateurs
CREATE TABLE IF NOT EXISTS utilisateurs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    date_inscription DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Table des scores
CREATE TABLE IF NOT EXISTS scores (
    id INT AUTO_INCREMENT PRIMARY KEY,
    utilisateur_id INT,
    points INT NOT NULL,
    date_partie DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (utilisateur_id) REFERENCES utilisateurs(id)
);

-- Table des statistiques
CREATE TABLE IF NOT EXISTS statistiques (
    id INT AUTO_INCREMENT PRIMARY KEY,
    utilisateur_id INT,
    parties_jouees INT DEFAULT 0,
    parties_gagnees INT DEFAULT 0,
    meilleur_score INT DEFAULT 0,
    FOREIGN KEY (utilisateur_id) REFERENCES utilisateurs(id)
);

-- Procédure stockée pour créer un nouveau compte
DELIMITER //
CREATE PROCEDURE creer_compte(
    IN p_username VARCHAR(50),
    IN p_password VARCHAR(255)
)
BEGIN
    INSERT INTO utilisateurs (username, password) VALUES (p_username, p_password);
    INSERT INTO statistiques (utilisateur_id, parties_jouees, parties_gagnees, meilleur_score)
    VALUES (LAST_INSERT_ID(), 0, 0, 0);
END //
DELIMITER ;

-- Procédure stockée pour mettre à jour les statistiques
DELIMITER //
CREATE PROCEDURE update_statistiques(
    IN p_utilisateur_id INT,
    IN p_a_gagne BOOLEAN,
    IN p_score INT
)
BEGIN
    UPDATE statistiques 
    SET parties_jouees = parties_jouees + 1,
        parties_gagnees = CASE WHEN p_a_gagne THEN parties_gagnees + 1 ELSE parties_gagnees END,
        meilleur_score = CASE WHEN p_score > meilleur_score THEN p_score ELSE meilleur_score END
    WHERE utilisateur_id = p_utilisateur_id;
    
    INSERT INTO scores (utilisateur_id, points) VALUES (p_utilisateur_id, p_score);
END //
DELIMITER ;

-- Procédure stockée pour obtenir les statistiques d'un joueur
DELIMITER //
CREATE PROCEDURE get_statistiques(
    IN p_username VARCHAR(50)
)
BEGIN
    SELECT s.*, u.username
    FROM statistiques s
    JOIN utilisateurs u ON u.id = s.utilisateur_id
    WHERE u.username = p_username;
END //
DELIMITER ;

-- Procédure stockée pour vérifier les identifiants de connexion
DELIMITER //
CREATE PROCEDURE verifier_connexion(
    IN p_username VARCHAR(50),
    IN p_password VARCHAR(255)
)
BEGIN
    SELECT id, username
    FROM utilisateurs
    WHERE username = p_username AND password = p_password;
END //
DELIMITER ;

-- Création d'un compte de test
CALL creer_compte('test', 'test123');