-- Crea la tabla de estudiantes al iniciar la base de datos por primera vez
CREATE TABLE IF NOT EXISTS estudiantes (
    cedula     VARCHAR(20)  PRIMARY KEY,
    apellidos  VARCHAR(100) NOT NULL,
    nombres    VARCHAR(100) NOT NULL,
    telefono   VARCHAR(20),
    direccion  VARCHAR(200),
    edad       INTEGER CHECK (edad BETWEEN 1 AND 120)
);

-- Dos registros de ejemplo
INSERT INTO estudiantes (cedula, apellidos, nombres, telefono, direccion, edad) VALUES
('0501234567', 'Jami Tercero', 'Robinson Israel', '0991234567', 'Salcedo', 30),
('0507654321', 'Vega Vega', 'Mauro', '0987654321', 'Pujili', 22)
ON CONFLICT (cedula) DO NOTHING;
