from mysql.connector import Error
from db.db_connection import connect_to_db
import questionary
from prettytable import PrettyTable

def menu_actividades():
    opciones = [
        "Ver actividades",
        "Insertar actividad",
        "Modificar actividad",
        "Eliminar actividad",
    ]
    opcion = questionary.select(
        "Elija una opción:",
        choices=opciones
    ).ask()
    if opcion == "Ver actividades":
        obtener_actividades()
    elif opcion == "Insertar actividad":
        insertar_actividad()
    elif opcion == "Modificar actividad":
        modificar_actividad()
    elif opcion == "Eliminar actividad":
        eliminar_actividad()

def obtener_actividades():
    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
            cursor.execute("SELECT * FROM actividades")
            actividades = cursor.fetchall()
            lista_actividades = []
            tabla = PrettyTable()
            tabla.field_names = ["ID", "Descripción", "Costo", "Edad mínima"]
            if actividades:
                for actividad in actividades:
                    id = actividad[0]
                    descripcion = actividad[1]
                    costo = actividad[2]
                    edad_minima = actividad[3]
                    tabla.add_row([id, descripcion, costo, edad_minima])
                    lista_actividades.append(descripcion)
                
                print(tabla)
                return lista_actividades 
        except Error as e:
            print(f"Error al obtener actividades: {e}")
        
        finally:
            cursor.close()
            connection.close()

def obtener_actividad(descripcion):
    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
            cursor.execute("SELECT * FROM actividades WHERE descripcion = %s", (descripcion,))
            actividad = cursor.fetchall()
            if actividad:
                return actividad[0]
            else:
                return None
        except Error as e:
            print(f"Error al obtener actividad: {e}")
        finally:
            cursor.close()
            connection.close()

def insertar_actividad():
    print("CREAR ACTIVIDAD")

    nombre_valido = False

    while not nombre_valido:
        descripcion = questionary.text("Descripción (nombre de la actividad): ").ask().capitalize()
        actividad = obtener_actividad(descripcion)
        if actividad:
            print("Nombre de actividad ya existente. Por favor, ingrese otro nombre.")
        elif actividad == '':
            print("Debe ingresar un nombre")
        else:
            nombre_valido = True
    
    costo = float(questionary.text("Costo de la actividad: ", 
                                   validate=lambda text: text.replace('.', '', 1).isdigit() or "El costo debe ser un número").ask())
    edad_minima = int(questionary.text("Edad mínima de la actividad: ", 
                                       validate=lambda text: text.isdigit() or "La edad debe ser un número").ask())
    
    connection = connect_to_db()
    
    if connection:
        cursor = connection.cursor()
        try:
            cursor.execute(
                """
            INSERT INTO actividades (descripcion, costo, edad_minima)
            VALUES (%s, %s, %s)
            """,
                (
                    descripcion,
                    costo,
                    edad_minima,
                ),
            )
            connection.commit()
            print("Actividad insertada exitosamente.")
            return True
        except Error as e:
            print(f"Error al insertar actividad: {e}")
        finally:
            cursor.close()
            connection.close()

def modificar_actividad():
    print("MODIFICAR ACTIVIDAD")

    actividades = obtener_actividades()
    descripcion = questionary.select("Elija una actividad:",choices=actividades).ask()
    actividad = obtener_actividad(descripcion)

    if actividad:
        id, descripcion_actual, costo_actual, edad_minima_actual = actividad
        nueva_descripcion = questionary.text("Nueva descripción (nombre de la actividad): ", default=descripcion_actual).ask().capitalize()
        nuevo_costo = float(questionary.text("Nuevo costo de la actividad: ", 
                             default=str(costo_actual), 
                             validate=lambda text: text.replace('.', '', 1).isdigit() or "El costo debe ser un número").ask())
        nueva_edad_minima = int(questionary.text("Nueva edad mínima de la actividad: ", 
                                                 default=str(edad_minima_actual), 
                                                 validate=lambda text: text.isdigit() or "La edad debe ser un número").ask())
        
        connection = connect_to_db()
        if connection:
            cursor = connection.cursor()
            try:
                cursor.execute(
                    """
                UPDATE actividades
                SET descripcion = %s, costo = %s, edad_minima = %s
                WHERE id = %s
                """,
                    (
                        nueva_descripcion,
                        nuevo_costo,
                        nueva_edad_minima,
                        id,
                    ),
                )
                connection.commit()
                print("Actividad modificada exitosamente.")
                return True
            except Error as e:
                print(f"Error al modificar actividad: {e}")
            finally:
                cursor.close()
                connection.close()

def eliminar_actividad():
    print("ELIMINAR ACTIVIDAD")

    actividades = obtener_actividades()
    descripcion = questionary.select("Elija una actividad:",choices=actividades).ask()
    actividad = obtener_actividad(descripcion)

    if actividad:
        connection = connect_to_db()
        if connection:
            cursor = connection.cursor()
            try:
                cursor.execute("""
                               SELECT * 
                               FROM clase C 
                               JOIN actividades A ON C.id_actividad = A.id 
                               WHERE A.descripcion = %s
                               """, (descripcion,))
                clases = cursor.fetchall()

                cursor.execute("""
                               SELECT *
                               FROM equipamiento E
                               JOIN actividades A ON E.id_actividad = A.id
                                 WHERE A.descripcion = %s
                                 """, (descripcion,))
                equipamiento = cursor.fetchall()
                
                if clases:
                    print(f"La actividad está relacionada a {len(clases)} clases")
                    opcion = questionary.select("¿Desea eliminar la actividad de todas formas?", 
                                              choices=["Sí", "No"]).ask()
                elif equipamiento:
                    print(f"La actividad está relacionada a {len(equipamiento)} equipamientos")
                    opcion = questionary.select("¿Desea eliminar la actividad de todas formas?", 
                                              choices=["Sí", "No"]).ask()
                else:
                    cursor.execute("""DELETE FROM actividades 
                                   WHERE descripcion = %s""", (descripcion,))
                    connection.commit()

                if clases or equipamiento:
                    if opcion == "Sí":
                        print("Sacando alumnos de las clases...")
                        cursor.execute("""
                                       DELETE AC 
                                       FROM alumno_clase AC 
                                       JOIN clase C ON AC.id_clase = C.id 
                                       JOIN actividades A ON C.id_actividad = A.id 
                                       WHERE A.descripcion = %s
                                       """, (descripcion,))
                        print("Alumnos sacados exitosamente")
                        print("Eliminando clases...")
                        cursor.execute("""
                                       DELETE C 
                                       FROM clase C 
                                       JOIN actividades A ON C.id_actividad = A.id 
                                       WHERE A.descripcion = %s
                                       """, (descripcion,))
                        print("Clases eliminadas exitosamente")
                        print("Eliminando equipamiento de la acitvidad...")
                        cursor.execute("""
                                       DELETE E 
                                       FROM equipamiento E 
                                       JOIN actividades A ON E.id_actividad = A.id 
                                       WHERE A.descripcion = %s
                                       """, (descripcion,))
                        print("Equipamiento eliminado exitosamente")
                        print("Eliminando actividad...")
                        cursor.execute("""
                                       DELETE FROM actividades WHERE descripcion = %s
                                       """, (descripcion,))
                        
                        connection.commit()
                        print("Actividad eliminada exitosamente")


                    if opcion == "No":
                        print("No se puede eliminar la actividad porque tiene clases/equipamiento relacionado.")
                        
            except Error as e:
                print(f"Error al eliminar la actividad: {e}")
            
            finally:
                cursor.close()
                connection.close()
    else:
        print("La actividad no existe.")

def obtener_nombres_actividades_id():
    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
            cursor.execute("SELECT id, descripcion FROM actividades")
            actividades = cursor.fetchall()
            if actividades:
                return {actividad[1]:actividad[0] for actividad in actividades}
            else:
                return None
        except Error as e:
            print(f"Error al obtener actividades: {e}")
        finally:
            cursor.close()
            connection.close()
