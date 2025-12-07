
#* Validacion del dict usuario, con validar_usuario() usado en 
# interfaz.py, dentro de las funciones manejadoras de eventos, 
# antes de llamar a las funciones que hacen CRUD, de crud.py

import re #* Módulo de Python para trabajar con expresiones regulares (regex).

#todas func validadoras return bool, 'msj'
def validar_email(email):
    if not email:
        return False, "Email vacío"
    patron = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(patron, email):
        return False, "Email inválido"
    return True, ""

def validar_nombre(nombre):
    if not nombre or len(nombre.strip()) < 3: 
        return False, 'Nombre debe tener al menos 3 caracteres'
    return True, ''   
   
def validar_edad(edad):
    try:
        edad_int = int(edad)
        if edad_int < 1  or edad_int > 120:
            return False, 'Edad debe ser entre 1 y 120'
        return True, ''
    except:
       return False, 'Edad debe ser entre 1 y 120, la edad debe ser un num valido'

def validar_aceptacion(aceptacion):
    try:
        aceptacion_int = int(aceptacion)
        if aceptacion_int < 0  or aceptacion_int > 100:
            return False, 'El % de aceptacion debe ser entre 0 y 100'
        return True, ''
    except:
       return False, 'Aceptacion debe ser entre 0 y 100.'

def validar_usuario(nombre, edad, email, aceptacion):
    valido, msg = validar_nombre(nombre)
    if not valido: 
        return False, msg
    
    valido, msg = validar_edad(edad)
    if not valido: 
        return False, msg
    
    valido, msg = validar_email(email)
    if not valido: 
        return False, msg
    
    valido, msg = validar_aceptacion(aceptacion)
    if not valido: 
        return False, msg

    return True, 'Validacion Exitosa'