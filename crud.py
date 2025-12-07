
#* crud.py: Operaciones CRUD - Capa de Abstracción de Datos 
from database import get_client

def crear_usuario(nombre, edad, email, foto, aceptacion, genero):
    try:
        data = {
            'nombre': nombre.strip(),
            'edad': int(edad),
            'email': email.strip(),
            'foto': foto.strip() if foto else None,
            'aceptacion':int(aceptacion),
            'genero':genero
        }
        response = get_client().table('usuarios').insert(data).execute()
        return True, 'Usuario Creado', response.data[0] if response.data else None
            # →  bool,      srt      ,     {data con key:value} si exite
    except Exception as e:
        return False, f'Error: {str(e)}', None  
    
def obtener_todos():
    try:
        response = get_client().table('usuarios').select('*').order('id').execute()
        return True, f'{len(response.data)} encontrados', response.data
    except Exception as e:
        return False, f'Error: {str(e)}', []
    
def buscar_por_nombre(nombre):
    try:
        response = get_client().table('usuarios').select('*').ilike('nombre', f'%{nombre}%').execute()
        return True, f'{len(response.data)} encontrados', response.data
    except Exception as e:
        return False, f'Error: {str(e)}', []

def actualizar_usuario(id, nombre, edad, email, foto, aceptacion, genero):
    try:
        data = {
            'nombre': nombre.strip(),
            'edad': int(edad),
            'email': email.strip(),
            'foto': foto.strip() if foto else None,
            'aceptacion':int(aceptacion),
            'genero':genero
        }
        response = get_client().table('usuarios').update(data).eq('id', id).execute()
        return True, 'Usuario Actualizado ✅', response.data[0] if response.data else None
            # →  bool,      trt      ,     {data con key:value} si exite
    except Exception as e:
        return False, f'Error: {str(e)}', None


def eliminar_usuario(id):
    try:
        response = get_client().table('usuarios').delete().eq('id', id).execute()
        return True, f'{len(response.data)} encontrados',
    except Exception as e:
        return False, f'Error: {str(e)}',
    
   

    # response.data = = [
    #     {id:32, nombre:'edily', edad:20, genero:True}
    #                  ]
    # response.data[0] == {id:32, nombre:'edily', edad:20, genero:True}