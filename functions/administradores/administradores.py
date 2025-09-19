from mysql.connector import Error
from prettytable import PrettyTable
import questionary
from db.db_connection import connect_to_db
from functions.alumnos.alumnos import obtener_alumnos, darse_de_baja


def obtener_administrador(correo):
    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
            cursor.execute("""SELECT * FROM administradores WHERE correo_electronico = %s""",(correo,))
            result = cursor.fetchall()
            if result:
                return result[0]
            else:
                return None
        except Error as e:
            print(f"Error al obtener administrador: {e}")
        finally:
            cursor.close()
            connection.close()
    else:
        print("lkajsdklasd")



def insertar_administrador(
    ci, nombre, apellido, correo_electronico
):
    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
            cursor.execute(
                """
            INSERT INTO administradores (ci, nombre, apellido, correo_electronico)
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
            print("Administrador insertado exitosamente.")
            return True
        except Error as e:
            print(f"Error al insertar administrador: {e}")
        finally:
            cursor.close()
            connection.close()

def ver_reportes():
    modo = questionary.select(
        "Elija una opcion:",
        choices=[
            "Actividades con mas ingresos",
            "Actividades con mas alumnos",
            "Turnos con mas clases dictadas"
        ]
    ).ask()

    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
            if modo == "Actividades con mas ingresos":
                cursor.execute("""
                SELECT 
                    a.descripcion AS actividad, 
                    SUM(a.costo + IFNULL(e.costo, 0)) AS ingresos_totales
                FROM 
                    actividades a
                LEFT JOIN 
                    equipamiento e ON a.id = e.id_actividad
                LEFT JOIN 
                    alumno_clase ac ON a.id = ac.id_clase
                GROUP BY 
                    a.descripcion
                ORDER BY 
                    ingresos_totales DESC
                LIMIT 5;
                """)
                resultados = cursor.fetchall()
                tabla = PrettyTable()
                tabla.field_names = ["Actividad", "Ingresos Totales"]
                for row in resultados:
                    tabla.add_row([row[0], f"${row[1]:.2f}"])
                print("Actividades con más ingresos:")
                print(tabla)

            elif modo == "Actividades con mas alumnos":
                cursor.execute("""
                SELECT 
                    a.descripcion AS actividad, 
                    COUNT(ac.ci_alumno) AS total_alumnos
                FROM 
                    actividades a
                LEFT JOIN 
                    clase c ON a.id = c.id_actividad
                LEFT JOIN 
                    alumno_clase ac ON c.id = ac.id_clase
                GROUP BY 
                    a.descripcion
                ORDER BY 
                    total_alumnos DESC
                LIMIT 5;
                """)
                resultados = cursor.fetchall()
                tabla = PrettyTable()
                tabla.field_names = ["Actividad", "Total Alumnos"]
                for row in resultados:
                    tabla.add_row([row[0], row[1]])
                print("Actividades con más alumnos:")
                print(tabla)

            elif modo == "Turnos con mas clases dictadas":
                cursor.execute("""
                SELECT 
                    t.descripcion AS turno, 
                    COUNT(c.id) AS total_clases
                FROM 
                    turnos t
                LEFT JOIN 
                    clase c ON t.id = c.id_turno
                WHERE 
                    c.dictada = 1
                GROUP BY 
                    t.descripcion
                ORDER BY 
                    total_clases DESC
                LIMIT 5;
                """)
                resultados = cursor.fetchall()
                tabla = PrettyTable()
                tabla.field_names = ["Turno", "Total Clases Dictadas"]
                for row in resultados:
                    tabla.add_row([row[0], row[1]])
                print("Turnos con más clases dictadas:")
                print(tabla)

        except Exception as e:
            print(f"Error al generar el reporte: {e}")
        finally:
            cursor.close()
            connection.close()

def dar_de_baja_a_alumno():
    print("DAR DE BAJA A ALUMNO")
    alumnos = obtener_alumnos()

    correos = [alumno[5] for alumno in alumnos]
    
    correo = questionary.select("Elija a que alumno desea dar de baja de una clase:", choices=correos).ask()
    
    for alumno in alumnos:
        if correo == alumno[5]:
            cedula = alumno[0]
    
    darse_de_baja(cedula,correo)

