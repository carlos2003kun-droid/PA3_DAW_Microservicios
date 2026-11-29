CREATE DATABASE IF NOT EXISTS db_estudiantes;
USE db_estudiantes;

-- Tabla de Estudiantes
CREATE TABLE IF NOT EXISTS estudiantes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    codigo VARCHAR(20) NOT NULL UNIQUE,
    nombres VARCHAR(100) NOT NULL,
    apellidos VARCHAR(100) NOT NULL,
    correo VARCHAR(120) NOT NULL UNIQUE,
    carrera VARCHAR(120) NOT NULL,
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Índices para optimización de consultas
CREATE INDEX idx_estudiante_codigo ON estudiantes(codigo);
CREATE INDEX idx_estudiante_carrera ON estudiantes(carrera);

-- Procedimientos Almacenados para operaciones CRUD
DELIMITER //

CREATE PROCEDURE sp_listar_estudiantes()
BEGIN
    SELECT id, codigo, nombres, apellidos, correo, carrera
    FROM estudiantes
    ORDER BY id ASC;
END //

CREATE PROCEDURE sp_obtener_estudiante(IN p_id INT)
BEGIN
    SELECT id, codigo, nombres, apellidos, correo, carrera
    FROM estudiantes
    WHERE id = p_id;
END //

CREATE PROCEDURE sp_registrar_estudiante(
    IN p_codigo VARCHAR(20),
    IN p_nombres VARCHAR(100),
    IN p_apellidos VARCHAR(100),
    IN p_correo VARCHAR(120),
    IN p_carrera VARCHAR(120)
)
BEGIN
    INSERT INTO estudiantes (codigo, nombres, apellidos, correo, carrera)
    VALUES (p_codigo, p_nombres, p_apellidos, p_correo, p_carrera);
    SELECT LAST_INSERT_ID() AS id;
END //

CREATE PROCEDURE sp_actualizar_estudiante(
    IN p_id INT,
    IN p_codigo VARCHAR(20),
    IN p_nombres VARCHAR(100),
    IN p_apellidos VARCHAR(100),
    IN p_correo VARCHAR(120),
    IN p_carrera VARCHAR(120)
)
BEGIN
    UPDATE estudiantes
    SET codigo = p_codigo,
        nombres = p_nombres,
        apellidos = p_apellidos,
        correo = p_correo,
        carrera = p_carrera
    WHERE id = p_id;
    SELECT ROW_COUNT() AS afectados;
END //

CREATE PROCEDURE sp_eliminar_estudiante(IN p_id INT)
BEGIN
    DELETE FROM estudiantes WHERE id = p_id;
    SELECT ROW_COUNT() AS afectados;
END //

DELIMITER ;
