import requests
import os
import time
import json


api_key = "tu_api_key"

#Headers y api_key
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.36',
    'Accept-Encoding': 'gzip, deflate',
    'Accept': '*/*',
    'Connection': 'keep-alive',
    'api_key': api_key
}

# URL base de la AEMET
url_base = "https://opendata.aemet.es/opendata/"

# Función para obtener el idema de la estación pasada por parámetro
def get_idema(nombre_estacion):
    url_todasestaciones = f"{url_base}api/valores/climatologicos/inventarioestaciones/todasestaciones"

    #Hacer la llamada. 
    response = requests.get(url_todasestaciones, headers=headers)
    time.sleep(1)
    
    if response.status_code == 200:
        #Intermedio contiene detalles de la llamada y un campo "datos" con la URL donde está la información real
        intermedio = response.json()

        #Obtenemos la URL de los datos reales
        url_datos  = intermedio.get("datos")

        if not url_datos:
            print ("No se ha encontrado el campo datos.")
            return None
        
        #Segunda llamada para obtener la información real
        response2 = requests.get(url_datos, headers=headers)
        time.sleep(1)

        #estaciones ya contiene un json con todas las estaciones
        estaciones = response2.json()

        # Iterar hasta encontrar el idema de la estación pasada por parámetro
        for estacion in estaciones:
            if estacion["nombre"] == nombre_estacion:
                return estacion["indicativo"]
    else:
        print("Error al obtener el inventario de estaciones:", response.status_code)

# Función que obtiene un resumen de las temperaturas medias diarias de una estación. 
def get_climatologies(idema):
    
    #URL para hacer la consulta climatológica diaria, completando con los parámetros que queremos. 
    url = f"{url_base}/api/valores/climatologicos/diarios/datos/fechaini/2020-10-01T00:00:00UTC/fechafin/2020-10-30T23:59:59UTC/estacion/{idema}"

    #Mismo procedimiento que antes: llamada inicial para obtener la URL de los datos reales
    response = requests.get(url, headers=headers)
    time.sleep(1)
    
    if response.status_code == 200:
        intermedio = response.json()

        url_datos  = intermedio.get("datos")

        if not url_datos:
            print ("No se encontró el campo datos en la respuesta.")
            return None

        response2 = requests.get(url_datos, headers=headers)
        time.sleep(1)

        datos = response2.json()

        with open("climatologias_diarias.txt", "w") as f:
            json.dump(datos, f, indent=4, ensure_ascii=False)                            #He usado chatGPT para saber cómo guardar en formato JSON. 
        print("Datos guardados en 'climatologias_diarias.txt'.")

        with open("temperaturas_medias.txt", "w") as f:
            for dia in datos:
                f.write(f"{dia['fecha']}: {dia['tmed']}\n")
        print("Datos guardados en 'temperaturas_medias.txt'.")
    else:
        print("Error al obtener los datos climatológicos:", response.status_code)

# Main para ejecutar todo.
def main():
    nombre_estacion = "MADRID, RETIRO"
    # Obtener el idema de la estación Madrid, Retiro
    idema = get_idema(nombre_estacion)

    if idema:
        # Obtener y guardar los datos climatológicos
        get_climatologies(idema)

# Ejecutar el main
if __name__ == "__main__":
    main()
