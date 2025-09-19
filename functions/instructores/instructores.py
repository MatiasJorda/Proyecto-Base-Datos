from mysql.connector import Error
import questionary
from prettytable import PrettyTable
import datetime
from db.db_connection import connect_to_db, close_connection
from db.db_connection import connect_to_db


def insertar_instructor(
    ci, nombre, apellido, correo_electronico
):
    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
            cursor.execute(
                """
            INSERT INTO instructores (ci, nombre, apellido, correo_electronico)
            VALUES (%s, %s, %s, %s)
            """,
                (
                    ci,
                    nombre,
                    apellido,
                    correo_electronico,
                ),
            )
            connection.commit()
            print("Instructor insertado exitosamente.")
            return True
        except Error as e:
            print(f"Error al insertar instructor: {e}")
        finally:
            cursor.close()
            connection.close()

def instructor_ver_clases(correo):
    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
            cursor.execute("""
                           SELECT A.descripcion as Actividad,
                           T.descripcion as Turno,
                           T.hora_inicio as 'Hora inicio',
                           T.hora_fin as 'Hora fin',
                           C.dictada as '¿Dictada?'
                           FROM clase C
                           JOIN actividades A ON C.id_actividad = A.id
                           JOIN turnos T ON C.id_turno = T.id
                           JOIN instructores I ON C.ci_instructor = I.ci
                           WHERE I.correo_electronico = %s;
                           """, (correo,))
            tabla = PrettyTable()
            tabla.field_names = ["Actividad", "Turno", "Hora inicio", "Hora fin", "Dictada?"]
            
            result = cursor.fetchall()
            if result:
                for row in result:
                    nombre_actividad = row[0]
                    nombre_turno = row[1]
                    hora_inicio = str(datetime.timedelta(seconds=row[2].seconds))
                    hora_fin = str(datetime.timedelta(seconds=row[3].seconds))
                    if row[4] == 1:
                        dictada = "Afirmativo"
                    else:
                        dictada = "Negativo"
                        
                    tabla.add_row([nombre_actividad,nombre_turno,hora_inicio,hora_fin,dictada])

                print(tabla)
            else:
                print(f"No tiene clases")
        except Error as e:
            print(f"No se encontró información sobre la clase: {e}")
        finally:
            cursor.close()
            close_connection(connection)
    else:
        print("No se pudo establecer la conexión a la base de datos.")

def eliminar_instructor(correo):
    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
            cursor.execute("""
                            SELECT * 
                            FROM clase C
                            JOIN instructores I ON C.ci_instructor = I.ci
                            WHERE I.correo_electronico = %s;
                            """, (correo,))

            result = cursor.fetchall()

            if result:
                print(f"El instructor está en {len(result)} clase/s.")
                opcion = questionary.select("¿Desea eliminar todas sus clases?",
                                            choices=["Sí", "No"]).ask()
                if opcion == "Sí":

                    print("Sacando alumnos de las clases...")

                    cursor.execute("""
                        DELETE AC 
                        FROM alumno_clase AC
                        JOIN clase C ON AC.id_clase = C.id
                        JOIN instructores I ON C.ci_instructor = I.ci
                        WHERE I.correo_electronico = %s;
                        """, (correo,))

                    print("Alumnos sacados exitosamente")
                    print("Eliminando clases...")

                    cursor.execute("""
                        DELETE C
                        FROM clase C
                        JOIN instructores I ON C.ci_instructor = I.ci
                        WHERE I.correo_electronico = %s;
                        """, (correo,), )

                    print("Clases eliminadas exitosamente")
                    print("Eliminando instructor...")

                    cursor.execute("""
                        DELETE FROM instructores WHERE correo_electronico = %s
                        """, (correo,), )

                    cursor.execute("""
                        DELETE FROM login WHERE correo = %s
                        """, (correo,), )

                    connection.commit()

                    print("Instructor eliminado exitosamente")

                elif opcion == "No":
                    print("No se puede eliminar al instructor si tinene clases asignadas")
                    return

        except Error as e:
            print(f"Error al eliminar instructor: {e}")
        finally:
            cursor.close()
            connection.close()


def obtener_instructor(correo):
    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
            cursor.execute("""SELECT * FROM instructores WHERE correo_electronico = %s""",(correo,))
            result = cursor.fetchall()
            if result:
                return result[0]
            else:
                return None
        except Error as e:
            print(f"Error al obtener instructor: {e}")
        finally:
            cursor.close()
            connection.close()
    else:
        print("lkajsdklasd")




def verificar_disponibilidad_instructor(ci_instructor, id_turno):
    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
            query = """
                SELECT COUNT(*) FROM clase
                WHERE ci_instructor = %s AND id_turno = %s
            """
            cursor.execute(query, (ci_instructor, id_turno))
            resultado = cursor.fetchone()[0]
            return resultado
        except Error as e:
            print(f"Error al verificar disponibilidad del instructor: {e}")
            return None
        finally:
            cursor.close()
            close_connection(connection)
    else:
        print("No se pudo establecer la conexión a la base de datos.")
        return None

def modificar_instructor(
    ci, nombre, apellido, correo_electronico
):
    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
            cursor.execute(
                """
            UPDATE instructores
            SET nombre = %s, apellido = %s, correo_electronico = %s
            WHERE ci = %s
            """,
                (
                    nombre,
                    apellido,
                    correo_electronico,
                    ci,
                ),
            )
            connection.commit()
            print("Instructor modificado exitosamente.")
            return True
        except Error as e:
            print(f"Error al modificar instructor: {e}")
        finally:
            cursor.close()
            connection.close()

def obtener_nombres_instructor_id():
    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
            cursor.execute("SELECT ci, CONCAT(nombre, ' ', apellido) FROM instructores")
            instructores = cursor.fetchall()
            if instructores:
                return {instructor[1]: instructor[0] for instructor in instructores}
            else:
                return None
        except Error as e:
            print(f"Error al obtener nombres de instructores: {e}")
            return None
        finally:
            cursor.close()
            close_connection(connection)
    else:
        print("No se pudo establecer la conexión a la base de datos.")
        return None
    
def dictar_clases(correo):
    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
            print("Clases no dictadas")
            cursor.execute("""
                           SELECT C.id,
                           A.descripcion as Actividad,
                           T.descripcion as Turno,
                           T.hora_inicio as 'Hora inicio',
                           T.hora_fin as 'Hora fin'
                           FROM clase C
                           JOIN actividades A ON C.id_actividad = A.id
                           JOIN turnos T ON C.id_turno = T.id
                           JOIN instructores I ON C.ci_instructor = I.ci
                           WHERE I.correo_electronico = %s AND C.dictada = 0;
                           """, (correo,))
            tabla = PrettyTable()
            tabla.field_names = ["ID", "Actividad", "Turno", "Hora inicio", "Hora fin"]
            result = cursor.fetchall()
            ids = []
            
            if result:
                for row in result:
                    ids.append(str(row[0]))
                    id = row[0]
                    nombre_actividad = row[1]
                    nombre_turno = row[2]
                    hora_inicio = str(datetime.timedelta(seconds=row[3].seconds))
                    hora_fin = str(datetime.timedelta(seconds=row[4].seconds))
                        
                    tabla.add_row([id,nombre_actividad,nombre_turno,hora_inicio,hora_fin])

                print(tabla)

                dictar = questionary.select("¿Qué clase deasea dictar?", choices=ids).ask()

                cursor.execute("""
                                 UPDATE clase
                                 SET dictada = 1
                                 WHERE id = %s;
                                 """, (dictar,))
                
                connection.commit()
                                            
            else:
                print(f"No tiene clases para dictar")
        except Error as e:
            print(f"No se encontró información sobre la clase: {e}")
        finally:
            cursor.close()
            close_connection(connection)
    else:
        print("No se pudo establecer la conexión a la base de datos.")
