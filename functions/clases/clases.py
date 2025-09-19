from mysql.connector import Error
from db.db_connection import connect_to_db
import questionary
from prettytable import PrettyTable
from functions.turnos.turnos import obtener_nombres_turnos_id, validar_hora
from functions.actividades.actividades import obtener_nombres_actividades_id
from functions.instructores.instructores import obtener_nombres_instructor_id, verificar_disponibilidad_instructor


def menu_clases():
    opciones = [
        "Ver clases",
        "Insertar clase",
        "Modificar clase",
        "Eliminar clase",
    ]
    opcion = questionary.select(
        "Elija una opción:",
        choices = opciones
    ).ask()
    if opcion == "Ver clases":
        obtener_clases()
    elif opcion == "Insertar clase":
        insertar_clase()
    elif opcion == "Modificar clase":
        modificar_clase()
    elif opcion == "Eliminar clase":
        eliminar_clase()

def obtener_clase(id):
    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
            cursor.execute("SELECT * FROM clase WHERE id = %s", (id,))
            clase = cursor.fetchall()
            if clase:
                return clase[0]
            else:
                return None
        except Error as e:
            print(f"Error al obtener clase: {e}")
            return None
        finally:
            cursor.close()
            connection.close()

def verificar_clase(id_actividad, id_turno):
    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
            cursor.execute("SELECT * FROM clase WHERE id_actividad = %s AND id_turno = %s", (id_actividad, id_turno))
            clase = cursor.fetchall()
            if clase:
                return clase[0]
            else:
                return None
        except Error as e:
            print(f"Error al obtener clase: {e}")
            return None
        finally:
            cursor.close()
            connection.close()

def obtener_clases():
    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
            cursor.execute("""SELECT C.id, CONCAT(I.nombre, ' ', I.apellido), A.descripcion, T.descripcion, C.dictada  
                           FROM clase C
                           JOIN turnos T ON C.id_turno = T.id
                           JOIN actividades A ON C.id_actividad = A.id
                           JOIN instructores I ON C.ci_instructor = I.ci
                           ORDER BY C.id ASC;
                           """)
            clases = cursor.fetchall()
            tabla = PrettyTable()
            lista_clases = []
            tabla.field_names = ["ID", "Instructor", "Actividad", "Turno", "Dictada"]
            if clases:
                for clase in clases:
                    id = clase[0]
                    ci_instructor = clase[1]
                    actividad = clase[2]
                    turno = clase[3]
                    dictada = clase[4]
                    if dictada == 1:
                        dictada = "Sí"
                    else:
                        dictada = "No"
                    tabla.add_row([id, ci_instructor, actividad, turno, dictada])
                    lista_clases.append([id,ci_instructor,actividad,turno])
                
                print(tabla)
                return lista_clases
            else:
                print("No hay clases")
        
        except Error as e:
            print(f"Error al obtener clases: {e}")
        
        finally:
            cursor.close()
            connection.close()

def insertar_clase():
    print("CREAR CLASE")

    turnos = obtener_nombres_turnos_id()
    actividades = obtener_nombres_actividades_id()
    instructores = obtener_nombres_instructor_id()
    
    clase_valida = False
    instructor_valido = False
    
    while not clase_valida:    
        actividad = questionary.select("Selecciona una actividad", choices=list(actividades.keys())).ask()
        turno = questionary.select("Selecciona un turno", choices=list(turnos.keys())).ask()
        
        clase = verificar_clase(actividades[actividad], turnos[turno])
        
        if clase:
            print("Ya existe una clase con esa actividad y turno")
        else:
            clase_valida = True

    
    while not instructor_valido:
        instructor = questionary.select("Selecciona un instructor", choices=list(instructores.keys())).ask()
        instructor_verificacion = verificar_disponibilidad_instructor(instructores[instructor], turnos[turno])
        if instructor_verificacion:
            print("El instructor no está disponible en ese turno")
        else:
            instructor_valido = True
    
    dictada = questionary.select("¿Dictada?", choices=["Sí", "No"]).ask()
    if dictada == "Sí":
        dictada = 1
    else:
        dictada = 0

    connection = connect_to_db()
    if connection:
        cursor = connection.cursor()
        try:
            cursor.execute(
                """
                INSERT INTO clase (id_actividad, id_turno, ci_instructor, dictada)
                VALUES (%s, %s, %s, %s)
                """,
                (
                    actividades[actividad],
                    turnos[turno],
                    instructores[instructor],
                    dictada
                )
            )
            connection.commit()
            print("Clase insertada exitosamente.")
        except Error as e:
            print(f"Error al insertar clase: {e}")
        finally:
            cursor.close()
            connection.close()

def modificar_clase():
    print("MODIFICAR CLASE")
    clases = obtener_clases()
    if not clases:
        print("No hay clases")
        return
    id_clases = [str(clase[0]) for clase in clases]
    
    id = questionary.select(
        "Elija una opcion",
        choices=id_clases
    ).ask()

    clase = obtener_clase(id)
    turnos = obtener_nombres_turnos_id()
    instructores = obtener_nombres_instructor_id()

    if clase:
        id, ci_instructor_actual, id_turno_actual, id_actividad, dictada_actual = clase
        
        descripcion_turno = next((descripcion for descripcion, id  in turnos.items() if id == id_turno_actual), None)
        nombre_instructor = next((nombre for nombre, ci  in instructores.items() if ci == ci_instructor_actual), None)
        if dictada_actual == 1:
            dictada_actual = "Sí"
        else:
            dictada_actual = "No"

        verificacion = validar_hora(descripcion_turno)
        
        if verificacion:
            verificar_compatibilidad = False
            
            while not verificar_compatibilidad:
                id_turno_nuevo = questionary.select("Selecciona un turno", choices=list(turnos.keys()), 
                                                    default=descripcion_turno).ask()
                ci_instructor_nuevo = questionary.select("Selecciona un instructor", 
                                                        choices=list(instructores.keys()), default=nombre_instructor).ask()
                if verificar_clase(id_actividad, turnos[id_turno_nuevo]):
                    print("Ya existe una clase con esa actividad y turno")
                elif verificar_disponibilidad_instructor(instructores[ci_instructor_nuevo], turnos[id_turno_nuevo]):
                    print("El instructor no está disponible en ese turno")
                else:
                    verificar_compatibilidad = True
                               
            
            dictada_nuevo = questionary.select("¿Dictada?", choices=["Sí", "No"], default=dictada_actual).ask()

            if dictada_nuevo == "Sí":
                dictada_nuevo = 1
            else:
                dictada_nuevo = 0

            connection = connect_to_db()
            if connection:
                cursor = connection.cursor()
                try:
                    cursor.execute(
                        """
                        UPDATE clase
                        SET id_turno = %s, ci_instructor = %s, dictada = %s
                        WHERE id = %s
                        """,
                        (
                            turnos[id_turno_nuevo],
                            instructores[ci_instructor_nuevo],
                            dictada_nuevo,
                            id
                        )
                    )
                    connection.commit()
                    print("Clase modificada exitosamente.")
                except Error as e:
                    print(f"Error al modificar clase: {e}")
                finally:
                    cursor.close()
                    connection.close()

        else:
            print("La clase no puede ser modificada en estos momentos") 
    else:
        print("No existe una clase con ese ID")

def eliminar_clase():
    print("ELIMINAR CLASE")
    clases = obtener_clases()
    if not clases:
        print("No hay clases")
        return
    id_clases = [str(clase[0]) for clase in clases]
    
    id = questionary.select(
        "Elija una opcion",
        choices=id_clases
    ).ask()


    clase = obtener_clase(id)
    turnos = obtener_nombres_turnos_id()

    if clase:
        id_turno = clase[3]
        
        descripcion_turno = next((descripcion for descripcion, id  in turnos.items() if id == id_turno), None)
        verificacion = validar_hora(descripcion_turno)
        
        if verificacion:
            connection = connect_to_db()
            if connection:
                cursor = connection.cursor()
                try:
                    cursor.execute("SELECT * FROM alumno_clase WHERE id_clase = %s", (id,))
                    alumnos = cursor.fetchall()

                    if alumnos:
                        opciones = questionary.select(f"Hay {len(alumnos)} alumnos anotados en la clase"
                                                      "¿Desea eliminarla de todas formas?", 
                                                      choices=["Sí", "No"]).ask()
                        if opciones == "Sí":
                            print("Sacando alumnos de la clase...")
                            cursor.execute("DELETE FROM alumno_clase WHERE id_clase = %s", (id,))
                            print("Alumnos sacados exitosamente.")
                            print("Eliminando clase...")
                            cursor.execute("DELETE FROM clase WHERE id = %s", (id,))
                            print("Clase eliminada exitosamente.")
                            connection.commit()
                        
                        elif opciones == "No":
                            print("La clase no puede ser eliminada ya que tiene estudiantes asociados")
                    else:
                        cursor.execute("DELETE FROM clase WHERE id = %s", (id,))
                        print("Clase eliminada exitosamente.")
                        connection.commit()

                except Error as e:
                    print(f"Error al eliminar clase: {e}")
        else:
            print("La clase no puede ser eliminada en estos momentos")
    else:
        print("No existe una clase con ese ID")
