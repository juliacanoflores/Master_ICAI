import requests
from bs4 import BeautifulSoup
import pandas as pd
import json
import csv


# Loads HTML into soup.
url = 'https://en.wikipedia.org/wiki/World_population'
headers = {
"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36",
}

response = requests.get(url, headers=headers)
soup = BeautifulSoup(response.content, 'html.parser')
# Locates target table with usefull info.
target_tables = soup.find_all('table')

for target_table in target_tables:
    table_name = target_table.find('caption')
    if table_name and 'Population by region' in table_name.text:
        break
    
# Extract information.
population_matrix = []
for table_row in target_table.find_all('tr'):
    matrix_row = []
    for content_header in table_row.find_all('th'):
        matrix_row.append(content_header.text)
    for content_cell in table_row.find_all('td'):
        matrix_row.append(content_cell.text)
    population_matrix.append(matrix_row)

#Separar la primera columna compuesta. 
for i in range(len(population_matrix)):
    for j in range(len(population_matrix[i])):
        population_matrix[i][j] = population_matrix[i][j].replace('–', '-')
        population_matrix[i][j] = population_matrix[i][j].replace('\n', '')
            
        if (j==3):
            if population_matrix[i][j] == "Most populous country":
                population_matrix[i][j] = "Country Population"
                population_matrix[i].insert(j+1, 'Most populous country')
            else:
                x = population_matrix[i][j].split("-")
                population_matrix[i][j] = x[0].strip()
                if len(x) > 1:
                    population_matrix[i].insert(j+1, x[1].strip())
                else: 
                    population_matrix[i].insert(j+1, 'N/A')
            j += 1

#Separar la segunda columna compuesta.
for i in range(len(population_matrix)):
    for j in range(len(population_matrix[i])):     
        population_matrix[i][j] = population_matrix[i][j].replace('\n', '')
        population_matrix[i][j] = population_matrix[i][j].replace(',', '')
        population_matrix[i][j] = population_matrix[i][j].replace('–', '-')
        
        if (i!=0):
            population_matrix[i][j] = population_matrix[i][j].replace('(', '-')
            population_matrix[i][j] = population_matrix[i][j].replace(')', '')  
           
        if (j==5):
            if population_matrix[i][j] == "Most populous city (metropolitan area)":
                population_matrix[i][j] = "City Population"
                population_matrix[i].insert(j+1, 'Most populous city')
                population_matrix[i].insert(j+2, 'Metropolitan area population')
                population_matrix[i].insert(j+3, 'Metropolitan area')
                j += 3
            else:
                x = population_matrix[i][j].split("-")
                population_matrix[i][j] = x[0].strip()
                if len(x) == 4:
                    population_matrix[i].insert(j+1, x[1].strip())
                    population_matrix[i].insert(j+2, x[2].strip())
                    population_matrix[i].insert(j+3, x[3].strip())
                else: 
                    population_matrix[i].insert(j+1, x[1].strip())
                    population_matrix[i].insert(j+2, 'N/A')
                    population_matrix[i].insert(j+3, 'N/A')
        
#Crear una nueva columna únicamente para añadir el aprox de Rusia. 
for i in range(len(population_matrix)):
    j=4    
    population_matrix[i].insert(j+1, 'N/A') 
    
population_matrix[0][5] = 'Notes'
population_matrix[3][4] = 'Russia'
population_matrix[3][5] = 'Approx. 110 million in Europe'
          
#Excepciones (anotaciones que solo tienen sentido en Wikipedia)
for i in range(len(population_matrix)):
    for j in range(len(population_matrix[i])):
        population_matrix[i][j] = population_matrix[i][j].replace('None', 'N/A')
        population_matrix[i][j] = population_matrix[i][j].replace('Northern America[note 1]', 'Northern America')
        population_matrix[i][j] = population_matrix[i][j].replace('New York metropolitan area[91]', 'New York metropolitan area')
        population_matrix[i][j] = population_matrix[i][j].replace('~0', '0')
        population_matrix[i][j] = population_matrix[i][j].replace('0.004[89]', '0.004')
        population_matrix[i][j] = population_matrix[i][j].replace('N/A[note 2]', 'N/A')
        
        if (j==2 and i!=0):
            population_matrix[i][j] = float(population_matrix[i][j]) * 1000000    #Convertir los millones para evitar tener float e int. 
            
        if ((j==2 or j==3 or j==6 or j==8) and i!=0):      #He mirado en ChatGPT como quitar los ceros a la izquierda.
            if population_matrix[i][j] != 'N/A':  
                celda = population_matrix[i][j]
                population_matrix[i][j] = str(int(celda))   #Eliminar los ceros a la izquierda

population_matrix[0][2] = 'Population'

print (population_matrix)  #Lo he utilizado a veces para ver todos los datos enteros

#df = pd.DataFrame(population_matrix[1:], columns=population_matrix[0])     #Lo he utilizado para ir viendo como quedaba en la terminal "bonito"
#print(df)

#with open('population_matrix_full.txt', 'w', encoding='utf-8') as f:     # Lo he utilizado para generarme un txt con la salida, para verlo mucho más claro
#    f.write(df.to_string(index=False))                                    #antes de saber que tenía que exportarlo a csv y JSON. 

#EXPORTAR A CSV
with open ('population_matrix.csv', 'w', encoding='utf-8') as f:
    writer = csv.writer(f, delimiter = ';')
    for row in population_matrix:
        writer.writerow(row)

print("Arhivo population_matrix.csv generado correctamente.")

#EXPORTAR A JSON
popoulation_dict = [dict(zip(population_matrix[0], row)) for row in population_matrix[1:]]

with open ('population_matrix.json', 'w', encoding='utf-8') as f: 
    json.dump(popoulation_dict, f, ensure_ascii=False, indent=4)
    
print ("Archivo population_matrix.json generado correctamente.")

#EXPORTAR A JSONL
with open('population_matrix.jsonl', 'w', encoding='utf-8') as f:
    for item in popoulation_dict:
        json.dump(item, f, ensure_ascii=False)
        f.write('\n')

print ("Archivo population_matrix.jsonl generado correctamente.")
