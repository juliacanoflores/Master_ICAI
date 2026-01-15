import os
import pdfplumber
import re
import json

#------REGEXs------------------

#regex para identificar cuando empieza una nueva empresa. 
empresa_patron = re.compile(r"^\d{6} - .+")

#regex para identificar el texto lateral    
lateral_patron = re.compile(
    r"\d{2}-\d{3}-\d{4}-[A-Z]-EMROB\s*:evc.*?elbacifireV\s*",
    re.IGNORECASE | re.DOTALL
)

#regex para identificar la cabecera. 
cabecera_patron = re.compile(
    r"BOLET[IÍ]N OFICIAL DEL REGISTRO MERCANTIL.*?Pág\.[^0-9]*\d[\d\s]*",
    re.IGNORECASE | re.DOTALL
)

#regex para identificar el pie de la última página. 
pie_patron = re.compile(
    r"https://www\.boe\.es.*?ISSN:\s*\d{4}-\d{4}",
    re.IGNORECASE
)

#regex que divide el parrafo de Constitución en la información que queremos. 
patron_constitucion = re.compile(   
    r"Comienzo de operaciones:\s*(?P<comienzo>.*?)\s*"
    r"Objeto social:\s*(?P<objeto>.*?)\s*"
    r"Domicilio:\s*(?P<domicilio>.*?)\s*"
    r"(?:Capital|Patrimonio del fondo):\s*(?P<capital>.*?Euros)",
    re.IGNORECASE | re.DOTALL
)

#---------FUNCIONES ADICIONALES -----------------

def limpiar_texto(parrafo):
    lineas = parrafo.splitlines()
    if not lineas:
        return ""

    # Primera línea: "123456 - NOMBRE EMPRESA SL."
    primera = lineas[0].strip()

    # El resto del párrafo (puede ocupar varias líneas)
    resto_bruto = "\n".join(lineas[1:])
    
    

    # Limpiamos sólo el resto (lateral, cabecera, pie, espacios…)
    resto = lateral_patron.sub(" ", resto_bruto)
    resto = cabecera_patron.sub(" ", resto)
    resto = pie_patron.sub(" ", resto)
    resto = " ".join(resto.splitlines())      # unir resto en una sola línea
    resto = re.sub(r"\s+", " ", resto)
    resto = resto.strip()

    # Devolvemos primera línea separada del resto por un salto de línea
    if resto:
        return primera + "\n" + resto
    else:
        return primera

#Devuelve un diccionario con la información de un acto de Constitución
def constitucion_json(nombre_emp, id_emp, acto, resto, provincia=None): 
    #Vamos a guardar los siguientes datos de un acto de constitución
    datos = {
        "Nombre": nombre_emp,
        "Id": id_emp,
        "Acto legal": acto,
        "Comienzo de operaciones": None,
        "Objeto social": None,
        "Domicilio": None,
        "Capital": None,
        "Provincia": provincia
    }

    #Aplicamos el regex de los campos al resto del párrafo a evaluar. 
    m_campos = patron_constitucion.search(resto)
    if m_campos:
        datos["Comienzo de operaciones"] = m_campos.group("comienzo").strip(" .")   #Asignamos la información a los campos vacíos. 
        datos["Objeto social"] = m_campos.group("objeto").strip(" .")
        datos["Domicilio"] = m_campos.group("domicilio").strip(" .")
        datos["Capital"] = m_campos.group("capital").strip(" .")
        
    return datos

#Devuelve un diccionario con la información de un acto de Extinción
def extincion_json(nombre_emp, id_emp, acto, resto, provincia=None): 
    # Para Extinción: solo Nombre, Id, Acto legal y Disolución (si existe)
    datos = {
        "Nombre": nombre_emp,
        "Id": id_emp,
        "Acto legal": acto,
        "Disolución": None,
        "Provincia": provincia
    }

    #regex que busca la primera palabra después de disolución.
    m_dis = re.search(r"(?i)Disoluci[oó]n\.\s*([A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+)",resto)
    
    #Si no aparece la disolución, se deja vacío. 
    if m_dis:
        datos["Disolución"] = m_dis.group(1)
        
    return datos

#Busca la línea 'Actos inscritos' y devuelve la primera línea no vacía que haya después (la provincia).
def extraer_provincia(texto_total):
    lineas = [l.strip() for l in texto_total.splitlines()] #Divide todo el texto en líneas. 

    provincia = None
    for i, linea in enumerate(lineas):
        if re.fullmatch(r"(?i)Actos inscritos", linea): #Encontrar la linea 'Actos inscritos'
            j = i + 1 
            while j < len(lineas) and not lineas[j].strip():    # Buscar la siguiente línea no vacía
                j += 1
            if j < len(lineas):
                provincia = lineas[j].strip()
            break

    return provincia    #Devolver la provincia. 


#-------------FUNCIONES PRINCIPALES ---------------------

#Almacena un json con la información limpia y seleccionada del PDF pasado por parámetro. 
def crawler_un_pdf(filepath, ruta_destino=None):   #Recibe por parámetro un fichero pdf
    
    if not os.path.exists(filepath):    #Comprueba que exista el fichero
        print(f"No existe el archivo PDF: {filepath}")  #Si no existe, reporta el error.
        return  #Y sale de la función

    texto_total = ""
    with pdfplumber.open(filepath) as pdf:  #Abre el PDF
        for page in pdf.pages:  #Itera sobre las páginas del PDF
            texto = page.extract_text() #Extrae todo el texto de esa página
            if texto:   #Si tiene texto
                texto_total += texto + "\n" #Añade el texto de cada página a una variable donde vamos a almacenar todo el texto de todo el PDF. 

    empresas = []   #Lista con los párrafos de las distintas empresas
    parrafo_actual = [] #Lista donde se están almacenando las líneas del párrafo de una misma empresa
    dentro_empresa = False  #Variable que determina cuando cambiamos de una empresa a otra    

    #En este bucle vamos a ir leyendo todo el documento PDF y cuando identifiquemos una empresa con el regex, vamos a ir rellenando su parrafo
    #hasta que identifiquemos el final del párrafo (inicio de la siguiente empresa) y lo guardemos entero en la lista empresas.  
    
    for linea in texto_total.splitlines():  #Separamos todo el texto total del PDF en líneas y vamos a ir analizándolas una a una. 
        linea_limpia = linea.strip()    #Limpiamos los espacios para no tener espacios extra. 
        
        if empresa_patron.match(linea_limpia): #Cuando encontremos una nueva empresa
            if parrafo_actual:  #Si tenemos un párrafo completo. 
                texto_limpio = limpiar_texto("\n".join(parrafo_actual)) #Lo limpiamos de caracteres sobrantes, cabecera, texto lateral y pie de pagina. 
                empresas.append(texto_limpio)   #Añadimos el párrafo a la lista empresas. 
            parrafo_actual = [linea_limpia] #Inicializamos la variable a una lista con únicamente la nueva línea de la nueva empresa. 
            dentro_empresa = True
        elif dentro_empresa:    #Si estamos dentro del mismo párrafo de la empresa
            parrafo_actual.append(linea_limpia) #Vamos completando el párrafo línea a línea

    # Último bloque pendiente
    if parrafo_actual:
        texto_limpio = limpiar_texto("\n".join(parrafo_actual)) #Lo limpiamos
        empresas.append(texto_limpio)   #Lo añadimos

    # Solo queremos guardar aquellas empresas que contengan Constitución o Extinción
    empresas_filtradas = [
        e for e in empresas
        if "Constitución" in e or "Extinción" in e
    ]


    #-------- Formatear a json ----------------

    empresas_json = []
    
    provincia = extraer_provincia(texto_total)  #Extraemos la provincia del texto total del PDF

    #Recorrer los párrafos de todas las empresas
    for parrafo in empresas_filtradas:
        
         # Separa primera línea (id + nombre) del resto usando el salto de línea
        lineas = parrafo.split("\n", 1)
        cabecera = lineas[0].strip()
        resto = lineas[1].strip() if len(lineas) > 1 else ""

        # regex solo sobre la cabecera
        m = re.match(r"^(\d{6})\s*-\s*(.+)$", cabecera)
        if not m:
            continue

        id_emp = m.group(1)
        nombre_emp = m.group(2).strip()#el resto del párrafo

        #Detectar acto legal
        acto = None

        if "Constitución" in resto and "Extinción" in resto:
            acto = "Ambos"      #Puede suceder que estén ambos en el mismo párrafo
        elif "Constitución" in resto: 
            acto = "Constitución"
            resto = re.sub(r"(?i)\bConstitución\.\s*", "", resto, count=1).strip()  #Quitamos el acto para dejar limpio para aplicar el regex posteriormente
        elif "Extinción" in resto: 
            acto = "Extinción"
        else:
            continue
        
        #Añadimos un diccionario por cada acto. 
        if acto == "Constitución":             
            datos = constitucion_json(nombre_emp, id_emp, acto, resto, provincia)
            empresas_json.append(datos)
        elif acto == "Extinción":   
            datos = extincion_json(nombre_emp, id_emp, acto, resto, provincia)
            empresas_json.append(datos)
        elif acto == "Ambos":   #Introducimos dos diccionarios, uno para el acto de constitución y otro para el de extinción. 
            datos = constitucion_json(nombre_emp, id_emp, acto, resto, provincia)
            empresas_json.append(datos)
            datos2 = extincion_json(nombre_emp, id_emp, acto, resto, provincia)
            empresas_json.append(datos2)

   
   #------- Guardar el fichero ---------------
    
    if not ruta_destino: 
        ruta_destino = os.path.join("data", "outputs", "crawler")
        os.makedirs(ruta_destino, exist_ok=True)  # Crea la ruta si no existe
    
    
    nombre_pdf = os.path.splitext(os.path.basename(filepath))[0]    #Cogemos el nombre del pdf que estamos analizando
    ruta_destino = os.path.join(ruta_destino, f"{nombre_pdf}.json")    #Lo utilizamos para dar nombre al nuevo json

    with open(ruta_destino, "w", encoding="utf-8") as f:
        json.dump(empresas_json, f, ensure_ascii=False, indent=4)   #Guardamos el fichero en local

    print(f"Guardado JSON en: {ruta_destino}")   #Informamos de que se ha guardado correctamente

#Recorre una carpeta con PDFs y genera un JSON por cada PDF en 'data/outputs/crawler/json_YYYYMMDD'
def crawler_directorio(directorio):  
    if not os.path.isdir(directorio):   #Si no existe el directorio
        print(f"La carpeta {directorio} no existe o no es un directorio.")  #Reporta que no existe. 
        return

    # Nombre de la carpeta (esperamos algo como 'pdfs_20250606')
    nombre_carpeta = os.path.basename(os.path.normpath(directorio))
    m = re.match(r"pdfs_(\d{8})$", nombre_carpeta)  #regex que identifica el formato del nombre de la carpeta
    if not m:
        print(f"La carpeta {nombre_carpeta} no sigue el formato 'pdfs_YYYYMMDD'.")  #Debe de seguir ese naming convenction
        return

    fecha_str = m.group(1)  # 'YYYYMMDD'    #Para poder coger la fecha y crear una carpeta de output con la fecha. 

    # Carpeta de salida: data/outputs/crawler/json_YYYYMMDD
    output_dir = os.path.join("data", "outputs", "crawler", f"json_{fecha_str}")
    os.makedirs(output_dir, exist_ok=True)  #Si no existe la crea. 

    # Recorremos todos los PDFs de la carpeta
    for nombre_fichero in sorted(os.listdir(directorio)):
        if not nombre_fichero.lower().endswith(".pdf"): #Si no es un PDF pasa de largo
            continue

        ruta_pdf = os.path.join(directorio, nombre_fichero) #Cogemos la ruta del fichero uniendo el directorio con el nombre del fichero. 

        # Procesamos el PDF seleccionado. Saca los datos que necesitamos en formato JSON con la ruta especificada. 
        try:
            crawler_un_pdf(ruta_pdf, output_dir)
        except Exception as e:
            print(f"Error procesando {ruta_pdf}: {e}")
            continue
