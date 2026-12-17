from persistencia.conexion import abrir_conexion, obtener_motor


def crear_tablas():
    conexion = abrir_conexion()
    cursor = conexion.cursor()

    if obtener_motor() == "sqlite":
        sql_departamento = """
            CREATE TABLE IF NOT EXISTS departamento (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL UNIQUE
            )
        """
        sql_empleado = """
            CREATE TABLE IF NOT EXISTS empleado (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                correo TEXT NOT NULL UNIQUE,
                departamento_id INTEGER,
                FOREIGN KEY (departamento_id) REFERENCES departamento(id)
            )
        """
        sql_usuario = """
            CREATE TABLE IF NOT EXISTS usuario (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                empleado_id INTEGER NOT NULL UNIQUE,
                nombre_usuario TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                rol TEXT NOT NULL DEFAULT 'empleado'
                    CHECK (rol IN ('admin', 'empleado')),
                FOREIGN KEY (empleado_id) REFERENCES empleado(id)
            )
        """
        sql_proyecto = """
            CREATE TABLE IF NOT EXISTS proyecto (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL UNIQUE,
                estado TEXT NOT NULL DEFAULT 'activo'
                    CHECK (estado IN ('activo', 'cerrado'))
            )
        """
        sql_asignacion = """
            CREATE TABLE IF NOT EXISTS asignacion (
                proyecto_id INTEGER NOT NULL,
                empleado_id INTEGER NOT NULL,
                PRIMARY KEY (proyecto_id, empleado_id),
                FOREIGN KEY (proyecto_id) REFERENCES proyecto(id),
                FOREIGN KEY (empleado_id) REFERENCES empleado(id)
            )
        """
        sql_registro = """
            CREATE TABLE IF NOT EXISTS registro_tiempo (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                empleado_id INTEGER NOT NULL,
                proyecto_id INTEGER NOT NULL,
                fecha TEXT NOT NULL,
                horas REAL NOT NULL CHECK (horas > 0 AND horas <= 24),
                descripcion TEXT NOT NULL,
                estado TEXT NOT NULL DEFAULT 'pendiente'
                    CHECK (estado IN ('pendiente', 'aprobado', 'rechazado')),
                motivo_rechazo TEXT,
                revisado_por INTEGER,
                fecha_revision TEXT,
                CHECK (estado <> 'rechazado' OR motivo_rechazo IS NOT NULL),
                FOREIGN KEY (proyecto_id, empleado_id)
                    REFERENCES asignacion(proyecto_id, empleado_id),
                FOREIGN KEY (revisado_por) REFERENCES usuario(id)
            )
        """
        sql_indicador = """
            CREATE TABLE IF NOT EXISTS indicador (
                codigo TEXT NOT NULL CHECK (codigo IN ('uf')),
                fecha TEXT NOT NULL,
                valor REAL NOT NULL CHECK (valor > 0),
                PRIMARY KEY (codigo, fecha)
            )
        """
    else:
        sql_departamento = """
            CREATE TABLE IF NOT EXISTS departamento (
                id INT PRIMARY KEY AUTO_INCREMENT,
                nombre VARCHAR(80) NOT NULL UNIQUE
            )
        """
        sql_empleado = """
            CREATE TABLE IF NOT EXISTS empleado (
                id INT PRIMARY KEY AUTO_INCREMENT,
                nombre VARCHAR(100) NOT NULL,
                correo VARCHAR(150) NOT NULL UNIQUE,
                departamento_id INT NULL,
                FOREIGN KEY (departamento_id) REFERENCES departamento(id)
            )
        """
        sql_usuario = """
            CREATE TABLE IF NOT EXISTS usuario (
                id INT PRIMARY KEY AUTO_INCREMENT,
                empleado_id INT NOT NULL UNIQUE,
                nombre_usuario VARCHAR(40) NOT NULL UNIQUE,
                password_hash VARCHAR(100) NOT NULL,
                rol VARCHAR(10) NOT NULL DEFAULT 'empleado',
                CHECK (rol IN ('admin', 'empleado')),
                FOREIGN KEY (empleado_id) REFERENCES empleado(id)
            )
        """
        sql_proyecto = """
            CREATE TABLE IF NOT EXISTS proyecto (
                id INT PRIMARY KEY AUTO_INCREMENT,
                nombre VARCHAR(80) NOT NULL UNIQUE,
                estado VARCHAR(10) NOT NULL DEFAULT 'activo',
                CHECK (estado IN ('activo', 'cerrado'))
            )
        """
        sql_asignacion = """
            CREATE TABLE IF NOT EXISTS asignacion (
                proyecto_id INT NOT NULL,
                empleado_id INT NOT NULL,
                PRIMARY KEY (proyecto_id, empleado_id),
                FOREIGN KEY (proyecto_id) REFERENCES proyecto(id),
                FOREIGN KEY (empleado_id) REFERENCES empleado(id)
            )
        """
        sql_registro = """
            CREATE TABLE IF NOT EXISTS registro_tiempo (
                id INT PRIMARY KEY AUTO_INCREMENT,
                empleado_id INT NOT NULL,
                proyecto_id INT NOT NULL,
                fecha DATE NOT NULL,
                horas DECIMAL(4,2) NOT NULL,
                descripcion VARCHAR(200) NOT NULL,
                estado VARCHAR(10) NOT NULL DEFAULT 'pendiente',
                motivo_rechazo VARCHAR(200) NULL,
                revisado_por INT NULL,
                fecha_revision DATETIME NULL,
                CHECK (horas > 0 AND horas <= 24),
                CHECK (estado IN ('pendiente', 'aprobado', 'rechazado')),
                CHECK (estado <> 'rechazado' OR motivo_rechazo IS NOT NULL),
                FOREIGN KEY (proyecto_id, empleado_id)
                    REFERENCES asignacion(proyecto_id, empleado_id),
                FOREIGN KEY (revisado_por) REFERENCES usuario(id)
            )
        """
        sql_indicador = """
            CREATE TABLE IF NOT EXISTS indicador (
                codigo VARCHAR(10) NOT NULL,
                fecha CHAR(10) NOT NULL,
                valor DOUBLE NOT NULL,
                PRIMARY KEY (codigo, fecha),
                CHECK (codigo IN ('uf')),
                CHECK (valor > 0)
            )
        """

    cursor.execute(sql_departamento)
    cursor.execute(sql_empleado)
    cursor.execute(sql_usuario)
    cursor.execute(sql_proyecto)
    cursor.execute(sql_asignacion)
    cursor.execute(sql_registro)
    cursor.execute(sql_indicador)
    conexion.commit()
    conexion.close()


if __name__ == "__main__":
    crear_tablas()
    print("Base de datos preparada correctamente.")