
#TODO: HACER REPO: CREA .GITINGNORE, Y AGREGA .ENV
#* main.py: Punto de entrada - Funcional
from tkinter import messagebox
from database import test_connection 
from interfaz import crear_interfaz 


def main():
    if not test_connection():
        messagebox.showerror(
            'Error en la conexion',
            'No se pudo conectar a SUPABASE.\n\n'
            'Verifica:\n'
            '1. No tienes el Archivo .env con las credenciales\n'
            '2. Credenciales incorrectas\n'
            '2. No creaste la tabla "usuarios" en supabase\n'
        )
        return
    
    #funcion que crea la UI y retorna la ventana princpal
    root =  crear_interfaz()
    root.mainloop()

#se llama a la funcion main(), solo si el archivo se ejecuta como script, o sea que no es importado
if __name__ == '__main__':
    main()











#* En database.py:
# url = os.getenv("SUPABASE_URL") or "https://..."
# key = os.getenv("SUPABASE_KEY") or "eyJh..."
     
#* Ejecuta en la terminal:  
# Pega en la raiz → icono.ico de: https://icon-icons.com/es/icono/descargar-carpeta-archivo/219533
# Corre: pip install pyinstaller
# Corre: pyinstaller --onefile --windowed --name="GestionUsuarios" --icon=icono.ico main.py

#* Encontrar el ejecutable:
# Se crea en: dist/GestionUsuarios.exe, arrastralo al escritorio de tu PC











































# def main():
#  if not test_connection():
#      messagebox.showerror(
#          'Error en la conexion',
#          'No se pudo estrablecer conexion con SUPABASE.\n\n'
#          'Verifica:\n'
#          '1. Archivo .env con credenciales.\n'
#          '2. Que las credenciales sean correctas.\n'
#          '3. Que hayas creado realmente la Tabla "Usuarios" en SUPABASE.\n'  
#      )
#      return
 
#  root = crear_interfaz()
#  root.mainloop()
 
# if __name__ == "__main__":
#  main()