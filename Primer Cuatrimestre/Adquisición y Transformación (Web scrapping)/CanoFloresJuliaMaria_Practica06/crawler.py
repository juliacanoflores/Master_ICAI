import os
from bs4 import BeautifulSoup
import re
import csv

#Convierte los números de string a int o float según convenga. 
def convert_number(val):
    try:
        return int(val)  
    except ValueError:  #Si no era int, sale un ValueError, intenta convertir a float. 
        try:
            return float(val)  
        except ValueError:      #Si tampoco es float, es porque es string. 
            return val

def obtain_info(soup,format_keys):
    target_tables = soup.find_all("table", class_="infobox vcard")      #Sacar las tablas con esa clase. 
    
    if(target_tables):
        table = target_tables[0]
    else:                                   #Si no tiene tabla de wikipedia, no almacenamos ninguna información (todo a null)
        diccionario_nulo = {key: "null" for key in format_keys}
        return diccionario_nulo
    
    diccionario = {}
    for row in table.find_all("tr"):
        th = row.find("th")
        td = row.find("td")
        
        if th and td:
            header = th.get_text(strip=True)
            
            if header != "Website":
                data = td.get_text(strip=True)                 #Si no es website, cogemos el texto del td. 
            else: 
                enlace = td.find("a")
                data = enlace["href"]                          #Si es website, cogemos el href para tener el link completo. 
            
            header = header.replace('\xa0', ' ')               #Limpiamos caracteres "raros"
            data = data.replace('\xa0', ' ')
            
            data = re.sub(r'\[.*?\]', '', data)                #Quitamos las referencias de Wikipedia [*]
            data = re.sub(r"(?<=\d),(?=\d)", "", data)         #Quitamos las comas entre dígitos (lo hace Wikipedia para expresar miles).
            
            diccionario[header] = convert_number(data)  #Si tenemos números claros, les transformamos el tipo
        
    return diccionario

def get_Location(info_html):            #Adress y Location dan la misma información
    if "Location" in info_html:
        return info_html["Location"]
    elif "Address" in info_html:
        return info_html["Address"]
    else:
        return "null"

def get_Colors(info_html):             #Lo mismo con Colors y Colours
    if "Colors" in info_html:
        return info_html["Colors"]
    elif "Colours" in info_html:
        return info_html["Colours"]
    else:
        return "null"
    
def get_President(info_html):       #Igual con estos campos
    if "President" in info_html:
        return info_html["President"]
    elif "Rector" in info_html:
        return info_html["Rector"]
    elif "Chairman" in info_html:
        return info_html["Chairman"]
    else:
        return "null"

def same_format(format, info_html):     #Hacer un diccionario con la información que hemos recopilado de las universidades
    formatted = {}
    for i in range(len(format)):
        
        key = format[i]

        if key in info_html:
            formatted[key] = info_html[key]
        elif key == "Location":
            formatted[key] = get_Location(info_html)
        elif key == "President":
            formatted[key] = get_President(info_html)
        elif key == "Colors":
            formatted[key] = get_Colors(info_html)
        else: 
            formatted[key] = "null"         #Si algo no lo tenemos, null. 
    
    return formatted

def main(): 
    folder = 'html'

    # Lista de archivos HTML
    html_files = [file for file in os.listdir(folder) if file.endswith('.html')]
    format = ["Motto", "Motto in English", "Type", "Established", "Budget", "President", "Academic staff", "Administrative staff", "Students", 
              "Location", "Affiliations", "Campus", "Colors", "Website"]        #Esta es la información que estamos almacenando de cada universidad.

    info_universities = {}
    for filename in html_files:
        filepath = os.path.join(folder, filename)
        with open(filepath, 'r', encoding='utf-8') as f:
            html_content = f.read()
            soup = BeautifulSoup(html_content, 'html.parser')
            
            info_html = obtain_info(soup, format)                   #Obtener la info
            dict_format = same_format(format, info_html)    #Formatearla
            info_universities[filename] = dict_format       #Guardarla en un diccionario
       
    #Crear un CSV para almacenar la información del diccionario 
    with open("info_universities.csv", mode='w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        # Cabeceras: nombre del archivo + campos en 'format'
        writer.writerow(['Filename'] + format)
        for filename, data_dict in info_universities.items():
            # Construye fila respetando el orden de format
            row = [filename] + [data_dict.get(field, '') for field in format]
            writer.writerow(row)

# Ejecutar el main
if __name__ == "__main__":
    main()