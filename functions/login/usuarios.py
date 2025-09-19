from mysql.connector import Error
from prettytable import PrettyTable
import questionary
from db.db_connection import connect_to_db, close_connection
import bcrypt
from functions.alumnos.alumnos import insertar_alumno, eliminar_alumno, obtener_alumno, modificar_alumno
from functions.instructores.instructores import insertar_instructor, eliminar_instructor, obtener_instructor, modificar_instructor
from functions.administradores.administradores import insertar_administrador, obtener_administrador, dar_de_baja_a_alumno
from datetime import datetime
from functions.validaciones.validaciones import es_cedula_valida, es_nombre_apellido_valido, es_correo_valido, es_contraseña_valida, es_telefono_valido

def menu_usuarios():
    opciones = [
        "Lista usuarios",
        "Nuevo usuario",
        "Dar de baja a alumno de una clase",
        "Modificar usuario",
        "Eliminar usuario"
    ]
    
    opcion = questionary.select(
        "Elija una opción:",
        choices=opciones
    ).ask()

    if opcion == "Lista usuarios":
        obtener_usuarios()
    elif opcion == "Dar de baja a alumno de una clase":
        dar_de_baja_a_alumno()
    elif opcion == "Nuevo usuario":
        crear_nuevo_usuario()
    elif opcion == "Modificar usuario":
        modificar_usuario()
    elif opcion == "Eliminar usuario":
        eliminar_usuario()  


def login(correo,password):
    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
            query = """
                SELECT * FROM login WHERE correo = %s
                """
            cursor.execute(
                query,
                (correo,),
            )
            # Leer todos los resultados
            result = cursor.fetchone()
            if result:
                hash_pass = result[1]

                if bcrypt.checkpw(password.encode('utf-8'), hash_pass.encode('utf-8')):
                    return {"status":True,"usuario":result}
                else:
                    return {"status":False,"usuario":None}

            return {"status":False,"usuario":None}
        except Error as e:
            print(f"Error al loguearse: {e}")
            return {"status":False,"usuario":None}
        finally:
            cursor.close()
            close_connection(connection)
    else:
        print("No se pudo establecer la conexión a la base de datos.")
        return {"status":False,"usuario":None}

def registrarse(correo, password,rol):
    connection = connect_to_db()
    if connection:

        cursor = connection.cursor()
        try:
            hash_pass = bcrypt.hashpw(password.encode('utf-8'),bcrypt.gensalt())
            cursor.execute(
                """
                INSERT INTO login (correo, contraseña, rol) VALUES (%s, %s, %s)
                """,
                (correo, hash_pass, rol),
            )
            connection.commit()
            print("Registro exitoso")
        except Error as e:
            print(f"Error al registrarse: {e}")
        finally:
            cursor.close()
            close_connection(connection)
    else:
        print("No se pudo establecer la conexión a la base de datos.")

def cambiar_contrasena(correo):
    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
            password = questionary.text("Ingrese su nueva contrasena").ask()
            hash_pass = bcrypt.hashpw(password.encode('utf-8'),bcrypt.gensalt())
            cursor.execute(
                """
                UPDATE login SET contraseña = %s WHERE correo = %s 
                """,
                (hash_pass, correo, ),
            )
            connection.commit()
            print("contrasena cambiada exitoso")
            return True
        except Error as e:
            print(f"Error al cambiar contrasena: {e}")
        finally:
            cursor.close()
            close_connection(connection)
    else:
        print("No se pudo establecer la conexión a la base de datos.")

def crear_nuevo_usuario():
    print("CREADOR DE USUARIOS")

    rol = questionary.select(
       "Seleccione el rol del usuario:",
        choices=["administrador", "alumno", "instructor"]
    ).ask()

    while True:
        print("Correo debe ser del formato { usuario@ucu.edu.uy }")
        correo = questionary.text("Correo electrónico:").ask()

        if obtener_usuario(correo):
            print(f"{correo} ya está en uso.")
        elif es_correo_valido(correo):
            break

    while True:
        print("Cedula debe ser valida")
        ci = questionary.text("CI:").ask()
        if es_cedula_valida(ci):
            break

    while True:
        print("Letras entre 3 y 100 caracteres")
        nombre = questionary.text("Nombre:").ask()
        if es_nombre_apellido_valido(nombre):
            break

    while True:
        print("Letras entre 3 y 100 caracteres")
        apellido = questionary.text("Apellido:").ask()
        if es_nombre_apellido_valido(apellido):
            break


    if rol == "alumno":
        while True:
            fecha_input = questionary.text("Fecha de nacimiento (YYYY-MM-DD):").ask()
            if not fecha_input:
                print("La fecha de nacimiento no puede estar vacía.")
            else:
                try:
                    fecha_nacimiento = datetime.strptime(fecha_input, "%Y-%m-%d").strftime("%Y-%m-%d")
                    break
                except ValueError:
                    print("Formato de fecha incorrecto. Inténtelo de nuevo en el formato YYYY-MM-DD.")

        while True:
            print("Numero de contacto debe arrancar con 09 y debe tener 9 digitos")
            num_contacto = questionary.text("Número de contacto:").ask()
            if es_telefono_valido(num_contacto):
                break

        alumno = insertar_alumno(ci, nombre, apellido, fecha_nacimiento, num_contacto, correo)
        if alumno:
            while True:
                print("Minimo 3 caracteres")
                password = questionary.text("Contraseña:").ask()

                if es_contraseña_valida(password):
                    break
            registrarse(correo, password, rol)

    elif rol == "administrador":
        admin = insertar_administrador(ci, nombre, apellido, correo)
        if admin:
            while True:
                print("Minimo 3 caracteres")
                password = questionary.text("Contraseña:").ask()
                
                if es_contraseña_valida(password):
                    break
            registrarse(correo, password, rol)

    elif rol == "instructor":
        instructor = insertar_instructor(ci, nombre, apellido, correo)
        if instructor:
            while True:
                print("Minimo 3 caracteres")
                password = questionary.text("Contraseña:").ask()

                if es_contraseña_valida(password):
                    break
            registrarse(correo, password, rol)

    print(f"\nUsuario {nombre} {apellido} creado exitosamente.\n")


def modificar_usuario():
    print("MODIFICAR USUARIOS")

    correo = questionary.text("Correo electronico:").ask()
    usuario = obtener_usuario(correo)

    if usuario:
        rol = usuario[2]

        if rol == "alumno":
            alumno = obtener_alumno(correo)
            ci, nombre_actual, apellido_actual, fecha_nacimiento_actual, num_contacto_actual, correo_electronico_actual = alumno
             

            while True:
                nuevo_nombre = questionary.text(f"Nombre (Actual: {nombre_actual}):").ask()
                if not nuevo_nombre:
                    nuevo_nombre = nombre_actual
                    break
                if es_nombre_apellido_valido(nuevo_nombre):
                    break
            
            while True:
                nuevo_apellido = questionary.text(f"Apellido (Actual: {apellido_actual}):").ask()
                if not nuevo_apellido:
                    nuevo_apellido = apellido_actual
                    break
                if es_nombre_apellido_valido(nuevo_apellido):
                    break

            while True:
                fecha_input = questionary.text(f"Fecha de Nacimiento (Actual: {fecha_nacimiento_actual}, formato: YYYY-MM-DD):").ask()
                if not fecha_input:
                    nueva_fecha_nacimiento = fecha_nacimiento_actual
                    break
                try:
                    nueva_fecha_nacimiento = datetime.strptime(fecha_input, "%Y-%m-%d").strftime("%Y-%m-%d")
                    break
                except ValueError:
                    print("Formato de fecha incorrecto. Inténtelo de nuevo.")
            
            while True:
                num_input = questionary.text(f"Número de Contacto (Actual: {num_contacto_actual}):").ask()
                if not num_input:
                    nuevo_num_contacto = num_contacto_actual
                    break

                if es_telefono_valido(num_input):
                    nuevo_num_contacto = num_input
                    break
                
            while True:
                nuevo_correo_electronico = questionary.text(f"Correo Electronico (Actual: {correo_electronico_actual}):").ask()
                if not nuevo_correo_electronico:
                    nuevo_correo_electronico = correo_electronico_actual
                    break
                if es_correo_valido(nuevo_correo_electronico):
                    break

            modificar_alumno(ci ,nuevo_nombre, nuevo_apellido, nueva_fecha_nacimiento, nuevo_num_contacto, nuevo_correo_electronico)
            print("Alumno modificado exitosamente.")

        elif rol == "instructor":
            instructor = obtener_instructor(correo)
            ci, nombre_actual, apellido_actual, correo_electronico_actual = instructor

            while True:
                nuevo_nombre = questionary.text(f"Nombre (Actual: {nombre_actual}):").ask()
                if not nuevo_nombre:
                    nuevo_nombre = nombre_actual
                    break
                if es_nombre_apellido_valido(nuevo_nombre):
                    break
            
            while True:
                nuevo_apellido = questionary.text(f"Apellido (Actual: {apellido_actual}):").ask()
                if not nuevo_apellido:
                    nuevo_apellido = apellido_actual
                    break
                if es_nombre_apellido_valido(nuevo_apellido):
                    break


            while True:
                nuevo_correo_electronico = questionary.text(f"Correo Electronico (Actual: {correo_electronico_actual}):").ask()
                if not nuevo_correo_electronico:
                    nuevo_correo_electronico = correo_electronico_actual
                    break
                if es_correo_valido(nuevo_correo_electronico):
                    break
            
            modificar_instructor(ci, nuevo_nombre, nuevo_apellido, nuevo_correo_electronico)
            print("Instructor modificado exitosamente.")


        if rol == "administrador":
            print("No se puede modificar un administrador")
        
        connection = connect_to_db()
        if connection:
            cursor = connection.cursor()
            try:
                cursor.execute(
                    """
                    UPDATE login SET correo = %s WHERE correo = %s 
                    """,
                    (nuevo_correo_electronico, correo_electronico_actual),
                )
                connection.commit()
            except Error as e:
                print(f"Error al modificar: {e}")
            finally:
                cursor.close()
                close_connection(connection)
        else:
            print("No se pudo establecer la conexión a la base de datos.")

               
def eliminar_usuario():
   
    print("ELIMINAR USUARIOS")
    correo = questionary.text("Correo electronico:").ask()
    usuario = obtener_usuario(correo)
    
    if usuario:
        match usuario[2]:
            case "alumno":
                eliminar_alumno(correo) 
            case "instructor":
                eliminar_instructor(correo) 
            case "administrador":
                print("No se puede eliminar un administrador")

  
def obtener_usuarios():
    connection = connect_to_db()

    if connection:
        cursor = connection.cursor()

        try:
            query = """
                SELECT
                    l.rol,
                    a.ci,
                    a.nombre,
                    a.apellido,
                    a.correo_electronico
                FROM
                    login l
                JOIN
                    administradores a ON l.correo = a.correo_electronico
                WHERE
                    l.rol = 'administrador'

                UNION ALL

                SELECT
                    l.rol,
                    i.ci,
                    i.nombre,
                    i.apellido,
                    i.correo_electronico
                FROM
                    login l
                JOIN
                    instructores i ON l.correo = i.correo_electronico
                WHERE
                    l.rol = 'instructor'

                UNION ALL   

                SELECT
                    l.rol,
                    al.ci,
                    al.nombre,
                    al.apellido,
                    al.correo_electronico
                FROM
                    login l
                JOIN
                    alumnos al ON l.correo = al.correo_electronico
                WHERE
                    l.rol = 'alumno';
            """

            cursor.execute(query)

            result = cursor.fetchall()
                
            tabla = PrettyTable()
            tabla.field_names = ["Rol", "CI", "Nombre", "Apellido", "Correo Electrónico"]
            
            if result:
                for row in result:
                    rol = row[0]
                    ci = row[1]
                    nombre = row[2]
                    apellido = row[3]
                    correo_electronico = row[4]

                    tabla.add_row([rol, ci, nombre, apellido, correo_electronico])
                
            print(tabla)    
            print("")
        except Error as e:
            print(f"Error al obtener los usuarios: {e}")
        finally:
            cursor.close()
            close_connection(connection)
    else:
        print("No se pudo establecer la conexión a la base de datos.")
        return None

def obtener_usuario(correo):
    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
            query = """
                SELECT * FROM login WHERE correo = %s
                """
            cursor.execute(
                query,
                (correo,),
            )

            result = cursor.fetchone()

            return result

        except Error as e:
            print(f"Error al obtener usuario: {e}")
        finally:
            cursor.close()
            close_connection(connection)
    else:
        print("No se pudo establecer la conexión a la base de datos.")
        return None

def obtener_ci(correo):
    connection = connect_to_db()

    if not correo:
        return False
    if connection:
        cursor = connection.cursor()
        try:
            query = """ SELECT ci FROM alumnos WHERE correo_electronico = %s """
            cursor.execute(
                query,
                (correo,),
            )
            result = cursor.fetchone()[0]
            return result
        except Error as e:
            print(f"Error al obtener usuario: {e}")
        finally:
            cursor.close()
            close_connection(connection)
