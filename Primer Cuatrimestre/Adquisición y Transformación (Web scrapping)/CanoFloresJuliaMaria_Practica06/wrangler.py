import os
from bs4 import BeautifulSoup
import re
import csv
from datetime import datetime

def convert_number(val):
    try:
        return int(val)  
    except ValueError:  #Si no era int, sale un ValueError, intenta convertir a float. 
        try:
            return float(val)  
        except ValueError:      #Si tampoco es float, es porque es string. 
            return val

def extract_date(text):
    # Buscamos las tres formas en las que nos podemos encontrar las fechas. 
    full = re.search(r"\d{1,2} [A-Za-zÀ-ÿ]+ \d{4}", text)
    alt = re.search(r"[A-Za-zÀ-ÿ]+ \d{1,2}, \d{4}", text)
    year = re.search(r"\b\d{4}\b", text)
    if full:
        return full.group(0)
    elif alt:
        return alt.group(0)
    elif year:
        return year.group(0)
    return ''

#Formatemos la fecha con los tres tipos que observamos anteriormente. 
def format_date(raw_date):
    # Día Mes Año
    try:
        dt = datetime.strptime(raw_date, "%d %B %Y")
        return dt.strftime("%d-%m-%Y")
    except ValueError:
        pass
    # Mes Día, Año
    try:
        dt = datetime.strptime(raw_date, "%B %d, %Y")
        return dt.strftime("%d-%m-%Y")
    except ValueError:
        pass
    # Solo año
    try:
        dt = datetime.strptime(raw_date, "%Y")
        return dt.strftime("01-01-%Y")
    except ValueError:
        pass
    return ""

#Convertir el budget en int
def clean_budget(value):
    value = value.replace(',', '').strip()  # Elimina comas y espacios extra
    match = re.search(r'([\d\.]+)\s*(million|billion)', value, re.IGNORECASE)
    if match:
        num = float(match.group(1))
        unit = match.group(2).lower()
        if unit == 'million':
            total = int(num * 1_000_000)        #Multiplica por un millón o billón para que podamos poner el campo en número y compararlo. 
        elif unit == 'billion':
            total = int(num * 1_000_000_000)
        else:
            total = None
        return total
    else: 
        match_simple = re.search(r'(\d+[\.\d]*)', value)
        if match_simple:
            return int(float(match_simple.group(1)))
    return None

def main(): 
    #Leemos el CSV y lo ponemos en formato diccionario para que sea más sencillo tratar con los datos. 
    info_universities = {}
    with open('info_universities.csv', mode='r', encoding='utf-8') as f:
        reader = csv.reader(f)
        headers = next(reader)  
        field_names = headers[1:] 
        
        for row in reader:
            filename = row[0]
            data_dict = {field: value for field, value in zip(field_names, row[1:])}
            info_universities[filename] = data_dict
            
    #Según el campo que estemos evaluando, le aplicamos unas tranformaciones u otras para conseguir un mismo estilo.     
    for filename, fields in info_universities.items():
        for field, value in fields.items():
            if field == "Established":
                text = extract_date(value)      #Cogemos la fecha, sin información extra.
                fields[field] = format_date(text)   #Transformamos a un mismo formato todas las fechas dd-mm-yyyy, si no tenía dia y mes = 01-01-yyyy
            elif field == "Academic staff" or field == "Administrative staff" or field == "Students": 
                 new_value = re.sub(r'^(\d+).*', r'\1', value.strip())      #Cogemos la información que nos interesa (el número).
                 fields[field] = convert_number(new_value)                  #y lo transformamos a número. 
            elif field == "Location":
                fields[field] = re.sub(r'\d.*', '', value).strip()
            elif field == "Budget": 
                fields[field] = clean_budget(value)         #Nos quedamos únicamente con el número y lo pasamos a mismas unidades (no millones o billones), para que sea comparable. 
    
    #GUARDAR CSV LIMPIO
    
    first_fields = next(iter(info_universities.values())).keys()    #Coger las keys de los diccionarios
    field_names = list(first_fields)                                #Hacer una lista
            
    with open("info_universities_cleaned.csv", mode='w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Filename'] + field_names)
        for filename, fields in info_universities.items():
            row = [filename] + [fields.get(field, '') for field in field_names]
            writer.writerow(row)       

# Ejecutar el main
if __name__ == "__main__":
    main()