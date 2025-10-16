
-- Crea la base de datos y tablas necesarias
CREATE DATABASE IF NOT EXISTS unified_app_db;
USE unified_app_db;

CREATE TABLE IF NOT EXISTS usuarios (
  id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(100) UNIQUE NOT NULL,
  password VARCHAR(255) NOT NULL
);

CREATE TABLE IF NOT EXISTS items (
  id INT AUTO_INCREMENT PRIMARY KEY,
  title VARCHAR(255) NOT NULL,
  description TEXT
);

-- Usuario de prueba:
INSERT IGNORE INTO usuarios (username, password) VALUES ('admin', 'admin123');
