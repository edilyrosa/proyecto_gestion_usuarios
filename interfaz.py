
# * interfaz.py: Pinta la interfaz.
# Usa las funciones de crud.js, para sus oyentes (botoes y tabla).
# Desarrolla funciones propias, e.g:  limpiar_campos()
import customtkinter as ctk         # *crea los marcos y widget
from tkinter import messagebox, ttk #* crear la tabla arbol.
from io import BytesIO              #* data en bites
from PIL import Image               #* crea imagenes de bites
import requests                     #* hacer get de la url de la img
import validaciones
import crud

#* Variables globales: Necesitamos acceder a estas variables desde muchas funciones diferentes
usuario_id_seleccionado = None # Guarda el id usuario seleccionado en tabla.
photo_image_ref = None         # Guarda la imagen para que no se borre
foto_label_global = None       # Referencia al widget donde se muestra la foto

#* ---------------- FUNCIONES -------------------
#? vars_entrada es un dict con TODAS las variables vinculadas a TODOS los inputs de la UI
#? root: es la ventana principal
#? tree: es la tabla
#? buscar_var y fot_var son vars vinculadas a esos campos, foto_label es la label "Sin foto"


# def btn_buscar(var_entrada, tree):
#     # nombre = var_entrada.get()
#     #     exito, msj, respuesta  =  crud.buscar_por_nombre(nombre)
#     pass

 
def btn_buscar(buscar_var, tree):
    #& 1. Obtner y guarda el nomnbre en una variable
    nombre = buscar_var.get().strip()
    if nombre is None:
        messagebox.showwarning('Advertencia', 'Ingrese el Nombre para buscarlo en BBDD.')
        return
    #& 2. limpiar la tabla para mostrar los resultados.
    tree.delete(*tree.get_children()) #eliminara todos los item de la tabla.

    #& 3. opreacion CRUD de buscar registro por "nombre"
    exito, msg, usuarios = crud.buscar_por_nombre(nombre)
    if exito:
        if not usuarios:
          messagebox.showinfo('Busqueda', f'No se encontro ningun uusario con el nombre {nombre}.')
          return
        else:
            for u in usuarios:
                tree.insert('', 'end', values=(
                    u['id'],
                    u['nombre'],
                    u['edad'],
                    u['email'],
                    u.get('foto', ''),
                    u['aceptacion'],
                    'Mujer' if u['genero'] else 'Hombre',
                ))
    else:
         messagebox.showerror('Error', f'Error al hacer la bsuqueda por nombre, {msg}')       
 
# COMENZAMOS LOS CRUD 
#* MANEJAR EL EVENTO DEL BOTON "CREAR" NUEVO REGISTRO: IMPORTANTE VALIDACION + OPERACION CRUD
def btn_crear(var_entrada, tree, root):
    
    #& 1. crear el Dict "data", con los campos/valores SOLO del formulario
    data = {k:v.get() for k, v in var_entrada.items() if k not in ('buscar')}
    data_filtrada = {k:v.get() for k, v in var_entrada.items() if k not in ('genero', 'foto', 'buscar')} 

    #& 2. validar los datos antes de enviar a la BDD
    valido, msg = validaciones.validar_usuario(**data_filtrada)
    if not valido:
        messagebox.showerror('Error de Validación', msg)
        return
   
    #& 3. Crear el usuario en la BDD
    exito, msg, _ = crud.crear_usuario(**data)
    if exito :
        messagebox.showinfo('Éxito', msg)
        limpiar_campos(var_entrada, root) 
        root.after(100, lambda:cargar_usuarios(tree)) 
    else:
        messagebox.showerror('Error', msg)


#* MANEJAR EL EVENTO DEL BOTON "ACTUALIZAR" NUEVO REGISTRO: IMPORTANTE VALIDACION + OPERACION CRUD
def btn_actualizar(var_entrada, tree, root):
    #& 1. Obtenenos el ID del usuario seleccionado para ACTUALIZAR
    global usuario_id_seleccionado # al seleccionarlo en la tabla, se settea esta variable global!
    if usuario_id_seleccionado is None:
        messagebox.showwarning('Advertencia', 'Seleccione un usuario para actualizar.')
        return
    
    #& 2. crear el Dict "data", con los campos/valores SOLO del formulario
    # Con v.get() pq es la forma de obtener los valores de las variables especiales de Tkinter
    data = {k:v.get() for k, v in var_entrada.items() if k not in ('buscar')} #! EXCLUIR EN INPUT "Buacar"
    #! OBJETO DE CAMPOS ESPECIFICOS A VALIDAR CON FUNCION: 'genero' y 'foto' NO SON VALIDADOS
    data_filtrada = {k:v.get() for k, v in var_entrada.items() if k not in ('genero', 'foto', 'buscar')} 

    #& 3. validar los datos antes de enviar a la BDD
    valido, msg = validaciones.validar_usuario(**data_filtrada)
    if not valido:
        messagebox.showerror('Error de Validación', msg)
        return
   
    #& 4. Actualizamos el usuario en la BDD
    exito, msg, _ = crud.actualizar_usuario(usuario_id_seleccionado, **data)
    if exito :
        messagebox.showinfo('Éxito', msg)
        limpiar_campos(var_entrada, root) # LIMPIA EL FORM
        root.after(100, lambda:cargar_usuarios(tree)) 
        # LIMPIA LA TABLA, HACE UN GET DE LA BDD, INSERTA LOS USUARIOS EN LA TABLA
        #* lambda 
        # La función lambda crea un "paquete" o función envoltorio sin argumentos. 
        #* root.after(tiempo_ms, funcion) 
        # 2DO parametro: Espera la referencia a una función que no tenga argumentos.
        # espera 100 milisegundos y luego llama a la lambda (la cual no necesita argumentos), 
        # La lambda ejecuta cargar_usuarios(tree).
    else:
        messagebox.showerror('Error', msg)

#* MANEJAR EL EVENTO DEL BOTON "ELIMINAR" NUEVO REGISTRO: IMPORTANTE VALIDACION + OPERACION CRUD
def btn_eliminar(vars_entrada, tree, root):
     #& 1. Obtenenos el ID del usuario seleccionado para ELIMINAR
    global usuario_id_seleccionado
    if usuario_id_seleccionado is None:
        messagebox.showwarning('Advertencia', 'Seleccione un usuario para actualizar.')
        return
    
    #& 2. Pedir confirmación de eliminación
    if not messagebox.askyesno('Confirmar Eliminación', '¿Está seguro de eliminar este usuario?'): 
        return
    
    #& 3. operacion CRUD eliminar
    exito, msg = crud.eliminar_usuario(usuario_id_seleccionado)
    if exito :
        messagebox.showinfo('Éxito', msg)
        limpiar_campos(vars_entrada, root)
        root.after(100, lambda:cargar_usuarios(tree))
    else:
        messagebox.showerror('Error', msg)

#* FUNC MANEJADORA DEL BOTON "LIMPIAR" Y OTRAS FUNC QUE REQUIERAN LIMPIAR EL FORM
def limpiar_campos(vars_entrada, root):
    global usuario_id_seleccionado, photo_image_ref, foto_label_global
    
    #& 1.  limpiamos del usuario seleccionado
    usuario_id_seleccionado = None
    
    #& 2.  limpiamos los campos inputs del FORMULARIO
    vars_entrada['nombre'].set('') #Nombre → vacio, ...
    vars_entrada['edad'].set('')
    vars_entrada['email'].set('')
    vars_entrada['foto'].set('')
    vars_entrada['aceptacion'].set('0') 
    vars_entrada['genero'].set(True)
    
    #& 3. limpiamos la img (si existe en el widget)
    if foto_label_global and foto_label_global.winfo_exists():
        try:
            foto_label_global.configure(image='', text='Sin Imagen')
            photo_image_ref = None
        except Exception as e:
            print(f'Error al limpiar la foto: {e}')

#* FUNCION QUE ACTUALIZA LA FOTO EN EL WIDGET
def actualizar_foto(foto_var, foto_label):
    global photo_image_ref
    
    #& 1. obtenemos la URL del input foto parametro
    url= foto_var.get().strip() 
    if not url: # sino hay nada en el input, limpiamos
        try:
            foto_label.configure(image='', text='Sin Imagen')
            photo_image_ref = None
        except Exception as e:
            print(f'Error al limpiar la foto: {e}')
        return
    
    #& 2. hay URL, intentamos get de la img
    try:
        response = requests.get(url, timeout=5) #Evita esperas infinitas en requests.get(), lanza una excep si tarda mas la llamda
        # requests es síncrono, detiene la ejecución hasta recibir respuesta o timeout.
        response.raise_for_status() #! lanza error si status no es 200
        img_data = BytesIO(response.content) #Convierte el response.content (datos binarios de la img) 
        # en un obj ile-like, compatible con Image.open() de PIL.​
        img = Image.open(img_data) # abre la img desde el flujo BytesIO, identificando el formato (JPEG, PNG, etc.) 
        # y cargándola en memoria como objeto PIL Image (PIL→ Py Imaging Library, biblioteca para procesamiento de imágenes en Py) 
        img = img.resize((150, 150), Image.LANCZOS) #redimensionar 
        #& 3. Creamos la imagen con ctk y configuramos el label
        photo_image_ref = ctk.CTkImage(light_image=img, dark_image=img, size=img.size)
        foto_label.configure(image=photo_image_ref, text='') #asigna una img a el label para mostrarla
        
    except Exception as e:
        try: #! intentara indicar el error en el label
            foto_label.configure(image='', text='URL Inválida')
            photo_image_ref = None
        except Exception as e:
            print(f'Error al actualizar la foto: {e}')
        return

#* MANEJAR EL EVENTO SELECCIONAR USUARIO EN LA TABLA Y SETTEAR LOS CAMPOS DEL FORMULARIO  
def seleccionar_usuario(tree, vars_entrada): 
    global usuario_id_seleccionado
    #& 1. obtener el ITEM-REGISTRO seleccionado
    selection = tree.selection() # lista de ITEMS SELECCIONADOS, sera argumento para obtener los valores
    if not selection: return
    
    #& 2. obtener los VALORES del item-registro seleccionado
    try:
        valores = tree.item(selection[0], 'values') #valores del primer item seleccionado, en ORDEN
        if not valores: return
        
        #& 3. Setteamos el valor del ID del usuario seleccionado y los demas campos en el formulario
        usuario_id_seleccionado = valores[0]
        vars_entrada['nombre'].set(valores[1])
        vars_entrada['edad'].set(valores[2])
        vars_entrada['email'].set(valores[3])
        vars_entrada['foto'].set(valores[4])
        vars_entrada['aceptacion'].set(str(valores[5]))
        vars_entrada['genero'].set(True if valores[6] == 'Mujer' else False)
        
    except Exception as e:
        print(f'Error al seleccionar usuario: {e}')
        return


#* FUNCION QUE CARGA LOS USUARIOS EN LA TABLA
def cargar_usuarios(tree):
    #* 1. limpiar la tabla
    for item in tree.get_children(): #lista de todos las row de la tabla == tree
        tree.delete(item)
        
    #* 2. obtener los usuarios con el get de crud.js
    exito, _, usuarios = crud.obtener_todos() # el _ sig que no usare ese valor, es un placeholder
    
    #* 3. Insertar los usuarios ern la tabla
    if exito and usuarios:
        for u in usuarios: 
            tree.insert('', 'end', values=(
                u['id'],
                u['nombre'],
                u['edad'],
                u['email'],
                u.get('foto', ''),
                u['aceptacion'],
                'Mujer' if u['genero'] else 'Hombre' #EN VEZ DE "F", COLOCAR "H", DE HOMBRE
            ))  

#* FUNCION QUE CREA LA UI PRINCIPAL 
def crear_interfaz():
    global foto_label_global
    
    root = ctk.CTk()
    root.title('Gestion de Usuarios - Modern UI')
    root.geometry('1200x700')
    
    vars_entrada = {
        'nombre' : ctk.StringVar(), #esto es una var vinvulada al campo 
        'edad' : ctk.StringVar(), #esto es una var vinvulada al campo 
        'email' : ctk.StringVar(), #esto es una var vinvulada al campo 
        'foto' : ctk.StringVar(), #esto es una var vinvulada al campo 
        'aceptacion' : ctk.StringVar(value='0'), #esto es una var vinvulada al campo 
        'genero' : ctk.BooleanVar(value=True),
        'buscar' : ctk.StringVar()
    }
    
    #* Su celda [0,0] del root (todo el), puede CRECER para llenar el espacio.
    # (weight) de una fila o columna, estás diciendo cuánto espacio extra debe tomar esa fila o columna si el contenedor crece.
    root.grid_columnconfigure(0, weight=1) 
    root.grid_rowconfigure(0, weight=1)
    
    #* CREACION DE LOS MARCOS IZQUIERDO Y DERECHO: ctkFarme.
    
    #*1.  CREACION DEL MARCOS IZQUIERDO (FORMULARIO)
    control_frame = ctk.CTkFrame(
        root,                       # Padre conteendor
        corner_radius=10)           # Bordes redondeados
    
    control_frame.grid(             #&EL FRAME DEL FRAME DEL FORMULARIO, IMG Y BTNS
        row=0, column=0,            #? posic: dentro de padre [0,0]
        padx=10, pady=10,           # padding
        sticky='nsew'
    )
    control_frame.grid_columnconfigure(0, weight=1)
    
    #*2.  CREACION DEL MARCOS DERECHO (TABLA)
    result_frame = ctk.CTkFrame(root, corner_radius=10)           
    result_frame.grid(              #&EL FRAME DEL FRAME-TABLA-TREE.
        row=0, column=1,            #? posic: dentro de padre [0,1]
        padx=(0,10), pady=10, sticky='nsew') 
    
    #? Su celda [0,2] → la table, PUEDE crecer
    result_frame.grid_columnconfigure(0, weight=1)
    result_frame.grid_rowconfigure(2, weight=1) 
    

#TODO
    #* 1. Título del formulario
    form_title = ctk.CTkLabel(
        control_frame, 
        text='🙍🏽 Datos del Usuario',
        font=ctk.CTkFont(size=18, weight='bold'))
    form_title.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="ew")
    
    #* 2. Frame de los campos del formaulario.
    form_fields = ctk.CTkFrame(control_frame, fg_color='transparent')
    form_fields.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
    form_title.grid_columnconfigure(0, weight=1) #todo
    form_fields.grid_columnconfigure(1, weight=3)
    
    #* 3. campos del formulario
    campos = ['Nombre: ', 'Edad:', 'Email: ', 'Foto URL:','Aceptacion (0-100%): ' ]
    variables = ['nombre', 'edad', 'email', 'foto','aceptacion' ]
    
    #* 4. Bucle para crear las etiquetas y campos. usaremos un zip() para iterarlos al mismo tiempo.
    for i, (campo, var) in enumerate(zip(campos, variables)): 
        ctk.CTkLabel(form_fields, text=campo).grid(row=i, column=0, padx=5, pady=5, sticky="w")
        ctk.CTkEntry(form_fields, textvariable=vars_entrada[var]).grid(row=i, column=1, padx=5, pady=5, sticky="ew")
        
   #* 5. Radiobotones de genero del formulario 
        ctk.CTkLabel(form_fields, text='Genero').grid(row=5, column=0, padx=5, pady=5, sticky="w")
        frame_genero = ctk.CTkFrame(form_fields, fg_color='transparent')
        frame_genero.grid(row=5, column=1, padx=20, pady=5, sticky="w")
        ctk.CTkRadioButton(frame_genero, text='Masculino', variable=vars_entrada['genero'], value=False).pack(side='left')
        ctk.CTkRadioButton(frame_genero, text='Femenino', variable=vars_entrada['genero'], value=True).pack(side='left', padx=10)
   
   
    #* 6. Frame de la foto
    foto_frame = ctk.CTkFrame(control_frame, corner_radius=10, fg_color='gray20')
    foto_frame.grid(row=2, column=0, padx=20, pady=10, sticky="ew")
    foto_frame.grid_columnconfigure(0, weight=1)
    
    # labels dentro del contenedor gris de la foto
    ctk.CTkLabel(foto_frame, text='🖼️ Foto de perfil', font=ctk.CTkFont(size=14, weight='bold')).grid(row=0, column=0, pady=(5,0))
    foto_label =  ctk.CTkLabel(foto_frame, text='Sin Imagen', compound='top', height=150)
    foto_label.grid(row=1, column=0, padx=10, pady=10, stick='nsew')
    
    #* 7. guarda la referencoa de la foto.
    foto_label_global = foto_label
    
    #* 8. funcion para actualizar la foto cuando cambia el valor de input, por la URL de una nueva img.
    def on_foto_change(*args):
        actualizar_foto(vars_entrada['foto'], foto_label)
    
    vars_entrada['foto'].trace_add('write', on_foto_change)


    #*10. Frame de los botones
    #*  botones_frame del formulario
    botones_frame = ctk.CTkFrame(control_frame, fg_color='transparent')
    botones_frame.grid(row=3, column=0, padx=20, pady=10, sticky="ew")
    for i in range(4):
        botones_frame.grid_columnconfigure(i, weight=1)
    
    
    #*  Panel derecho de :busqueda_frame del tabla
    busqueda_frame =  ctk.CTkFrame(result_frame, corner_radius=10)
    busqueda_frame.grid(row=0, column=0, padx=10, pady=(20, 10), sticky="ew")
    
    ctk.CTkLabel(busqueda_frame, text='👀 Bsucar Nombre').grid(row=0, column=0, padx=10, pady=10, sticky="w")
    ctk.CTkEntry(busqueda_frame, textvariable=vars_entrada['buscar']).grid(row=0, column=1, padx=5, pady=10, sticky="ew")
    
    #* 11. titulo de la tabla.
    ctk.CTkLabel(result_frame, text='📋Listado de usuarios',
                 font=ctk.CTkFont(size=18, weight='bold')).grid(row=1, column=0, padx=10, pady=5, sticky="w")
    
    #* cuadro de la tabla
    tabla_frame = ctk.CTkFrame(result_frame) 
    tabla_frame.grid(                   #& EL FRAME DE LA TABLA Y DEL SCROLL.
        row=2, column=0, padx=10, pady=10,  sticky='nsew' )
    #? Su celda [0,0] → la tabla, PUEDE CRECER, LA [0,1] → el scroll
    tabla_frame.grid_columnconfigure(0, weight=1)
    tabla_frame.grid_rowconfigure(0, weight=1)
    
    columnas = ('ID', 'Nombre', 'Edad', 'Email', 'Foto', 'Aceptacion', 'Genero')
    
    tree = ttk.Treeview(                #& LA TABLA.
        tabla_frame, columns=columnas, show='headings', height=15)
    
    tree.heading('ID', text='ID')
    tree.heading('Nombre', text='Nombre')
    tree.heading('Edad', text='Edad')
    tree.heading('Email', text='Email')
    tree.heading('Foto', text='Foto')
    tree.heading('Aceptacion', text=' % Aceptacion')
    tree.heading('Genero', text='Genero')
    
    tree.column('ID', width=50, anchor='center')
    tree.column('Nombre', width=120)
    tree.column('Edad',  width=50, anchor='center')
    tree.column('Email',  width=180,)
    tree.column('Foto',  width=220)
    tree.column('Aceptacion',  width=80, anchor='center')
    tree.column('Genero',  width=60, anchor='center')
    

    #* 3. Scrollbar: Dentro del frame de la tabla
    scroll = ctk.CTkScrollbar(tabla_frame, command=tree.yview)
    tree.configure(yscrollcommand=scroll.set)
    scroll.grid(row=0, column=1,sticky='ns') #? celda [0,0] se expande

    tree.grid(row=0, column=0,sticky='nsew') #? celda [0,0] se expande
    tree.bind('<<TreeviewSelect>>', lambda e: seleccionar_usuario(tree, vars_entrada))
    # .bind() asocia el event a la func maneja el evento, o sea que debe pasar
    #lambda evita la ejec inmediata de la funcion manejadora del evento
     
     #* ============================== BOTONES:DE LOS CONTENEDORES: 
     # 1. busqueda_frame ('buscar', 'todos')
     # 2. botones_frame ('crear', 'actualizar', 'eliminar', 'limpiar')
    ctk.CTkButton(
        busqueda_frame,
         text='👀 Buscar',
         command=lambda: btn_buscar(vars_entrada['buscar'], tree)
     ).grid(row=0, column=2, padx=5, pady=10)
    
    ctk.CTkButton(
        busqueda_frame,
         text='📋 Todos',
         command=lambda: cargar_usuarios(tree)
     ).grid(row=0, column=3, padx=5, pady=10)
    
    ctk.CTkButton(
        botones_frame,
         text='➕ Crear',
         command=lambda: btn_crear(vars_entrada, tree, root)
     ).grid(row=0, column=0, padx=5, pady=10)
    
    ctk.CTkButton(
        botones_frame,
         text='✍🏽Actualizar',
         command=lambda: btn_actualizar(vars_entrada, tree, root)
     ).grid(row=0, column=1, padx=5, pady=10)
    
    ctk.CTkButton(
        botones_frame,
         text='🗑️ Eliminar',
         command=lambda: btn_eliminar(vars_entrada, tree, root)
     ).grid(row=0, column=2, padx=5, pady=10)
    
    ctk.CTkButton(
        botones_frame,
         text='🫧 Limpiar',
         command=lambda: limpiar_campos(vars_entrada, root)
     ).grid(row=0, column=3, padx=5, pady=10)
    
    
    
    cargar_usuarios(tree) 
    return root
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
# #TODO: 
# # * MANEJAR EL EVENTO DEL BOTON "BUSCAR" USUARIOS POR NOMBRE: OPERACION CRUD
# def btn_buscar(buscar_var, tree):
#     #& 1. Guardar el parametro, nombre digitado en el input.
#     nombre  =  buscar_var.get().strip()
#     if not nombre:
#         messagebox.showwarning('Advertencia', 'Ingrese un nombre para buscar.')
#         return
    
#     #& 2. Limpiamos la tabla antes de mostrar resultados, eliminando sus items.
#     # En *list desempaqueta sus elementos para pasarlos como argumentos individuales a la función tree.delete.
#     tree.delete(*tree.get_children()) # elimina todos los items de la tabla
    
#     #& 3. operacion CRUD buscar por nombre
#     exito, msg, usuarios = crud.buscar_por_nombre(nombre)
#     if exito :              #* Exito 
#         if not usuarios:    #⚠️ Pero sin usuarios
#             messagebox.showinfo('Busqueda', f'No se encontraron usuarios con el nombre "{nombre}".')
#             return
#         else:              #* ✅Exito con usuarios, lo insertamos en la tabla
#           for u in usuarios: 
#             tree.insert('', 'end', values=( #!INSERTAMOS EN TABLA == TREE
#                 u['id'],
#                 u['nombre'],
#                 u['edad'],
#                 u['email'],
#                 u.get('foto', ''),
#                 u['aceptacion'],
#                 'Mujer' if u['genero'] else 'Hombre' #EN VEZ DE "F", COLOCAR "H", DE HOMBRE
#             ))    
#     else:                   #! ❌Error
#         messagebox.showerror('Error', msg)



# #* MANEJAR EL EVENTO DEL BOTON "CREAR" NUEVO REGISTRO: IMPORTANTE VALIDACION + OPERACION CRUD
# def btn_crear(var_entrada, tree, root):
#     #!NO HAY ID
#     #& 1. crear el Dict "data", con los campos/valores SOLO del formulario
#     data = {k:v.get() for k, v in var_entrada.items() if k not in ('buscar')} 
#     data_filtrada = {k:v.get() for k, v in var_entrada.items() if k not in ('genero', 'foto', 'buscar')} 

#     #& 2. validar los datos antes de enviar a la BDD
#     valido, msg = validaciones.validar_usuario(**data_filtrada) 
#     if not valido:
#         messagebox.showerror('Error de Validación', msg)
#         return
   
#    #& 3. Creamos el usuario en la BDD
#     exito, msg, _ = crud.crear_usuario(**data)
#     if exito :
#         messagebox.showinfo('Éxito', msg)
#         limpiar_campos(var_entrada, root) 
#         root.after(100, lambda:cargar_usuarios(tree)) 
       
#     else:
#         messagebox.showerror('Error', msg)
# #TODO: 