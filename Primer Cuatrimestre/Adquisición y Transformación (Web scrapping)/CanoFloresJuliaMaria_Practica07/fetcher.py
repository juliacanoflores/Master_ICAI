from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from selenium.webdriver.chrome.options import Options
import pandas as pd
import chardet
import csv
import time
import os
import glob
import shutil

# ----------------- FASE A ------------------------ 
def fase_A():
    options = Options()

    #He añadido estas preferencias porque al descargar múltiples archivos, me bloqueaba las descargas y no podía cambiarlo desde google. 
    #Estas preferencias me permiten descargar múltiples archivos sin interrupción. 
    prefs = {
        "download.prompt_for_download": False,           # No preguntar antes de descargar
        "download.directory_upgrade": True,
        "download.default_directory": r"C:\Users\julia\Downloads",  # carpeta donde guardar
        "profile.default_content_settings.popups": 0,
        "profile.content_settings.exceptions.automatic_downloads.*.setting": 1  # Permitir descargas múltiples
    }

    options.add_experimental_option("prefs", prefs)

    driver = webdriver.Chrome(options=options)  #Lanzamos el Chrome driver

    # Cargamos URL
    url = "https://geoportalgasolineras.es/geoportal-instalaciones/Inicio"
    driver.get(url)
    #time.sleep(5)  # Esperamos a que cargue la página, ya no hace falta ya que esperamos a que se cargue.

    #He encontrado el id del loader haciendo F12 en la página. 
    LOADER_ID = "_ngcontent-ng-c820026246"

    #Esperar hasta que se haya cargado la página
    WebDriverWait(driver, 20).until(EC.invisibility_of_element_located((By.ID, LOADER_ID)))
    print("Loader desaparecido. Página lista para interactuar.")

    # Localiza el SELECT por su id y selecciona la opción EESS
    select_tipo_servicio = Select(driver.find_element(By.ID, "tipoBusqueda"))
    select_tipo_servicio.select_by_value("EESS")

    #Diesel renovable = 27
    select_carburante = Select(driver.find_element(By.ID, "tiposcombustible_select_id"))
    select_carburante.select_by_value("27")

    #Cogemos todos los id de las provincias
    select_prov = Select(driver.find_element(By.ID, "provincias_select_id"))

    #Hacemos una lista de diccionarios para tener el nombre de la provincia y el id. 
    id_provincias = [
        {"id": opt.get_attribute("value"), "provincia": opt.text.strip()}
        for opt in select_prov.options
        if opt.get_attribute("value")
    ]

    for provincia in id_provincias:
        provincia["provincia"] = provincia["provincia"].replace("/", "_")   #Hay varios nombres con / y eso no se puede poner en el nombre del archivo (caracter reservado para rutas)


    #Definir función para cuando no haya información disponible con los parámetros seleccionados. 
    def check_information_found():
        try:
            modalErrores = driver.find_element(By.CLASS_NAME, "modalErrores-content")
            if modalErrores.is_displayed():
                close_button = modalErrores.find_element(By.CLASS_NAME, "closeErrores")
                close_button.click()
                time.sleep(1)  # Esperamos a cerrar el modal 
                return False    #No hay información
        except:
            return True  # No hemos encontrado ningún modal, así que hay información que poder descargar. 

    for id_provincia in id_provincias: #Iterar por todas las provincias 
        select_provincia = Select(driver.find_element(By.ID, "provincias_select_id"))
        select_provincia.select_by_value(id_provincia["id"])

        # Localiza y haz clic en el botón Buscar
        boton_buscar = driver.find_element(By.ID, "botonBuscar")

        #Hacer click ignorando cualquier elemento que esté encima visualmente. Esto lo hago porque haciendolo normal, me daba un error. 
        driver.execute_script("arguments[0].click();", boton_buscar)

        #Esperar a que se haga la búsqueda
        time.sleep(3)
        
        if (check_information_found()):  #Hacemos esto porque me he dado cuenta de que el programa se paraba al no poder descargar nada por este modal. 
            #Descargar el archivo
            boton_descarga = driver.find_element(By.ID, "linkDescargaCSVEstaciones")
            driver.execute_script("arguments[0].click();", boton_descarga)

            print ("Fichero CSV descargado")

            #Paramos entre búsquedas para no tirar la página.
            time.sleep(2)

            #Definimos la ruta de la carpeta donde se descarga y la carpeta donde lo queremos almacenar. 
            carpeta_descargas = r"C:\Users\julia\Downloads"
            carpeta_destino = r"C:\Users\julia\OneDrive\Escritorio\ICAI\Primer Cuatri\Adquisición y Transformación\Prácticas\CanoFloresJuliaMaria_Practica07\outputs"
            # Buscar el archivo CSV más reciente en Descargas
            archivos_csv = glob.glob(os.path.join(carpeta_descargas, '*.csv'))
            if archivos_csv:
                archivo_mas_reciente = max(archivos_csv, key=os.path.getctime)
            
                # Crear el nombre nuevo, con el nombre de la provincia. 
                archivo_destino = os.path.join(carpeta_destino, f"output_{id_provincia["provincia"]}.csv")
                
                # Mover el archivo
                shutil.move(archivo_mas_reciente, archivo_destino)
                print(f"Archivo movido a: {archivo_destino}")
            else:
                print("No se encontró ningún archivo CSV descargado")

    # Cerramos driver
    driver.close()
 
# ----------------- FASE B ------------------------ 

def leer_archivo(path): #Esto lo he sacado de ChatGPT porque cuando he intentado sacar el fichero común, me aparecerían caracteres raros y no era tan sencillo establecer el encoding del fichero final. 
        # Intentar UTF-8-SIG → UTF-8 → Latin-1
        for enc in ["utf-8-sig", "utf-8", "latin1"]:
            try:
                with open(path, "r", encoding=enc, errors="strict") as f:
                    return f.read()
            except:
                continue
        # Fallback seguro
        with open(path, "r", encoding="latin1", errors="replace") as f: #Si no se ha asignado ninguno, le ponemos un encoding latin1 que sirve siempre. 
            return f.read()

def juntar_csv(carpeta_destino):
    fichero_destino = os.path.join(carpeta_destino, "csv_completo.csv") #El nombre que le vamos a poner al fichero final completo. 
    csv_files = glob.glob(os.path.join(carpeta_destino, "*.csv"))   #Vamos a recorrer toda la carpeta, cogiendo todos los csv. 

    info = []   #Aquí se van a almacenar todos los datos
    header = None   #Aquí se va a almacenar la cabecera

    for file in csv_files:
        contenido = leer_archivo(file).replace("\x83", "")  #Detectamos el encoding con la función anterior y quitamos ese caracter raro. 
        
        filas = list(csv.reader(contenido.splitlines()))    #Dividimos las filas por campos. No podemos utilizar el split(",") porque 

        if header is None:  #La cabecera se busca una vez
            header = filas[3]   #Está en la línea 4, índice 3. 

        datos = filas[4:] #Los datos están a partir de la línea 5. 
        info.extend(datos)  #Añadimos los datos a la lista. 

    df = pd.DataFrame(info, columns=header) #Creamos un dataframe porque permite combinar los datos y las cabeceras además de tener un método para pasar a csv, será más fácil. 

    # Exportar correctamente como UTF-8 BOM
    df.to_csv(fichero_destino, index=False, encoding="utf-8-sig")   #Guardamos el fichero csv en local. 

    print("CSV completo creado en:", fichero_destino)

def sacar_medias(carpeta_destino):
    csv_completo = os.path.join(carpeta_destino, "csv_completo.csv")    #Buscamos el fichero anteriormente generado. 
    resumen_provincias = os.path.join(carpeta_destino, "resumen_provincias.csv")        #Establecemos cómo se va a llamar el fichero final. 

    df = pd.read_csv(csv_completo, encoding="utf-8-sig") #Cargamos los datos en un Dataframe que nos va a permitir trabajar con groupby y estadisticas. 

    df["Precio"] = df["Precio"].astype(str).str.replace(",", ".").astype(float) #Como se utiliza las "","" para los decimales, tenemos que cambiarlo por el ""."" y pasarlo a tipo float. 
                                                                                #Si no aseguramos que el tipo de dato es numérico, no podremos realizar operaciones con el Precio. 
    # Agrupamos por provincia con group by ya que queremos reducir por provincia. 
    resumen = df.groupby("Provincia").agg(
        num_gasolineras=("Provincia", "count"),  #Hay una row por gasolinera, así que hacemos un count. 
        precio_medio=("Precio", "mean"),    #Media de precio.
        precio_min=("Precio", "min"),   #Precio mínimo. 
        precio_max=("Precio", "max")    #Precio máximo. 
    ).reset_index() #Pone el índice como una columna normal (hace que se muestre la Provincia)

    #Tras generar el fichero, he visto que tenían muchos decimales, así que redondeamos a 2 decimales. 
    resumen["precio_medio"] = resumen["precio_medio"].round(2)
    resumen["precio_min"] = resumen["precio_min"].round(2)
    resumen["precio_max"] = resumen["precio_max"].round(2)

    # Guardar CSV final
    resumen.to_csv(resumen_provincias, index=False, encoding="utf-8-sig")

def gasolineras_bc(carpeta_destino):
    csv_completo = os.path.join(carpeta_destino, "csv_completo.csv") #Cogemos otra vez el csv completo que generamos anteriormente. 
    gasolineras_bc = os.path.join(carpeta_destino, "gasolineras_barato_caro.csv") #Definimos la ruta del fichero destino. 

    df = pd.read_csv(csv_completo, encoding="utf-8-sig")     # Cargamos los datos en un Dataframe para una mayor facilidad de cómputo. 

    df["Precio"] = df["Precio"].astype(str).str.replace(",", ".").astype(float) #Volvemos a convertir el "Precio" a variable numérica float. 
  
    idx_min = df.groupby("Provincia")["Precio"].idxmin()    #Se cogen todos los índices de las filas de gasolineras con precio más barato
    idx_max = df.groupby("Provincia")["Precio"].idxmax()    #También todas las filas con gasolineras con precio más caro. 
    
    filas = []
    
    for idx in idx_min:     #Se recorren todos los índices de gasolineras baratas
        fila = df.loc[idx].copy()   #Cogemos la fila correspondiente y guardamos una copia. 
        fila["tipo"] = "barata"     #Añadimos el campo "tipo" con el valor "barata"
        filas.append(fila)          #Añadimos la fila barata al resultado final.

    for idx in idx_max:    #Hacemos el mismo procedimiento con las gasolineras caras. 
        fila = df.loc[idx].copy()
        fila["tipo"] = "cara"
        filas.append(fila)

    resultado = pd.DataFrame(filas) #Lo pasamos a Dataframe para poder seleccionar las columnas que queremos de forma sencilla.

    # Seleccionar columnas finales que queremos en nuestro fichero final. 
    columnas_finales = ["tipo","Provincia","Localidad","Dirección","Código postal","Toma de datos","Precio","Rótulo"]

    resultado_final = resultado[columnas_finales] #Filtramos por las columnas que queremos 

    # Guardar CSV final
    resultado_final.to_csv(gasolineras_bc, index=False, encoding="utf-8-sig")

    print("\nCSV generado en:", gasolineras_bc)


carpeta_destino = r"C:\Users\julia\OneDrive\Escritorio\ICAI\Primer Cuatri\Adquisición y Transformación\Prácticas\CanoFloresJuliaMaria_Practica07\outputs"


fase_A()
    
juntar_csv(carpeta_destino)
sacar_medias(carpeta_destino)    
gasolineras_bc(carpeta_destino)    
    

 
    
