import re

def es_cedula_valida(ci):
    if ci == "0":
        return True

    if not ci.isdigit() or len(ci) not in (7, 8):
        return False

    rango_valido = 3000000 <= int(ci) <= 70000000
    return rango_valido


def es_nombre_apellido_valido(cadena):
    patron = r'^[A-Za-záéíóúÁÉÍÓÚñÑ]+([ -][A-Za-záéíóúÁÉÍÓÚñÑ]+)*$'
    if not 2 <= len(cadena) <= 50:
        return False
    return re.fullmatch(patron, cadena) is not None


def es_correo_valido(correo):
    patron = r'^[\w\.-]+@(ucu\.edu\.uy|correo\.ucu\.edu\.uy)$'
    return re.fullmatch(patron, correo) is not None


def es_contraseña_valida(contraseña):
    if len(contraseña) < 2:
        return False
    return True


def es_telefono_valido(telefono):
    patron = r'^09\d{7}$'
    return re.fullmatch(patron, telefono) is not None

