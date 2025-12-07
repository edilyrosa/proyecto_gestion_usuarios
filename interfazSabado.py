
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
    
    #& 1. obtenemos la url del input foto parametro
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
    selection = tree.selection() # lista de items seleccionados, sera argumento para obtener los valores
    if not selection: return #!
    
    #& 2. obtener los VALORES del item-registro seleccionado
    try:
        valores = tree.item(selection[0], 'values') #valores del primer item seleccionado
        if not valores: return
        
        #& 3. Setteamos el valor del ID del usuario seleccionado y los demas campos en el formulario
        usuario_id_seleccionado = valores[0]
        vars_entrada['nombre'].set(valores[1])
        vars_entrada['edad'].set(valores[2])
        vars_entrada['email'].set(valores[3])
        vars_entrada['foto'].set(valores[4])
        vars_entrada['aceptacion'].set(str(valores[5]))
        vars_entrada['genero'].set(True if valores[6] == 'M' else False)
        
    except Exception as e:
        print(f'Error al seleccionar usuario: {e}')
        return
    
#* MANEJAR EL EVENTO DEL BOTON "CREAR" NUEVO REGISTRO: IMPORTANTE VALIDACION + OPERACION CRUD
def btn_crear(var_entrada, tree, root):
    #& 1. crear el Dict "data", con los campos/valores SOLO del formulario
    # Con v.get() pq es la forma de obtener los valores de las variables especiales de Tkinter
    data = {k:v.get() for k, v in var_entrada.items() if k not in ('buscar')} 
    data_filtrada = {k:v.get() for k, v in var_entrada.items() if k not in ('genero', 'foto', 'buscar')} 

    #& 2. validar los datos antes de enviar a la BDD
    valido, msg = validaciones.validar_usuario(**data_filtrada) # →(data['nombre'], data['edad'], ...])
    if not valido:
        messagebox.showerror('Error de Validación', msg)
        return
   
   #& 3. Creamos el usuario en la BDD
    exito, msg, _ = crud.crear_usuario(**data)
    if exito :
        messagebox.showinfo('Éxito', msg)
        limpiar_campos(var_entrada, root) # LIMPIA EL FORM
        root.after(100, lambda:cargar_usuarios(tree))  # LIMPIA LA TABLA, HACE UN GET DE LA BDD, INSERTA LOS USUARIOS EN LA TABLA
        # SIN lambda, la func cargar_usuarios(tree) se ejecutaria inmediatamente 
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
    data = {k:v.get() for k, v in var_entrada.items() if k not in ('buscar')} 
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
    else:
        messagebox.showerror('Error', msg)

#* MANEJAR EL EVENTO DEL BOTON "ACTUALIZAR" NUEVO REGISTRO: IMPORTANTE VALIDACION + OPERACION CRUD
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

# * MANEJAR EL EVENTO DEL BOTON "BUSCAR" USUARIOS POR NOMBRE: OPERACION CRUD
def btn_buscar(buscar_var, tree):
    #& 1. Guardar el parametro, nombre digitado en el input.
    nombre  =  buscar_var.get().strip()
    if not nombre:
        messagebox.showwarning('Advertencia', 'Ingrese un nombre para buscar.')
        return
    
    #& 2. Limpiamos la tabla antes de mostrar resultados, eliminando sus items.
    # En *list desempaqueta sus elementos para pasarlos como argumentos individuales a la función tree.delete.
    tree.delete(*tree.get_children()) # elimina todos los items de la tabla
    
    #& 3. operacion CRUD buscar por nombre
    exito, msg, usuarios = crud.buscar_por_nombre(nombre)
    if exito :              #* Exito 
        if not usuarios:    #⚠️ Pero sin usuarios
            messagebox.showinfo('Busqueda', f'No se encontraron usuarios con el nombre "{nombre}".')
            return
        else:              #* ✅Exito con usuarios, lo insertamos en la tabla
          for u in usuarios: 
            tree.insert('', 'end', values=(
                u['id'],
                u['nombre'],
                u['edad'],
                u['email'],
                u.get('foto', ''),
                u['aceptacion'],
                'M' if u['genero'] else 'H' #EN VEZ DE "F", COLOCAR "H", DE HOMBRE
            ))    
    else:                   #! ❌Error
        messagebox.showerror('Error', msg)
 

#* LIMPIA LA TABLA, HACE UN GET DE LA BDD, INSERTA LOS USUARIOS EN LA TABLA (EL TREE)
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
                'M' if u['genero'] else 'H' #EN VEZ DE "F", COLOCAR "H", DE HOMBRE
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
    
    #*2.  CREACION DEL MARCOS DERECHO (TABLA) ✅ YA LO TENEMOS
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
        text="👤 Datos del Usuario", 
        font=ctk.CTkFont(size=18, weight="bold"))
    form_title.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="ew") #de este a oteste, eje x
       
       #? ...ACA TODO LO DEMAS!!!!!!!!!!!🚀💪🏽
       #* 2. Frame de campos del formulario
    form_fields = ctk.CTkFrame(control_frame, fg_color="transparent")
    form_fields.grid(row=1, column=0, padx=20, pady=10, sticky="ew") #de este a oteste, eje x
    form_fields.grid_columnconfigure(0, weight=1) # col 0 con peso 1,
    form_fields.grid_columnconfigure(1, weight=3) # col 1 con peso 3, 
    # col 1, ocupa 3 veces más espacio que la 0, pq etiquetas ocupan menos espacio los campos de entrada.

    #* 3. Campos del formulario
    campos = ['Nombre:', 'Edad:', 'Email:', 'Foto URL:', 'Aceptación (0-100)%']
    variables = ['nombre', 'edad', 'email', 'foto', 'aceptacion']

    #* 4. Bucle para crear etiquetas y campos de entrada, con zip para hacerlo al mismo tiempo
    # zip() Recibe varios iterables, y los recorre. Se detiene cuando la secuencia más corta termina.
    for i, (campo, var) in enumerate(zip(campos, variables)):
        ctk.CTkLabel(form_fields, text=campo).grid(row=i, column=0, padx=5, pady=5, sticky="w") #* col 0
        ctk.CTkEntry(form_fields, textvariable=vars_entrada[var]).grid(row=i, column=1, padx=5, pady=5, sticky="ew") #* col 1

    #* 5. Radio buttons de género
    ctk.CTkLabel(form_fields, text="Género:").grid(row=5, column=0, padx=5, pady=5, sticky="w") #* col 0 con row 5
    frame_genero = ctk.CTkFrame(form_fields, fg_color="transparent")
    frame_genero.grid(row=5, column=1, sticky="w", padx=5, pady=5)
    ctk.CTkRadioButton(frame_genero, text="Masculino", variable=vars_entrada['genero'], 
                       value=True).pack(side="left")
    ctk.CTkRadioButton(frame_genero, text="Femenino", variable=vars_entrada['genero'], 
                       value=False).pack(side="left", padx=10)

    #* 6. Frame de foto
    foto_frame = ctk.CTkFrame(control_frame, corner_radius=10, fg_color="gray20")
    foto_frame.grid(row=2, column=0, padx=20, pady=10, sticky="ew")
    foto_frame.grid_columnconfigure(0, weight=1)
    
    #* labels dentro del frame gris de la foto
    ctk.CTkLabel(foto_frame, text="🖼️ Foto de Perfil", 
                 font=ctk.CTkFont(size=14, weight="bold")).grid(row=0, column=0, pady=(5, 0))
    
    foto_label = ctk.CTkLabel(foto_frame, text="Sin Imagen", compound="top", height=150)
    foto_label.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")
    
    #* 7. Guardar referencia global
    foto_label_global = foto_label
    
    #* 8.Función para actualizar la foto cuando cambie el valor en el input
    def on_foto_change(*args): # *args q la func puede recibir "n" argumentos, todos agrupados en una tupla llamada args
        # sin "*args" El callback no podrá recibir los tres argumentos que trace_add le envía, 
        # y Python lanzará un error cuando cambie la variable.
        actualizar_foto(vars_entrada['foto'], foto_label)
        # al evento escribir sobre el input (una URL nueva), cambiara la foto, ejecutando la función manejadora on_foto_change
    vars_entrada['foto'].trace_add('write', on_foto_change)
        # trace_add necesita es una función que se ejecute CUANDO la variable cambie, debes ser una func que no reciba argumentos.
    

    #* 10. Frame de botones:               ✅ YA LO TENEMOS
    botones_frame = ctk.CTkFrame(control_frame, fg_color="transparent")
    botones_frame.grid(row=3, column=0, padx=20, pady=10, sticky="ew")
    for i in range(4):
        botones_frame.grid_columnconfigure(i, weight=1)

    #* ========== Panel derecho - Búsqueda ========== 🚀HAY QUE HACER LOS BOTONES ABAJO
    busqueda_frame = ctk.CTkFrame(result_frame, corner_radius=10)
    busqueda_frame.grid(row=0, column=0, padx=10, pady=(20, 10), sticky="ew")
    busqueda_frame.grid_columnconfigure(1, weight=1)
    
    ctk.CTkLabel(busqueda_frame, text="🔍 Buscar Nombre:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
    ctk.CTkEntry(busqueda_frame, textvariable=vars_entrada['buscar']).grid(row=0, column=1, padx=5, pady=10, sticky="ew")
    
    #* 11 Título de la tabla
    ctk.CTkLabel(result_frame, text="📋 Listado de Usuarios", 
                 font=ctk.CTkFont(size=18, weight="bold")).grid(row=1, column=0, padx=10, pady=5, sticky="w")
#TODO


    #* cuadro de la tabla ✅ YA LO TENEMOS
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
    
#TODO
    #* 3. Scrollbar: Dentro del frame de la tabla
    scroll = ctk.CTkScrollbar(tabla_frame, command=tree.yview) # scroll para la tree en el eje "y"
    tree.configure(yscrollcommand=scroll.set) #Actualiza visualmente la tabla al hacer scroll
    #* 4. Posicionamiento de la tabla y scroll en celdas de padre
    scroll.grid(row=0, column=1,sticky='ns') #? celda [0,1] se expande
#TODO
    tree.grid(row=0, column=0,sticky='nsew') #? celda [0,0] se expande
    
    #* 5. Poner la TABLA como oyente del Evento selección: 
    # reacciona cada vez que cambia la selección de filas en la tabla.
    tree.bind('<<TreeviewSelect>>', lambda e: seleccionar_usuario(tree, vars_entrada)) 
    # <<TreeviewSelect>> es evento de seleccionar o clic en una fila
    # .bind() asocia el evento con una función que se ejecutará al ocurrir el evento.
    # lambda evita la ejecución inmediata 

# TODO: ACA
        #* ========== Botones: para 2 contenedores padres distintos=============================
        # 1. busqueda_frame (buscar, todos) 
        # 2. botones_frame (crear, actualiza, eliminar, limpiar)
    #!    NO PODEMOS HACER LOS BOTONES ANTES DE HACER SUS PADRES CONTENEDORES
    # La posición en una grilla (grid) mediante fila (row), columna (column), y espaciados (padx, pady).
    ctk.CTkButton(
            busqueda_frame, 
            text="Buscar",     # text, el texto que se muestra: "Buscar", "Todos", "Crear", etc.
            #*→ (lo digitado en input, la tabla (la limpia y llena con res))
            command=lambda: btn_buscar(vars_entrada['buscar'], tree) # command asocia la funcion manejadora
        ).grid(row=0, column=2, padx=5, pady=10)
    
   
    ctk.CTkButton(
            busqueda_frame, 
            text="📋 Todos", 
            #* → LIMPIA LA TABLA, HACE UN GET DE LA BDD, INSERTA LOS USUARIOS EN LA TABLA
            command=lambda: cargar_usuarios(tree) 
        ).grid(row=0, column=3, padx=5, pady=10)

    ctk.CTkButton(
            botones_frame, 
            text="➕ Crear", 
            command=lambda: btn_crear(vars_entrada, tree, root) 
        ).grid(row=0, column=0, padx=5, pady=5, sticky="ew")
    
    ctk.CTkButton(
        botones_frame, 
        text="✏️ Actualizar", 
        command=lambda: btn_actualizar(vars_entrada, tree, root)
        ).grid(row=0, column=1, padx=5, pady=5, sticky="ew")
    
    ctk.CTkButton(
            botones_frame, 
            text="🗑️ Eliminar", 
            command=lambda: btn_eliminar(vars_entrada, tree, root)
        ).grid(row=0, column=2, padx=5, pady=5, sticky="ew")
    
    ctk.CTkButton(
            botones_frame, 
            text="🔄 Limpiar", 
            command=lambda: limpiar_campos(vars_entrada, root)
        ).grid(row=0, column=3, padx=5, pady=5, sticky="ew")
#TODO
    cargar_usuarios(tree) #* → ✅ YA LO TIENES, FINAL
#TODO  
    return root
    
    