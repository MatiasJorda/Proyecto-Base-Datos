import os
import platform
from db.db_connection import connect_to_db
import questionary
from functions.actividades.actividades import menu_actividades
from functions.alumnos.alumnos import anotarse_clase, darse_de_baja, info_clase, obtener_alumno, ver_mis_turnos
from functions.login.usuarios import cambiar_contrasena, login, menu_usuarios, obtener_ci 
from functions.administradores.administradores import obtener_administrador, ver_reportes
from functions.instructores.instructores import instructor_ver_clases, obtener_instructor, dictar_clases
from functions.turnos.turnos import menu_turnos
from functions.clases.clases import menu_clases
from config import DB_CONFIG

def limpiar_terminal():
    system = platform.system().lower()
    
    if system == "windows":
        os.system("cls")
    else:
        os.system("clear")
    
if __name__ == "__main__":
    limpiar_terminal()
    logueado = False
    continuar_usando = True
    correo = ""
    rol = ""
    connect_to_db()

    print("\nBIENVENIDO A EL SISTEMA DE DEPORTES DE LA UCU\n")

               
    while not logueado:
        print("Ingrese su correo y contraseña para loguearse")
        
        correo = questionary.text("Correo electronico").ask()
        contraseña = questionary.password("Contrasena").ask()

        if correo == '' and contraseña == '':
            break
        if login(correo, contraseña)["status"]:
            logueado = True
            rol = login(correo, contraseña)["usuario"][2]
            print("\n>>> Logueado exitosamente <<<\n")
        else:
            print("Correo o contraseña incorrectos")

    limpiar_terminal()

    match rol:
        case "administrador":
            DB_CONFIG["user"] = "administrador"
            DB_CONFIG["password"] = "admin123"
                   
            administrador = obtener_administrador(correo)

            if administrador:
                nombre = administrador[1] + " " + administrador[2]
                print(f"\n {nombre} |  {rol}\n")

            while continuar_usando and administrador:
                print("")
                opcion = questionary.select(
                    "Elija una opción:",
                    choices=["Usuarios","Actividades", "Turnos", "Clases", "Ver reportes", "Salir"]
                ).ask()

                limpiar_terminal()
                print(f"\n {nombre} |  {rol}\n")
                print(f"\n {opcion}\n")


                if opcion == "Usuarios":
                    menu_usuarios()
                elif opcion == "Actividades":
                    menu_actividades()
                elif opcion == "Turnos":
                    menu_turnos()
                elif opcion == "Clases":
                    menu_clases()
                elif opcion == "Ver reportes":
                    ver_reportes()
                elif opcion == "Salir":
                    continuar_usando = False

        case "instructor":
            DB_CONFIG["user"] = "instructor"
            DB_CONFIG["password"] = "instructor123"
            
            instructor = obtener_instructor(correo)

            if instructor:
                nombre = instructor[1] + " " + instructor[2]
                print(f"\n {nombre} |  {rol}\n")

            while continuar_usando and instructor:
                print("")
                opcion = questionary.select(
                    "Elija una opción:",
                    choices=["Ver clases", "Dictar clases", "Salir"]
                ).ask()

                limpiar_terminal()
                print(f"\n {nombre} |  {rol}\n")
                print(f"\n {opcion}\n")

                if opcion == "Ver clases":
                    instructor_ver_clases(correo)
                elif opcion == "Dictar clases":
                    dictar_clases(correo)
                elif opcion == "Salir":
                    continuar_usando = False

        case "alumno":
            DB_CONFIG["user"] = "alumno"
            DB_CONFIG["password"] = "alumno123"

            alumno = obtener_alumno(correo)

            if alumno:
                nombre = alumno[1] + " " + alumno[2]
                ci = obtener_ci(correo)
                print(f"\n {nombre} |  {rol}\n")

            while continuar_usando and alumno:
                print("")
                opcion = questionary.select(
                    "Elija una opción:",
                    choices=["Ver información clase", "Ver mis turnos", "Anotarme a una clase", "Darse de baja","Cambiar contrasena", "Salir"]
                ).ask()

                limpiar_terminal()
                print(f"\n {nombre} |  {rol}\n")
                print(f"\n {opcion}\n")

                if opcion == "Ver información clase":
                    clase = questionary.text("Ingrese el nombre de la clase:").ask()
                    info_clase(clase)
                elif opcion == "Ver mis turnos":
                    ver_mis_turnos(correo)
                elif opcion == "Anotarme a una clase":
                    anotarse_clase(ci)
                elif opcion == "Darse de baja":
                    darse_de_baja(ci,correo)
                elif opcion == "Cambiar contrasena":
                    cambiar_contrasena(correo)
                elif opcion == "Salir":
                    continuar_usando = False

limpiar_terminal()
