import datetime
from mysql.connector import Error
from db.db_connection import connect_to_db, close_connection
import questionary
from prettytable import PrettyTable

def menu_turnos():
    opciones = [
        "Ver turnos",
        "Insertar turno",
        "Modificar turno",
        "Eliminar turno",
    ]
    opcion = questionary.select(
        "Elija una opción:",
        choices=opciones
    ).ask()
    if opcion == "Ver turnos":
        obtener_turnos()
    elif opcion == "Insertar turno":
        insertar_turno()
    elif opcion == "Modificar turno":
        modificar_turno()
    elif opcion == "Eliminar turno":
        eliminar_turno()

def obtener_turno(descripcion):
    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
            cursor.execute("SELECT * FROM turnos WHERE descripcion = %s", (descripcion,))
            turno = cursor.fetchall()
            if turno:
                return turno[0]
            else:
                return None
        except Error as e:
            print(f"Error al obtener turno: {e}")
            return None
        finally:
            cursor.close()
            connection.close()
    

def obtener_turnos():
    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
            cursor.execute("SELECT * FROM turnos")
            turnos = cursor.fetchall()
            tabla = PrettyTable()
            lista_turnos = []
            tabla.field_names = ["ID", "Descripcion", "Hora inicio", "Hora fin"]
            if turnos:
                for turno in turnos:
                    id = turno[0]
                    descripcion = turno[1]
                    hora_inicio = turno[2]
                    hora_fin = turno[3]
                    tabla.add_row([id, descripcion, hora_inicio, hora_fin])
                    lista_turnos.append(turno)
                
                print(tabla)
                return lista_turnos
        except Error as e:
            print(f"Error al obtener turnos: {e}")
        
        finally:
            cursor.close()
            connection.close()

def insertar_turno():
    print("CREAR TURNO")
    descripcion_valida = False
    
    turnos = obtener_turnos()

    while not descripcion_valida:
        descripcion = questionary.text("Descripción (nombre del turno): ").ask().capitalize()
        actividad = obtener_turno(descripcion)
        if actividad:
            print("Nombre del turno ya existente. Por favor, ingrese otro nombre.")
        else:
            descripcion_valida = True
    
    hora_inicio_validada = False
    while not hora_inicio_validada:
        hora_inicio = questionary.text("Hora de inicio (HH:MM): ").ask()
        try:
            hora_inicio_ = datetime.datetime.strptime(hora_inicio, "%H:%M")

            hora_inicio_validada = True

        except ValueError:
            print("Formato de hora incorrecto. Intente nuevamente.")
    
    hora_fin_validada = False
    while not hora_fin_validada:
        hora_fin = questionary.text("Hora de fin (HH:MM): ").ask()
        try:
            hora_fin_ = datetime.datetime.strptime(hora_fin, "%H:%M")

            if hora_fin_ <= hora_inicio_:
                print("La hora de fin debe ser posterior a la hora de inicio. Intente nuevamente.")
            else:
                hora_fin_validada = True
                
        except ValueError:
            print("Formato de hora incorrecto. Intente nuevamente.")
    connection = connect_to_db()
    
    if connection:
        cursor = connection.cursor()
        try:
            cursor.execute("INSERT INTO turnos (descripcion, hora_inicio, hora_fin) VALUES (%s, %s, %s)", 
                           (descripcion, hora_inicio, hora_fin))
            connection.commit()
            print("Turno creado con éxito.")
        except Error as e:
            print(f"Error al insertar turno: {e}")
        finally:
            cursor.close()
            connection.close()


def modificar_turno():
    print("MODIFICAR TURNO")
    
    descripciones = []
    turnos = obtener_turnos()
    for turno in turnos:
        descripciones.append(turno[1])

    descripcion = questionary.select("Elija el turno a modificar:", choices=descripciones).ask()
    turno = obtener_turno(descripcion)

    if turno:
        id_actual, descripcion_actual, hora_inicio_actual, hora_fin_actual = turno
        validacion = validar_hora(descripcion)

        if validacion:
            nueva_descripcion = questionary.text("Nueva descripción: ", default=descripcion_actual).ask().capitalize()
            
            hora_inicio_validada = False
            while not hora_inicio_validada:
                nueva_hora_inicio = questionary.text("Hora de inicio (HH:MM): ", default=str(hora_inicio_actual)[:-3]).ask()
                try:
                    datetime.datetime.strptime(nueva_hora_inicio, "%H:%M")
                    hora_inicio_validada = True
                except ValueError:
                    print("Formato de hora incorrecto. Intente nuevamente.")
            
            hora_fin_validada = False
            while not hora_fin_validada:
                nueva_hora_fin = questionary.text("Hora de fin (HH:MM): ", default=str(hora_fin_actual)[:-3]).ask()
                try:
                    datetime.datetime.strptime(nueva_hora_fin, "%H:%M")
                    hora_fin_validada = True
                except ValueError:
                    print("Formato de hora incorrecto. Intente nuevamente.")

            connection = connect_to_db()
            if connection:
                cursor = connection.cursor()
                try:
                    cursor.execute("""
                        UPDATE turnos 
                        SET descripcion = %s, hora_inicio = %s, hora_fin = %s
                        WHERE id = %s
                    """, (nueva_descripcion, nueva_hora_inicio, nueva_hora_fin, id_actual))
                    connection.commit()
                    print("Turno modificado con éxito.")
                except Error as e:
                    print(f"Error al modificar el turno: {e}")
                finally:
                    cursor.close()
                    connection.close()
        else:
            print("No se puede modificar el turno en este momento")

def eliminar_turno():

    descripciones = []
    turnos = obtener_turnos()
    for turno in turnos:
        descripciones.append(turno[1])

    descripcion = questionary.select("Elija el turno a modificar:", choices=descripciones).ask()

    validacion = validar_hora(descripcion)

    if validacion:
        connection = connect_to_db()
        if connection:
            cursor = connection.cursor()
            try:
                cursor.execute("""
                    SELECT *
                    FROM clase C
                    JOIN turnos T ON C.id_turno = T.id
                    WHERE T.descripcion = %s""", (descripcion,))
                clases = cursor.fetchall()
                
                if clases:
                    print(f"El turno está relacionado a {len(clases)} clases")
                    opcion = questionary.select("¿Desea eliminar el turno de todas formas?", 
                                              choices=["Sí", "No"]).ask()
                    
                    if opcion == "Sí":
                        print("Sacando a alumnos de las clases...")
                        cursor.execute("""
                            DELETE AC
                            FROM alumno_clase AC
                            JOIN clase C ON AC.id_clase = C.id
                            JOIN turnos T ON C.id_turno = T.id
                            WHERE T.descripcion = %s""", (descripcion,))
                        print("Alumnos sacados de las clases")
                        print("Eliminando clases...")
                        cursor.execute("""
                            DELETE C
                            FROM clase C
                            JOIN turnos T ON C.id_turno = T.id
                            WHERE T.descripcion = %s""", (descripcion,))
                        print("Clases eliminadas")
                        print("Eliminando turno...")
                        cursor.execute("DELETE FROM turnos WHERE descripcion = %s", (descripcion,))
                        print("Turno eliminado")
                    
                    if opcion == "No":
                        print("No se puede eliminar el turno ya que tiene clases asociadas")
                else:
                    cursor.execute("DELETE FROM turnos WHERE descripcion = %s", (descripcion,))
                    print("Turno eliminado con éxito.")

                connection.commit()
            
            except Error as e:
                print(f"Error al eliminar el turno: {e}")
            finally:
                cursor.close()
                connection.close()
    else:
        print("No se puede eliminar el turno en este momento.")

    print("Eliminar turno")

def validar_hora(turno):
    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
            cursor.execute("""
                SELECT hora_inicio, hora_fin 
                FROM turnos 
                WHERE descripcion = %s
            """, (turno,))
            result = cursor.fetchone()

            if not result:
                print(f"No se encontró el turno {turno}.")
                return False

            a = result[0]
            b = result[1]
            
            hora_actual = datetime.datetime.now().time()
            hora_actual_timedelta = datetime.timedelta(hours=hora_actual.hour, minutes=hora_actual.minute, 
                                                       seconds=hora_actual.second)


            if a <= hora_actual_timedelta <= b:
                return False
            else:
                return True

        except Error as e:
            print(f"Error al validar la hora actual: {e}")
            return False
        finally:
            cursor.close()
            connection.close()
    else:
        print("Error al conectar con la base de datos.")
        return False

def obtener_nombres_turnos_id():
    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
            cursor.execute("SELECT descripcion, id FROM turnos")
            turnos = cursor.fetchall()
            if turnos:
                return {descripcion: id for descripcion, id in turnos}
            else:
                return None
        except Error as e:
            print(f"Error al obtener turnos: {e}")
            return None
        finally:
            cursor.close()
            connection.close()
