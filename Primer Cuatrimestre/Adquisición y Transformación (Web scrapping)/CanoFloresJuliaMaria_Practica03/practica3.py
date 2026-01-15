import requests
import os
import time
import json
import pandas as pd

url = "https://stats.nba.com/stats/playercareerstats"

params = {
"LeagueID": "00",
"PerMode": "PerGame",
"PlayerID": 977
}

headers = {
"Accept": "application/json, text/plain, */*",
"Accept-Encoding": "gzip, deflate, br",
"Accept-Language": "en-US,en;q=0.9",
"Cache-Control": "no-cache",
"Connection": "keep-alive",
"Host": "stats.nba.com",
"Origin": "https://www.nba.com",
"Pragma": "no-cache",
"Referer": "https://www.nba.com/",
"Sec-Fetch-Dest": "empty",
"Sec-Fetch-Mode": "cors",
"Sec-Fetch-Site": "same-site",
"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
"x-nba-stats-origin": "stats",
"x-nba-stats-token": "true"
}

def create_json(datos):
    with open("kobe.json", "w") as f:
        json.dump(datos, f, indent=4, ensure_ascii=False)                           
    print("Datos guardados en 'kobe.json'.")

def load_json(path):
    """
    Loads JSON file in given path into a dictionary that will
    be returned.

    Params
    -------
    path : str
    The path to the target JSON file.
    P.03 - NBA 4
    Return
    -------
    d : dic
    The dictionary with the JSON content loaded.
    """
    with open(path, "r") as input_file:
        d = json.load(input_file)
    return d

def create_matrix(d, name="SeasonTotalsRegularSeason"):
    # resultSets es una lista de diccionarios. Buscamos el diccionario que tiene el nombre "SeasonTotalsRegularSeason"
    season_totals_regular_season = None
    for dict in d["resultSets"]:
        if dict["name"] == name:
            season_totals_regular_season = dict
            break

    headers_NBA = season_totals_regular_season["headers"]  #Almacenamos las cabeceras originales
    info_NBA = season_totals_regular_season["rowSet"]    #Almacenamos la información original

    # Crear matriz con cabeceras
    regular_season_stats = [
        ["AÑO DE LA TEMPORADA", "EDAD DEL JUGADOR", "PARTIDOS DISPUTADOS",
        "MEDIA DE PUNTOS", "MEDIA DE ASISTENCIAS", "MEDIA DE REBOTES"]
    ]

    # Metemos los datos en nuestra matriz, seleccionando solo las columnas que nos interesan
    for fila in info_NBA:
        regular_season_stats.append([
            fila[headers_NBA.index("SEASON_ID")],
            fila[headers_NBA.index("PLAYER_AGE")],
            fila[headers_NBA.index("GP")],
            fila[headers_NBA.index("PTS")],
            fila[headers_NBA.index("AST")],
            fila[headers_NBA.index("REB")]
        ])
    
    return regular_season_stats

def create_dataframe(matriz):
    # Crear un DataFrame a partir de la matriz
    df = pd.DataFrame(matriz[1:], columns=matriz[0])
    return df

def temp_mayor_puntos(df):    
    max_puntos = df["NUM_PUNTOS"].max()
    temp_max_puntos = df[df["NUM_PUNTOS"] == max_puntos]["AÑO DE LA TEMPORADA"].values[0]
    return temp_max_puntos, max_puntos

def temp_min_puntos(df):
    min_puntos = df["NUM_PUNTOS"].min()
    temp_min_puntos = df[df["NUM_PUNTOS"] == min_puntos]["AÑO DE LA TEMPORADA"].values[0]
    return temp_min_puntos, min_puntos

def main():
    response = requests.get(url, headers=headers, params=params)

    datos = response.json()

    create_json(datos) #Me creo un fichero para luego leer los datos desde ahí. 
    
    dict = load_json("kobe.json")  # Crear el diccionario a partir del archivo JSON, aunque dict y datos contienen lo mismo... pero utilizo la función para leer. 
    
    matriz = create_matrix(dict) # Crear la matriz con los datos seleccionados
    df = create_dataframe(matriz) # Crear el DataFrame a partir de la matriz        He decidido trabajar con df porque es la forma más sencilla de acceder a los datos. 
    
    num_temp = len(df)  # Número de temporadas jugadas
    
    df["NUM_PUNTOS"] = df["PARTIDOS DISPUTADOS"] * df["MEDIA DE PUNTOS"]
    
    #TEMPORADA CON MÁS Y MENOS PUNTOS
    season_max_points, max_points = temp_mayor_puntos(df)
    season_min_points, min_points = temp_min_puntos(df)

    #print("Temporada con más puntos:", season_max_points, "con", round(max_points,2), "puntos.")         #Temporada con más puntos. 
    #print("Temporada con menos puntos:", season_min_points, "con", round(min_points, 2), "puntos.")    #Temporada con menos puntos.

    #PUNTOS MEDIOS POR PARTDIDO DURANTE TODA LA CARRERA
    avg_career_points = df["NUM_PUNTOS"].sum()/df["PARTIDOS DISPUTADOS"].sum()
    #print("Puntos medios por temporada:", round(avg_career_points, 2))    #Puntos medios por temporada.

    #REBOTES Y ASISTENCIAS MEDIAS POR PARTIDO DURANTE TODA LA CARRERA
    df["NUM_REBOTES"] = df["PARTIDOS DISPUTADOS"] * df["MEDIA DE REBOTES"]
    avg_career_rebounds = df["NUM_REBOTES"].sum() / df["PARTIDOS DISPUTADOS"].sum()
    #print("Puntos medios de rebotes", round(avg_career_rebounds, 2))

    df["NUM_ASISTENCIAS"] = df["PARTIDOS DISPUTADOS"] * df["MEDIA DE ASISTENCIAS"]
    avg_career_assists = df["NUM_ASISTENCIAS"].sum() / df["PARTIDOS DISPUTADOS"].sum()
    #print("Puntos medios de asistencias", round(avg_career_assists, 2))
    
    #BONUS TRACK
    matrizPost = create_matrix(dict, name="SeasonTotalsPostSeason")
    dfPost = create_dataframe(matrizPost) 
    
    better_in_post_season = []
    for _,fil in df.iterrows():
        temp = fil["AÑO DE LA TEMPORADA"]
        puntos_reg = fil["MEDIA DE PUNTOS"]
        
        fil_post = dfPost[dfPost["AÑO DE LA TEMPORADA"] == temp]
        
        if (fil_post.empty):        #Si no hay datos, es que no jugó postemporada.
            better_in_post_season.append('N/A')
        elif (puntos_reg < fil_post["MEDIA DE PUNTOS"].iloc[0]):    #Comparamos medias de puntos.
            better_in_post_season.append(True)
        else: 
            better_in_post_season.append(False)
            
    #print (better_in_post_season)
    
    with open ('results.txt', 'w', encoding='utf-8') as f:
        f.write("Resultados obtenidos en la práctica 3:\n")
        f.write(f"season_max_points: {season_max_points}\n")
        f.write(f"season_min_points: {season_min_points}\n")
        f.write(f"avg_career_points: {avg_career_points}\n")
        f.write(f"avg_career_assist: {avg_career_assists}\n")
        f.write(f"avg_career_rebounds: {avg_career_rebounds}\n")
        f.write(f"better_in_post_season: {better_in_post_season}\n")
    
    print("Archivo results.txt generado correctamente")


# Ejecutar el main
if __name__ == "__main__":
    main()

