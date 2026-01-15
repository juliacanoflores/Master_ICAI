from datetime import datetime
from bs4 import BeautifulSoup
import requests
import os


def convertir_yyyymmdd(fecha):
    if isinstance(fecha, (datetime)):
        return fecha.strftime("%Y%m%d") #Convertimos la fecha en el string para el nombre del archivo. 


def procesar_fecha(fecha):  #Creamos una función para procesar fechas, en el caso de que nos metan muchas a la vez
    anio = fecha.strftime("%Y") #Dividimos el año
    mes = fecha.strftime("%m")  #El mes
    dia = fecha.strftime("%d")  #Y el día

    url_con_fecha = f"https://www.boe.es/borme/dias/{anio}/{mes}/{dia}/" #Para meterlo en la URL. 

    resp = requests.get(url_con_fecha)  #Hacemos una llamada a la URL 
    if resp.status_code != 200: #Comprobamos que exista información para ese día
        print("No existe BORME para ese día.") #Si no, lo reportamos y paramos la ejecución
        return []   #No devolvemos nada

    soup = BeautifulSoup(resp.text, "html.parser")  #Utilizamos beautifulsoup para poder encontrar elementos en la web

    div_sumario = soup.find("div", class_="sumario")    #Encontramos el apartado de Sección Primera, Empresarios

    resultados = []
    if div_sumario:
        ul = div_sumario.find("ul") #Y buscamos la primera lista que nos aparece, que es la de Actos inscritos por provincia
        
        bloques = ul.find_all("li", class_="dispo") #Cogemos todos los li, elementos de la lista. 
        
        for bloque in bloques:
            # ---- Extraer enlace PDF ----
            enlace_tag = bloque.find("a", href=True)    #Para obtener el enlace de descarga de cada PDF. 
            if enlace_tag:
                href = "https://www.boe.es" + enlace_tag["href"]    #Como son URL relativas, las completamos para que sean absolutas. 
            else:
                href = None
                
            if href.endswith("99.pdf"):
                continue  # Nos saltamos los enlaces que terminan en 99.pdf (índices)

            resultados.append(href) #Almacenamos todos los enlaces en la variable resultados. 

    return resultados   # Devolvemos los enlaces en vez de escribirlos aquí

#Caso en el que solo se introduzca una fecha
def spider_un_dia(entrada):
    try:
        fecha = datetime.strptime(entrada, "%Y%m%d")    #Se comprueba que pueda pasar a dato fecha
    except ValueError:
        print("El formato debe ser YYYYMMDD, ejemplo: 20250130")    #Sino reportamos el error y salimos de la función
        return

    resultados = procesar_fecha(fecha)  #Guardamos en resultados los enlaces de ese día.

    string_fecha = convertir_yyyymmdd(fecha)    #Convertimos a string para poder usarlo en la ruta. 
    nombre_archivo = f"data/outputs/spider/enlaces_{string_fecha}.txt"     #Almacenamos en el output

    os.makedirs("data/outputs/spider", exist_ok=True)  # Comprobamos que exista la carpeta outputs exista

    with open(nombre_archivo, "w", encoding="utf-8") as f:
        for enlace in resultados:
            if enlace:      
                f.write(enlace + "\n")  #Guardamos todos los enlaces de descarga en el local. 

    print(f"\nSe ha guardado el archivo: {nombre_archivo}") #Se indica que se ha guardado el archivo correctamente. 

#Caso en el que se introduce un fichero con fechas
def spider_desde_fichero(ruta_txt):
    if not os.path.exists(ruta_txt):    #Comprobamos que exista el fichero que nos han pasado por parámetro
        print(f"No existe el archivo: {ruta_txt}")  #Si no existe el fichero, lo reportamos
        return  # Y salimos de la ejecución. 

    with open(ruta_txt, "r", encoding="utf-8") as f:    #Abrimos el archivo
        fechas = f.readlines()                          #Cogemos todas las fechas

    for fecha_archivo in fechas:    #Recorremos las fechas
        if fecha_archivo.strip():   
            fecha_archivo = fecha_archivo.strip()
            formatos = ["%Y%m%d", "%Y-%m-%d", "%Y/%m/%d"]   #Probamos con distintos formatos (nos pueden introducir distintos formatos en el fichero de txt)
            
            fecha = None
            for formato in formatos: 
                try:
                    fecha = datetime.strptime(fecha_archivo, formato)   #Probamos cada formato y pasamos a tipo fecha
                    break
                except ValueError:
                    pass

            if fecha is None:   #Si sigue estando a None, es porque no se ha introducido un formato válido
                print(f"Se ha introducido una fecha inválida: {fecha_archivo}") #Reportamos el error
                continue     # No se procesa esa, pero seguimos con las demás
            else: 
                resultados = procesar_fecha(fecha)  #Procesamos la fecha y cogemos los enlaces de descarga

                string_fecha = convertir_yyyymmdd(fecha)    #Convertimos la fecha a string
                nombre_archivo = f"data/outputs/spider/enlaces_{string_fecha}.txt" #Guardamos el fichero en outputs

                os.makedirs("data/outputs/spider", exist_ok=True)  #Comprobamos que la carpeta exista.

                with open(nombre_archivo, "w", encoding="utf-8") as f:
                    for enlace in resultados:
                        if enlace:
                            f.write(enlace + "\n")  #Escribimos el archivo en la ruta anterior. 

                print(f"Se ha guardado el archivo: {nombre_archivo}") #Informamos que se ha guardado el archivo. 

