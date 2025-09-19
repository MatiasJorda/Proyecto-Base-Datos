import bcrypt
import questionary
import subprocess
from db.db_connection import connect_to_db
from config import DB_CONFIG


def levantar_docker():
    try:
        print("Levantando el contenedor Docker...")
        subprocess.run(["docker-compose", "up", "-d"], check=True)
        print("Docker levantado con éxito.\n")
    except Exception as e:
        print(e)



def crear_base_de_datos(cursor):
    try:
        print("Creando base de datos...")
        cursor.execute("DROP DATABASE IF EXISTS DeportesUcu;")
        cursor.execute("CREATE DATABASE DeportesUcu DEFAULT CHARACTER SET utf8 COLLATE utf8_spanish_ci;")
        cursor.execute("USE DeportesUcu;")
        print("Base de datos creada con éxito.\n")
    except Exception as e:
        print(e)

def crear_tablas(cursor):
    try:
        print("Creando tablas...")
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS login (
            correo VARCHAR(255) PRIMARY KEY,
            contraseña VARCHAR(255) NOT NULL,
            rol VARCHAR(50) NOT NULL
        );
        """)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS actividades (
            id INT AUTO_INCREMENT PRIMARY KEY,
            descripcion VARCHAR(100) NOT NULL,
            costo DECIMAL(10, 2) NOT NULL,
            edad_minima INT NOT NULL,
            UNIQUE (id)
        );
        """)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS equipamiento (
            id INT AUTO_INCREMENT PRIMARY KEY,
            id_actividad INT,
            descripcion VARCHAR(100) NOT NULL,
            costo DECIMAL(10, 2) NOT NULL,
            FOREIGN KEY (id_actividad) REFERENCES actividades(id),
            UNIQUE(id)
        );
        """)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS instructores (
            ci INT PRIMARY KEY,
            nombre VARCHAR(100) NOT NULL,
            apellido VARCHAR(100) NOT NULL,
            correo_electronico VARCHAR(255) NOT NULL,
            UNIQUE(ci)
        );
        """)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS turnos (
            id INT AUTO_INCREMENT PRIMARY KEY,
            descripcion VARCHAR(100) NOT NULL,
            hora_inicio TIME NOT NULL,
            hora_fin TIME NOT NULL,
            UNIQUE(id)
        );
        """)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS alumnos (
            ci INT PRIMARY KEY,
            nombre VARCHAR(100) NOT NULL,
            apellido VARCHAR(100) NOT NULL,
            fecha_nacimiento DATE NOT NULL,
            num_contacto INT NOT NULL,
            correo_electronico VARCHAR(255) NOT NULL,
            UNIQUE(ci)
        );
        """)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS clase (
            id INT AUTO_INCREMENT PRIMARY KEY,
            ci_instructor INT NOT NULL,
            id_actividad INT,
            id_turno INT,
            dictada BOOLEAN NOT NULL DEFAULT 0,
            FOREIGN KEY (ci_instructor) REFERENCES instructores(ci),
            FOREIGN KEY (id_actividad) REFERENCES actividades(id),
            FOREIGN KEY (id_turno) REFERENCES turnos(id),
            UNIQUE(id)
        );
        """)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS alumno_clase (
            id_clase INT,
            ci_alumno INT NOT NULL,
            id_equipamiento INT,
            PRIMARY KEY (id_clase, ci_alumno),
            FOREIGN KEY (id_clase) REFERENCES clase(id),
            FOREIGN KEY (ci_alumno) REFERENCES alumnos(ci),
            FOREIGN KEY (id_equipamiento) REFERENCES equipamiento(id)
        );
        """)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS administradores (
            ci INT PRIMARY KEY,
            nombre VARCHAR(100) NOT NULL,
            apellido VARCHAR(100) NOT NULL,
            correo_electronico VARCHAR(255) NOT NULL,
            UNIQUE(ci)
        );
        """)
        print("Tablas creadas con éxito.\n")
    except Exception as e:
        print(e)

def insertar_usuario_login(cursor, correo, password, rol):
    try:
        print(f"Ingresando usuario: {correo}...")
        hash_pass = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        cursor.execute("INSERT INTO login (correo, contraseña, rol) VALUES (%s, %s, %s)", (correo, hash_pass, rol))
        print(f"Usuario {correo} ingresado con éxito.")
    except Exception as e:
        print(e)

def insertar_usuarios(cursor):
    try:
        # Lista de usuarios con roles y contraseñas en texto plano
        usuarios = [
            # Instructores
            ('ana.gomez@ucu.edu.uy', 'anag1234', 'instructor'),
            ('laura.martinez@ucu.edu.uy', 'lauram1234', 'instructor'),
            ('carlos.ramirez@ucu.edu.uy', 'carlosr1234', 'instructor'),
            # Administradores
            ('maria.gonzalez@ucu.edu.uy', 'mariag1234', 'administrador'),
            ('javier.diaz@ucu.edu.uy', 'javierd1234', 'administrador'),
            ('carlos.rodriguez@ucu.edu.uy', 'carlosr1234', 'administrador'),
            # Alumnos
            ('martin.perez@ucu.edu.uy', 'martinp1234', 'alumno'),
            ('sofia.lopez@ucu.edu.uy', 'sofial1234', 'alumno'),
            ('juan.rodriguez@ucu.edu.uy', 'juanr1234', 'alumno')
        ]

        for correo, password, rol in usuarios:
            insertar_usuario_login(cursor, correo, password, rol)

        print("\n")
    except Exception as e:
        print(e)

def insertar_actividades(cursor):
    try:
        print("Insertando actividades...")
        cursor.execute("""
        INSERT INTO actividades (descripcion, costo, edad_minima) VALUES
        ('Snowboard', 150.00, 12),
        ('Ski', 180.00, 10),
        ('Moto de Nieve', 200.00, 16);
        """)
        print("Actividades insertadas con éxito.\n")
    except Exception as e:
        print(e)

def insertar_equipamiento(cursor):
    try:
        print("Insertando equipamiento...")
        cursor.execute("""
        INSERT INTO equipamiento (id_actividad, descripcion, costo) VALUES
        (1, 'KIT SNOWBOARD (Tabla de Snowboard - Casco)', 70.00),
        (2, 'KIT SKI (Esquis - Casco)', 80.00),
        (3, 'KIT MOTO DE NIEVE (Casco - Mono)', 70.00);
        """)
        print("Equipamiento insertado con éxito.\n")
    except Exception as e:
        print(e)

def insertar_instructores(cursor):
    try:
        print("Insertando instructores...")
        # Insertar instructores
        cursor.execute("""
        INSERT INTO instructores (ci, nombre, apellido, correo_electronico) VALUES
        (12345678, 'Carlos', 'Ramírez', 'carlos.ramirez@ucu.edu.uy'),
        (87654321, 'Laura', 'Martínez', 'laura.martinez@ucu.edu.uy'),
        (11223344, 'Ana', 'Gómez', 'ana.gomez@ucu.edu.uy');
        """)
        print("Instructores insertados con éxito.\n")
    except Exception as e:
        print(e)


def insertar_turnos(cursor):
    try:
        print("Insertando turnos...")
        # Insertar turnos
        cursor.execute("""
        INSERT INTO turnos (descripcion, hora_inicio, hora_fin) VALUES
        ('Mañana', '09:00', '11:00'),
        ('Tarde', '12:00', '14:00'),
        ('Vespertino', '16:00', '18:00');
        """)
        print("Turnos insertados con éxito.\n")
    except Exception as e:
        print(e)

def insertar_alumnos(cursor):
    try:
        print("Insertando alumnos...")
        # Insertar alumnos
        cursor.execute("""
        INSERT INTO alumnos (ci, nombre, apellido, fecha_nacimiento, num_contacto, correo_electronico) VALUES
        (20123456, 'Martín', 'Pérez', '2005-06-15', 091934921, 'martin.perez@ucu.edu.uy'),
        (20345678, 'Sofía', 'López', '2008-08-20', 092932123, 'sofia.lopez@ucu.edu.uy'),
        (20456789, 'Juan', 'Rodríguez', '2000-03-12', 099213921, 'juan.rodriguez@ucu.edu.uy');
        """)
        print("Alumnos insertados con éxito.\n")
    except Exception as e:
        print(e)


def insertar_clases(cursor):
    try:
        print("Insertando clases...")
        # Insertar clases
        cursor.execute("""
        INSERT INTO clase (ci_instructor, id_actividad, id_turno, dictada) VALUES
        (12345678, 1, 1, 0),
        (87654321, 2, 2, 0),
        (11223344, 3, 3, 1);
        """)
        print("Clases insertadas con éxito.\n")
    except Exception as e:
        print(e)

def insertar_alumno_clase(cursor):
    try:
        print("Insertando alumno_clase...")
        # Insertar alumno_clase
        cursor.execute("""
        INSERT INTO alumno_clase (id_clase, ci_alumno, id_equipamiento) VALUES
        (1, 20123456, 1),
        (1, 20345678, 2),
        (2, 20456789, 2),
        (3, 20123456, 3);
        """)
        print("Alumno_clase insertados con éxito.\n")
    except Exception as e:
        print(e)

def insertar_administradores(cursor):
    try:
        print("Insertando administradores...")
        # Insertar administradores
        cursor.execute("""
        INSERT INTO administradores (ci, nombre, apellido, correo_electronico) VALUES
        (30012345, 'María', 'González', 'maria.gonzalez@ucu.edu.uy'),
        (30054321, 'Javier', 'Díaz', 'javier.diaz@ucu.edu.uy'),
        (30021353, 'Carlos', 'Rodríguez', 'carlos.rodriguez@ucu.edu.uy');
        """)
        print("Administradores insertados con éxito.\n")
    except Exception as e:
        print(e)

def crear_usuarios_mysql(cursor):
    try:
        print("Creando usuarios y dando permisos...")
        cursor.execute("DROP USER IF EXISTS 'administrador'@'%';")
        cursor.execute("DROP USER IF EXISTS 'instructor'@'%';")
        cursor.execute("DROP USER IF EXISTS 'alumno'@'%';")
        cursor.execute("DROP USER IF EXISTS 'login'@'%';")
        
        # Crear usuarios y asignar privilegios
        cursor.execute("CREATE USER 'administrador'@'%' IDENTIFIED BY 'admin123';")
        cursor.execute("CREATE USER 'instructor'@'%' IDENTIFIED BY 'instructor123';")
        cursor.execute("CREATE USER 'alumno'@'%' IDENTIFIED BY 'alumno123';")
        cursor.execute("CREATE USER 'login'@'%' IDENTIFIED BY 'login123';")
        
        # Asignar privilegios
        cursor.execute("GRANT ALL PRIVILEGES ON *.* TO 'administrador'@'%';")

        cursor.execute("GRANT SELECT ON DeportesUcu.clase TO 'instructor'@'%';")
        cursor.execute("GRANT SELECT ON DeportesUcu.actividades TO 'instructor'@'%';")
        cursor.execute("GRANT SELECT ON DeportesUcu.turnos TO 'instructor'@'%';")
        cursor.execute("GRANT SELECT ON DeportesUcu.instructores TO 'instructor'@'%';")
        cursor.execute("GRANT UPDATE ON DeportesUcu.clase TO 'instructor'@'%';")
        
        cursor.execute("GRANT SELECT ON DeportesUcu.clase TO 'alumno'@'%';")
        cursor.execute("GRANT SELECT ON DeportesUcu.actividades TO 'alumno'@'%';")
        cursor.execute("GRANT SELECT ON DeportesUcu.alumno_clase TO 'alumno'@'%';")
        cursor.execute("GRANT INSERT ON DeportesUcu.alumno_clase TO 'alumno'@'%'")
        cursor.execute("GRANT SELECT ON DeportesUcu.equipamiento TO 'alumno'@'%'")
        cursor.execute("GRANT SELECT ON DeportesUcu.alumnos TO 'alumno'@'%';")
        cursor.execute("GRANT SELECT ON DeportesUcu.turnos TO 'alumno'@'%';")
        cursor.execute("GRANT SELECT ON DeportesUcu.instructores TO 'alumno'@'%';")
        cursor.execute("GRANT SELECT ON DeportesUcu.login TO 'alumno'@'%';")
        cursor.execute("GRANT DELETE ON DeportesUcu.alumno_clase TO 'alumno'@'%';")
        cursor.execute("GRANT UPDATE ON DeportesUcu.login TO 'alumno'@'%';")
        
        cursor.execute("GRANT SELECT ON DeportesUcu.login TO 'login'@'%';")

        print("Usuarios creados y permisos dados con éxito.\n")
    except Exception as e:
            print(e)
def main():
    DB_CONFIG["user"] = "root"
    DB_CONFIG["password"] = "rootpassword"

    try:
        opciones = [
        "Levantar Docker",
        "Crear bd",
        "Insertar elementos base",
        "Permisos y usuarios",
        "Todo"
       ]

        opcion = questionary.select(
            "Elija una opcion",
            choices=opciones
        ).ask()
        
        if opcion == "Levantar Docker":
            levantar_docker()
            return

        connection = connect_to_db()
        if connection:
            cursor = connection.cursor()

            if opcion == "Crear bd":
                crear_base_de_datos(cursor)
                crear_tablas(cursor)
            elif opcion == "Insertar elementos base":
                insertar_usuarios(cursor)
                insertar_actividades(cursor)
                insertar_equipamiento(cursor)
                insertar_instructores(cursor)
                insertar_turnos(cursor)
                insertar_alumnos(cursor)
                insertar_clases(cursor)
                insertar_alumno_clase(cursor)
                insertar_administradores(cursor)
            elif opcion == "Permisos y usuarios":
                crear_usuarios_mysql(cursor)
            elif opcion == "Todo":
                levantar_docker()
                crear_base_de_datos(cursor)
                crear_tablas(cursor)
                crear_usuarios_mysql(cursor)
                insertar_usuarios(cursor)
                insertar_actividades(cursor)
                insertar_equipamiento(cursor)
                insertar_instructores(cursor)
                insertar_turnos(cursor)
                insertar_alumnos(cursor)
                insertar_clases(cursor)
                insertar_alumno_clase(cursor)
                insertar_administradores(cursor)
     
            

            connection.commit()
            cursor.close()
            connection.close()

    except Exception as e:
        print(e)

main()


