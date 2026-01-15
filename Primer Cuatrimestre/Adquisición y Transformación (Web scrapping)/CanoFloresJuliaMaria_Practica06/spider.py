import requests
from bs4 import BeautifulSoup
import csv
import os
import time
import re

def is_valid(link):
    # Returns “True” for internal links, “False” otherwise.
    return "wikipedia.org" in link or link.startswith("/")

def collect_all_country_links(url, headers):
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.content, "html.parser")
    
    continents = ["Africa", "Americas", "Asia", "Europe", "Oceania"]
    
    links_dict = {}
    
    # Recorre los encabezados de continentes y sus listas
    for continent in continents:
        h3 = soup.find('h3', {'id': continent})
        if not h3:
            continue
        
        ul = h3.parent.find_next_sibling('ul')  #Las listas son siblings de los encabezados de los continentes. 
        if ul:
            for link in ul.find_all('a'):
                country = link.get_text(strip=True) #Guardamos el nombre del pais
                url = link.get('href')  #Guardamos el enlace del país. 
                if country and url:
                    # Guardamos solo links absolutos
                    if is_valid(url):
                        url = "https://en.wikipedia.org" + url  #Completamos la URL si está incompleta.
                    links_dict[country] = url

    return links_dict


def collect_all_university_links(url, headers):
    """
    Busca divs con class="mw-heading mw-heading3", 
    encuentra la lista ul hermana siguiente y extrae todos los enlaces <a> de sus elementos <li>.
    """

    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.content, "html.parser")
    
    # Encontrar todos los divs con la clase mw-heading mw-heading3
    heading_divs = soup.find_all('div', {'class': 'mw-heading mw-heading3'})    #De todos estos divs. 
    
    id_alfabeticos = ['A–D', 'E–H', 'I–N', 'O–Z']   #Solo queremos los que pertenecen a esa lista alfabética, asi que toca filtrarlos. 
    
    divs_alfabeticos = []
    for div in heading_divs:
        h3_tag = div.find('h3') #Buscamos el h3 que está dentro del div. 

        # Verificamos si se encontró un h3 y si su ID está en la lista de IDs deseados
        if h3_tag:
            id_text = h3_tag.get_text(strip=True)
            if id_text in id_alfabeticos:
                divs_alfabeticos.append(div)
    
    links_dict = {}

    for heading_div in divs_alfabeticos:
        # Encontrar el elemento ul hermano siguiente al div, es la lista que está debajo de los títulos "A-D", etc. 
        ul_list = heading_div.find_next_sibling('ul')
        
        if ul_list:
            # Encontrar todos los elementos li en la lista ul
            list_items = ul_list.find_all('li')
            
            for list_item in list_items:
                # Encontrar el enlace <a> dentro del <li>
                link = list_item.find('a')
                
                if link:
                    name = link.get_text(strip=True)    #Cogemos el nombre de la universidad. 
                    url_path = link.get('href')     #Nos quedamos también con el enlace de dicha universidad. 
                    
                    full_url = url_path
                    if is_valid(url):  
                        if url_path.startswith('/'):
                            full_url = "https://en.wikipedia.org" + url_path    #Si está incompleto lo completamos.
                            
                    links_dict[name] = full_url
                        
    return links_dict


def main():
    url = "https://en.wikipedia.org/wiki/Lists_of_universities_and_colleges_by_country"
    headers = { "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36"}

    country_link = collect_all_country_links(url, headers)  #Sacamos todos los países y sus enlaces. 

    with open("countries.csv", mode='w', newline='', encoding='utf-8') as f:       #Lo guardamos en un csv
        writer = csv.writer(f)
        # Escribe las cabeceras
        writer.writerow(['CountryName', 'CountryUrl'])
        # Escribe los datos
        for country, link in country_link.items():
            writer.writerow([country, link])

    #Leemos el fichero y lo guardamos en una matriz
    country_matrix = []
    with open('countries.csv', mode='r', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader) # Saltar la cabecera.
        for row in reader:
            country_matrix.append(row)

    #Creamos otro diccionario con las universidades de Germany y los link
    university_link = {}
    germany_raw = 0
    for i in range(len(country_matrix)):
        if country_matrix[i][0] == 'Germany':
            university_link = collect_all_university_links(country_matrix[i][1], headers)
            germany_raw = i
       
    #Finalmente metemos la información de las universidades en otro csv.         
    with open("universities.csv", mode='w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        # Escribe las cabeceras
        writer.writerow(['CountryName', 'CountryUrl', 'UniversityName', 'UniversityUrl'])
        # Escribe los datos
        for university, link in university_link.items():
            writer.writerow([country_matrix[germany_raw][0], country_matrix[germany_raw][1], university, link])
   
# Ejecutar el main
if __name__ == "__main__":
    main()
