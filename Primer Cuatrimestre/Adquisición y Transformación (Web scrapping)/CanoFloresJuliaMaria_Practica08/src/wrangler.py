import os
import json
import csv
import re
from datetime import datetime


def _cargar_diccionario(ruta):

    if os.path.exists(ruta):
        try:
            with open(ruta, "r", encoding="utf-8") as f:    #Abrir el fichero e intentar cargar el json
                data = json.load(f)
            return data     #Devolver el diccionario cargado
        except Exception as e:
            print(f"Error cargando diccionario {ruta}: {e}")    #Si hay error, lo reportamos
            return {}
    else:
        print(f"Diccionario no encontrado: {ruta}")
        return {}

def arreglar_parentesis(texto): # Arreglar paréntesis desbalanceados en un texto
    
    if not texto:
        return texto

    abiertos = texto.count("(")
    cerrados = texto.count(")")

    # Si faltan paréntesis de cierre → los añadimos al final
    if abiertos > cerrados:
        texto = texto + ")" * (abiertos - cerrados)

    return texto

def extraer_tipo_sociedad(nombre, mapa_sociedades): #Extraer el tipo de sociedad que está al final del nombre

    if not nombre:      # captura None, "", etc.
        return ""
    
    nombre = re.sub(r"\([^)]*\)", "", nombre).strip() #Eliminar cualquier texto entre paréntesis del nombre
    
    
    #Primero probamos los casos que contienen varias palabras especiales
    if "SOCIEDAD LIMITADA" in nombre.upper():  #Caso especial: si contiene "SOCIEDAD LIMITADA", devolvemos SL
        return "sociedad limitada"
    elif "SOCIEDAD RESPONSABILIDAD LIMITADA" in nombre.upper() or "SOCIEDAD DE RESPONSABILIDAD LIMITADA" in nombre.upper():  #Caso especial: si contiene "SOCIEDAD RESPONSABILIDAD LIMITADA", devolvemos SRL
        return "sociedad de responsabilidad limitada"
    elif "SOCIEDAD CIVIL" in nombre.upper():  #Caso especial: si contiene "SOCIEDAD CIVIL"
        return "sociedad civil"
    elif "SUCURSAL EN ESPAÑA" in nombre.upper():  #Caso especial: si contiene "SUCURSAL EN ESPAÑA"
        return "sucursal en españa" 
    elif "SL PROFESIONAL" in nombre.upper():  #Caso especial: si contiene "SL PROFESIONAL"
        return "sociedad limitada profesional"
    elif "SOCIETAT LIMITADA" in nombre.upper():  #Caso especial: si contiene "SOCIETAT LIMITADA"
        return "sociedad limitada"
    elif "AGRUPACION DE INTERES ECONOMICO" in nombre.upper():  #Caso especial: si contiene "AGRUPACION DE INTERES ECONOMICO"
        return "agrupación de interés económico"

    #Después cogemos todas las empresas cuya ultima palabra es el tipo de sociedad.
    palabras = nombre.strip().split() #Dividimos el nombre en palabras (separados por espacios)
    if not palabras:
        return ""

    ultimo = palabras[-1].upper().replace(".", "")  #Nos quedamos con la última palabra sin puntos y en mayúsculas
    return mapa_sociedades.get(ultimo, "").lower()  #Devolvemos el valor del diccionario o cadena vacía si no existe


def normalizar_fecha(fecha_raw):    #Pasar a tipo fecha DD-MM-YYYY

    if not fecha_raw:      # captura None, "", etc.
        return ""

    texto = fecha_raw.strip()

    try:
        dt = datetime.strptime(texto, "%d.%m.%y")
        return dt.strftime("%d-%m-%Y")  #Devolvemos en formato DD-MM-YYYY
    except ValueError:  # Si no encaja el formato esperado
        return ""


def normalizar_capital(capital_raw): #Convertir de string a int. 

    if not capital_raw:      # captura None, "", etc.
        return ""

    parte_entera = capital_raw.split(",")[0]    #Nos quedamos con la parte entera (antes de la coma)

    m = re.search(r"([\d\.]+)", parte_entera)   #Buscamos el número 
    if not m:
        return ""

    num = m.group(1)          # '3.000'     (quitamos lo de Euros)
    num = num.replace(".", "")  # '3000'    (quitamos el punto)

    try:
        return int(num) #Devolvemos el número como entero
    except ValueError:
        return ""

def parsear_domicilio(domicilio_raw): #Devuelve tipo de vía, nombre de vía, número, ciudad y domicilio completo

    if not domicilio_raw:      # captura None, "", etc.
        return "", "", "", "", ""

    domicilio = arreglar_parentesis(domicilio_raw.strip())  # Limpiar espacios y arreglar paréntesis

# ----------- Extraer ciudad  -----------
    ciudad = ""

    # Buscar el último paréntesis de cierre
    idx_close = domicilio.rfind(")")
    if idx_close != -1:

        # Buscar el paréntesis de apertura asociado usando balanceo   -> Puede haber paréntsis anidados
        balance = 0                                                    # Ej: "CALLE EJEMPLO 123 (BARRIO CENTRAL (EL))"             
        idx_open = None
        for i in range(idx_close, -1, -1):
            if domicilio[i] == ")":
                balance += 1
            elif domicilio[i] == "(":
                balance -= 1
                if balance == 0:
                    idx_open = i
                    break

        if idx_open is not None:
            ciudad_raw = domicilio[idx_open + 1:idx_close].strip() # Ciudad exacta respetando paréntesis anidados

            domicilio_sin_ciudad = domicilio[:idx_open].rstrip(" ,.-") # Quitar la parte de la ciudad del domicilio entero

            m2 = re.match(r"^(.*)\s+\(([^()]+)\)$", ciudad_raw) # Detectar artículo interno: "NOMBRE (EL)" → "el nombre"
            if m2:
                nombre = m2.group(1).strip()    #Nombre sin artículo
                articulo = m2.group(2).strip()  #Artículo interno
                ciudad = f"{articulo} {nombre}".lower() # Ciudad con artículo al principio
            else:
                ciudad = ciudad_raw.lower() # Ciudad sin artículo
        else:
            domicilio_sin_ciudad = domicilio 
    else:
        domicilio_sin_ciudad = domicilio 
    # ----------- Extraer tipo de vía -----------
    tipo_raw = ""
    resto = domicilio_sin_ciudad

    # Tipo de vía al principio: C/, CALLE, AVDA, PTDA, etc.
    m_via = re.match(r"^([A-Za-zÁÉÍÓÚÜÑ/\.]+)\s+(.*)$", domicilio_sin_ciudad)
    if m_via:
        tipo_raw = m_via.group(1) #Tipo de via, primera palabra del domicilio
        resto = m_via.group(2)  #Resto del domicilio sin el tipo de vía
    else:
        resto = domicilio_sin_ciudad

    # ----------- Extraer nombre de vía y número -----------

    numero = ""
    nombre_via = resto

    # 1) Buscar patrones del tipo NUM.11, NUM 11, NÚMERO20, Número 20, etc.
    patron_num_tag = re.search(
        r"(?i)\bN[UÚ]M(?:\.|ERO\.?)?\s*(\d+)",  # captura el número después de NUM/NUMERO/NÚMERO
        resto
    )

    if patron_num_tag:
        numero = patron_num_tag.group(1)    #Dígitos después de NUM/NUMERO
        nombre_via = resto[:patron_num_tag.start()].strip(" ,.-") # Nombre de vía = todo lo que hay antes de NUM/NUMERO
    else:
        # Si no hay NUM/NUMERO, buscamos el primer entero en el texto, evitando códigos postales
        m_num_simple = re.search(r"(.+?)\s+(\d+)\b", resto)
        if m_num_simple:
            cand_num = m_num_simple.group(2)
            if len(cand_num) <= 4: # Si tiene 4 o menos dígitos, lo tomamos como número
                nombre_via = m_num_simple.group(1).strip(" ,.-")
                numero = cand_num
            else:   # Si tiene 5 dígitos, lo ignoramos porque es un código postal
                nombre_via = resto


    # Quitar 's/n', 's/nº', etc. del FINAL del nombre de vía
    nombre_via = re.sub(
        r"[ ,\-]*\bs[\s./-]*n(?:º|\.)?(?:\s+\d{5})?\s*$",
        "",
        nombre_via,
        flags=re.IGNORECASE,
    )
    
    # Quitar variantes de 's/n' aunque NO estén al final
    nombre_via = re.sub(
        r"[ ,\-]*\bs[\s./-]*n\b",
        "",
        nombre_via,
        flags=re.IGNORECASE,
    )
    
    nombre_via = nombre_via.strip(" ,.-").lower()

    return tipo_raw, nombre_via, numero, ciudad, domicilio


# ----------------------------------------------------------------------
# Función principal de wrangler: directorio con muchos JSON -> CSV
# ----------------------------------------------------------------------
def wrangler_directorio_json(directorio_json, assets_dir="assets"):
    """
    Lee JSONs generados por el crawler y crea un CSV con todas las
    CONSTITUCIONES.

    - Si `directorio_json` es una carpeta tipo `json_YYYYMMDD`, procesa
      directamente los JSON de esa carpeta.

    - Si `directorio_json` es la carpeta padre (por ejemplo `crawler`)
      recorre todas las subcarpetas `json_YYYYMMDD` y procesa todos los
      JSON que contienen.
    """

    if not os.path.isdir(directorio_json):  #Verificamos que el directorio existe
        print(f"La carpeta {directorio_json} no existe o no es un directorio.")
        return

    # ------------------ detectar si es carpeta padre (crawler) o ya json_YYYYMMDD ------------------
    entries = sorted(os.listdir(directorio_json))

    subdirs_json = [
        os.path.join(directorio_json, d)
        for d in entries
        if os.path.isdir(os.path.join(directorio_json, d))
        and re.match(r"json_\d{8}$", d)
    ]

    #Si hay subdirectorios json_YYYYMMDD, los procesamos todos iterando sobre ellos
    if subdirs_json:
        directorios_a_recorrer = subdirs_json
        nombre_carpeta_salida = os.path.basename(os.path.normpath(directorio_json))
    else: # Le pasamos directamente una carpeta json_YYYYMMDD
        directorios_a_recorrer = [directorio_json]
        nombre_carpeta_salida = os.path.basename(os.path.normpath(directorio_json))

    # ------------------ cargar diccionarios auxiliares ------------------
    tipos_soc_path = os.path.join(assets_dir, "tipos_sociedad.json")
    tipos_via_path = os.path.join(assets_dir, "tipos_via.json")

    dicc_sociedades = _cargar_diccionario(tipos_soc_path)
    dicc_vias_raw= _cargar_diccionario(tipos_via_path)
    dicc_vias = {
        k.upper().replace(".", "").strip("/"): v
        for k, v in dicc_vias_raw.items()
    }

    # ------------------ preparar CSV de salida ------------------
    output_dir = os.path.join("data", "outputs", "wrangler")    #Carpeta de salida
    os.makedirs(output_dir, exist_ok=True)  #Crear carpeta si no existe

    csv_path = os.path.join(output_dir, f"constituciones_{nombre_carpeta_salida}.csv")  #Ruta del CSV de salida

    cabeceras = [
        "Nombre",
        "TipoDeSociedad",
        "ComienzoDeOperaciones",
        "CapitalSocial",
        "DomicilioCompleto",
        "TipoDeVia",
        "NombreDeVia",
        "Numero",
        "Ciudad",
        "Provincia",
    ]

    filas = []

    # ------------------ recorrer todos los directorios a procesar ------------------
    for dir_json in directorios_a_recorrer:
        print(f"Procesando carpeta de JSON: {dir_json}")

        for nombre_fichero in sorted(os.listdir(dir_json)):
            if not nombre_fichero.lower().endswith(".json"):
                continue

            ruta_json = os.path.join(dir_json, nombre_fichero)

            try:
                with open(ruta_json, "r", encoding="utf-8") as f: #Abrir el fichero JSON
                    datos_pdf = json.load(f)  # lista de dicts
            except Exception as e:
                print(f"Error leyendo {ruta_json}: {e}")
                continue

            # ------------------ procesar cada entrada del JSON ------------------
            for entrada in datos_pdf:
                # Solo nos fijamos en actos de Constitución
                if entrada.get("Acto legal") != "Constitución":
                    continue

                nombre = entrada.get("Nombre", "").strip()
                provincia_raw = entrada.get("Provincia", "")
                provincia = provincia_raw.strip().lower() if provincia_raw else ""  #en minúsculas

                # Tipo de sociedad (SL, SA, etc)
                tipo_soc = extraer_tipo_sociedad(nombre, dicc_sociedades)

                # Fecha de comienzo de operaciones
                comienzo_raw = entrada.get("Comienzo de operaciones")
                comienzo_norm = normalizar_fecha(comienzo_raw)

                # Capital social
                capital_raw = entrada.get("Capital")
                capital_norm = normalizar_capital(capital_raw)

                # Domicilio
                domicilio_raw = entrada.get("Domicilio")
                tipo_raw, nombre_via, numero, ciudad, domicilio_completo = parsear_domicilio(domicilio_raw)

                # Normalizar tipo de vía
                clave_via = tipo_raw.upper().replace(".", "").strip("/")
                tipo_via = dicc_vias.get(clave_via, "")
                
                # Si NO hay tipo_via pero sí hay tipo_raw, lo incorporamos al nombre de la vía
                if not tipo_via and tipo_raw:
                    if nombre_via:
                        nombre_via = f"{tipo_raw} {nombre_via}".strip().lower()
                    else:
                        nombre_via = tipo_raw.strip().lower()

                fila = {
                    "Nombre": nombre,
                    "TipoDeSociedad": tipo_soc,
                    "ComienzoDeOperaciones": comienzo_norm,
                    "CapitalSocial": capital_norm,
                    "DomicilioCompleto": domicilio_completo,
                    "TipoDeVia": tipo_via,
                    "NombreDeVia": nombre_via,
                    "Numero": numero,
                    "Ciudad": ciudad,
                    "Provincia": provincia,
                }
                filas.append(fila)

    # ------------------ escribir CSV ------------------
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=cabeceras)
        writer.writeheader()
        for fila in filas:
            writer.writerow(fila)   #Escribir cada fila en el CSV

    print(f"CSV creado en: {csv_path}")
    return csv_path