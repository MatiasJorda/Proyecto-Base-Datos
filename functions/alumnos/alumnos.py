from mysql.connector import Error
from prettytable import PrettyTable 
import questionary
from db.db_connection import connect_to_db, close_connection
import datetime

def insertar_alumno(
    ci, nombre, apellido, fecha_nacimiento, num_contacto, correo_electronico
):
    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
            cursor.execute(
                """
            INSERT INTO alumnos (ci, nombre, apellido, fecha_nacimiento, num_contacto, correo_electronico)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
                (
                    ci,
                    nombre,
                    apellido,
                    fecha_nacimiento,
                    num_contacto,
                    correo_electronico,
                ),
            )
            connection.commit()
            print("Alumno insertado exitosamente.")
            return True
        except Error as e:
            print(f"Error al insertar alumno: {e}")
        finally:
            cursor.close()
            connection.close()

def eliminar_alumno(correo):
    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
            print("Quitando alumno de las clases...")
            cursor.execute("""
                DELETE AC 
                FROM alumno_clase AC
                JOIN alumnos A ON AC.ci_alumno = A.ci 
                WHERE A.correo_electronico = %s
                """, (correo,))

            print("Alumno quitado de las clases exitosamente")
            print("Eliminando alumno...")

            cursor.execute("""
                DELETE FROM alumnos WHERE correo_electronico = %s
                """, (correo,), )

            cursor.execute("""
                DELETE FROM login WHERE correo = %s
                """, (correo,), )

            connection.commit()

            print("Alumno eliminado exitosamente")

        except Error as e:
            print(f"Error al eliminar alumno: {e}")

        finally:
            cursor.close()
            connection.close()


def modificar_alumno(
    ci, nombre, apellido, fecha_nacimiento, num_contacto, correo_electronico
):
    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
            cursor.execute(
                """
            UPDATE alumnos SET nombre = %s, apellido = %s, fecha_nacimiento = %s, num_contacto = %s, correo_electronico = %s
            WHERE ci = %s
            """,
                (
                    nombre,
                    apellido,
                    fecha_nacimiento,
                    num_contacto,
                    correo_electronico,
                    ci,
                ),
            )
            connection.commit()
            print("Alumno modificado exitosamente.")
        except Error as e:
            print(f"Error al modificar alumno: {e}")
        finally:
            cursor.close()
            connection.close()


def obtener_alumno(correo):
    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
            cursor.execute("""SELECT * FROM alumnos WHERE correo_electronico = %s""",(correo,))
            result = cursor.fetchall()
            if result:
                return result[0]
            else:
                return None
        except Error as e:
            print(f"Error al obtener alumnos: {e}")
        finally:
            cursor.close()
            connection.close()
    else:
        print("Error al conectarse a la base de datos")


def obtener_alumnos():
    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
            cursor.execute("SELECT * FROM alumnos")
            result = cursor.fetchall()
            if result:
                return result
        except Error as e:
            print(f"Error al obtener alumnos: {e}")
        finally:
            cursor.close()
            connection.close()
    else:
        print("Error al conectarse a la base de datos")


def info_clase(nombre_clase):
    nombre_clase = nombre_clase.capitalize()
    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
            cursor.execute("""
                SELECT i.nombre as nombre_profesor,
               i.apellido as apellido_profesor,
               e.descripcion AS equipo_necesario,
               e.costo AS costo_equipamiento,
               a.costo as costo_clase,
               t.hora_inicio AS horario_inicio,
               t.hora_fin AS horario_fin 
               FROM actividades a
               JOIN clase c ON a.id = c.id_actividad
               JOIN instructores i ON c.ci_instructor = i.ci
               JOIN turnos t ON c.id_turno = t.id
               JOIN equipamiento e ON e.id_actividad = a.id WHERE a.descripcion = %s; """,
                        (nombre_clase,),)
            result = cursor.fetchall()

            if result:
                equipamiento = ""
                costo_equipamiento = 0
                costo_clase = 0
                hora_inicio = ""
                hora_fin = ""
                profesor = ""
                for row in result:
                    profesor = row[0] + " " + row[1] 
                    equipamiento += row[2] + " - "
                    costo_equipamiento += row[3]
                    costo_clase = row[4]
                    hora_inicio = str(datetime.timedelta(seconds=row[5].seconds))
                    hora_fin = str(datetime.timedelta(seconds=row[6].seconds))
                            
                necesita_equipamiento = questionary.select(
                    "Necesita equipamiento?:",
                    choices=["SI", "NO"]
                ).ask()

        
                if necesita_equipamiento == "NO":
                    costo_equipamiento = 0
                costo_total = costo_clase + costo_equipamiento
                
                tabla = PrettyTable()
                tabla.field_names = ["Clase", "Profesor", "Equipamiento", "Costo Equipamiento", "Costo Clase", "Hora Inicio", "Hora Fin", "Costo Total"]

                tabla.add_row([nombre_clase, profesor, equipamiento.strip(" - "), costo_equipamiento, costo_clase, hora_inicio, hora_fin, costo_total])
                print(tabla)

        except Error as e:
            print(f"No se encontró información sobre la clase: {e}")
        finally:
            cursor.close()
            close_connection(connection)
    else:
        print("No se pudo establecer la conexión a la base de datos.")


def ver_mis_turnos(correo): #devuelve los turnos en los que estas con clase
    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
            cursor.execute("""SELECT 
                t.hora_inicio AS horario_inicio,
                t.hora_fin AS horario_fin,
                a.descripcion AS nombre_actividad,
                ac.id_clase
                FROM alumno_clase ac
                JOIN clase c ON ac.id_clase = c.id
                JOIN turnos t ON c.id_turno = t.id
                JOIN actividades a ON c.id_actividad = a.id
                JOIN alumnos al ON ac.ci_alumno = al.ci
                WHERE al.correo_electronico = %s;
            """,
                                       (correo,), )
            result = cursor.fetchall()
 
            tabla = PrettyTable()
            tabla.field_names = ["Clase", "Hora Inicio", "Hora Fin"]
            clases_inscriptas=[]
            if result:
                hora_inicio = ""
                hora_fin = ""
                nombre_clase = ""
                for row in result:
                    nombre_clase = row[2]
                    clases_inscriptas.append({"id":row[3],"nombre":row[2]})
                    hora_inicio = str(datetime.timedelta(seconds=row[0].seconds))
                    hora_fin = str(datetime.timedelta(seconds=row[1].seconds))
                    tabla.add_row([nombre_clase,hora_inicio, hora_fin])

                print(tabla)
            else:
                print(tabla)

            return clases_inscriptas
        except Error as e:
            print(f"No se encontró información sobre la clase: {e}")
        finally:
            cursor.close()
            close_connection(connection)
    else:
        print("No se pudo establecer la conexión a la base de datos.")

def anotarse_clase(ci_alumno):
    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
            clases_noinscrito = """SELECT descripcion, id
                                                FROM actividades
                                                WHERE id NOT IN (
                                                SELECT ac.id_clase
                                                FROM alumno_clase ac
                                                WHERE ac.ci_alumno = %s) and id NOT in (SELECT ac.id_clase
                       FROM alumno_clase ac
                       JOIN clase c1 ON ac.id_clase = c1.id
                       JOIN turnos t1 ON c1.id_turno = t1.id
                       WHERE ac.ci_alumno = %s);"""
            cursor.execute(clases_noinscrito, (ci_alumno, ci_alumno))
            result = cursor.fetchall()
            if result:
                lista_opciones=[]
                for i in result:
                    lista_opciones.append(i[0])
                modo = questionary.select("Elija una clase para anotarse:", choices=lista_opciones).ask()
                for i in result:
                    if i[0]==modo:
                        id_clase=i[1]

                # Verificar si el equipamiento corresponde a la actividad de la clase
                consulta_equipamiento = """ 
                    SELECT e.descripcion, e.id, e.costo
                    FROM equipamiento e
                    JOIN actividades a ON a.id=e.id_actividad
                    WHERE a.descripcion= %s;
                    """
                cursor.execute(consulta_equipamiento, (modo,))
                result2 = cursor.fetchall()
                lista_opciones2 = ["Ninguno"]
                for i in result2:
                    lista_opciones2.append(i[0])
                modo2 = questionary.select("Elija el equipamiento con el que se quiere anotar", choices=lista_opciones2).ask()
                for i in result2:
                    if i[0]==modo2:
                        id_equipamiento=i[1]
                if modo2 == "Ninguno":
                    id_equipamiento = None

                anotar = """
                INSERT INTO alumno_clase (id_clase, ci_alumno, id_equipamiento)
                VALUES (%s, %s, %s)
                """
                cursor.execute(anotar, (id_clase, ci_alumno, id_equipamiento))
                connection.commit()
                print("Alumno inscrito correctamente en la clase.")
            else:
                print(f"No hay clases disponbiles")
        except Error as e:
            print(f"Error al intentar inscribir al alumno en la clase: {e}")

        finally:
            cursor.close()
            close_connection(connection)
    else:
        print("No se pudo establecer la conexión a la base de datos.")


def darse_de_baja(ci_alumno,correo):
    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
                cursos = ver_mis_turnos(correo)
                nombre_cursos=[]
                for curso in cursos:
                    nombre_cursos.append(curso["nombre"])
                clase = questionary.select("Elija una clase para dar de baja:", choices=nombre_cursos).ask()
                for curso in cursos:
                    if clase==curso["nombre"]:
                        id_clase=curso["id"]

                borrar_de_clase = """DELETE AC 
                FROM alumno_clase AC
                WHERE ci_alumno = %s and id_clase =%s
                                    """
                cursor.execute(borrar_de_clase, (ci_alumno, id_clase))
                connection.commit()

                print(f"Se borró exitosamente de la clase {clase}")

        except Error as e:
            print(f"Error al intentar borrar al alumno en la clase: {e}")

        finally:
            cursor.close()
            close_connection(connection)
    else:
        print("No se pudo establecer la conexión a la base de datos.")
