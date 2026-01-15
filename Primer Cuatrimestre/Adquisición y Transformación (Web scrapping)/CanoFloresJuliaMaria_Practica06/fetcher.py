import requests
import csv
import os
import time
import re

def main():
    headers = { "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36"}
    
    # Crear carpeta para los archivos HTML si no existe
    os.makedirs('html', exist_ok=True)

    #Descargar los HTML de todas las universidades de Alemania
    with open('universities.csv', mode='r', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader)  # Salta la cabecera

        for row in reader:
            university = row[2]
            uni_url = row[3]
            
            filename = re.sub(r'[^A-Za-z0-9-_ ]', '', university).replace(" ", "_")  #Nombre sin espacios, cambiamos por _
            filepath = os.path.join('html', f"{filename}.html") #Utilizamos el nombre de la universidad para dar nombre al archivo descargado. 

            print(f"Descargando {university} -> {uni_url}")
            response = requests.get(uni_url, headers=headers)
            time.sleep(1)   #1 segundo entre descargas
            
            if response.status_code == 200:
                with open(filepath, 'w', encoding='utf-8') as f:    #Guardarmos el archivo en local. 
                    f.write(response.text)
            else:
                print(f"Error al descargar {uni_url}: código {response.status_code}")

# Ejecutar el main
if __name__ == "__main__":
    main()
