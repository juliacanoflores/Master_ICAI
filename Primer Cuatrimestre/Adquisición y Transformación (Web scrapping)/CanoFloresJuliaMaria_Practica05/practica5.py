import requests
from bs4 import BeautifulSoup
import time
import re
import json

def convert_number(val):
    try:
        return int(val)  
    except ValueError:  #Si no era int, sale un ValueError, intenta convertir a float. 
        try:
            return float(val)  
        except ValueError:      #Si tampoco es float, es porque es string. 
            return val


url = "https://en.wikipedia.org/wiki/Comillas_Pontifical_University"
headers = { "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36"}
response = requests.get(url, headers=headers)
time.sleep(1)   #Esperar después de una petición

soup = BeautifulSoup(response.content, "html.parser")

target_tables = soup.find_all("table", class_="infobox vcard")      #Sacar las tablas con esa clase. 
table = target_tables[0]                                            #Cogemos la primera tabla (0), que es la que estamos analizando. 

headers = [th.get_text(strip=True) for th in table.find_all("th")]      # Extraer cabeceras de la tabla
data = [td.get_text(strip=False) for td in table.find_all("td")]        # Extraer los datos que corresponden con cada cabecera

#LIMPIAR DATOS

data_clean = [i.replace('\xa0', ' ') for i in data]                     #Limpiamos caracteres "raros" de las dos listas
headers_clean = [i.replace('\xa0', ' ') for i in headers]

data_clean = [re.sub(r'\[.*?\]', '', i) for i in data_clean]            #Quitamos las referencias de Wikipedia [*]
data_clean = [re.sub(r"(?<=\d),(?=\d)", "", i) for i in data_clean]     #Quitamos las comas entre dígitos (lo hace Wikipedia para expresar miles). 


#ADAPTAR LAS HEADERS Y DATOS CON LO QUE NOS PIDEN

real_headers = [i.lower() for i in headers_clean]                 #Nos faltan algunas cabeceras que no están especificadas en la tabla, las añadimos a mano. 
real_headers.insert(0, "motto_latin")
real_headers.insert(0, "seal")
real_headers.append("logo")
real_headers[2] = "motto_spanish"
real_headers[3] = "motto_english"
real_headers[6] = "religious_affiliation"
real_headers[8] = "vice_chancellor"

real_data = data_clean                        #Quitamos el primero y el último que es información que no nos encaja con las headers. 
real_data.pop(0)
real_data.pop(len(real_data)-1)

#URL DE IMÁGENES

seal_td = table.find("td", class_="infobox-image")      #Sacamos la primera imagen y almacenamos la URL en una variable 
img_tag = seal_td.find("img")
img_url = "https:" + img_tag["src"]

logo_td = table.find_all("td", class_="infobox-full-data")  #Identificamos varios td con esa clase, nos interesa el segundo. 
logo_tag = logo_td[1].find("img")
logo_url = "https:" + logo_tag["src"]                       #Obtenemos la URL del logo

#METER URL EN LOS DATOS
 
real_data[0] = img_url
real_data[len(real_data)-1] = logo_url

#CREAMOS EL DICCIONARIO Y ALMACENAMOS EL RESULTADO EN UN DOCUMENTO

if (len(real_headers) == len(real_data)):
    diccionario = {k: convert_number(v) for k, v in zip(real_headers, real_data)}   #Convertirmos diccionario y pasamos convertimos los números. 
    
    with open("output.json", "w", encoding="utf-8") as f:
        json.dump(diccionario, f, ensure_ascii=False, indent=4)
        
    print("El documento output.json se ha creado correctamente")
else:
    print ("Ha ocurrido un error, no se pudo crear el diccionario")



