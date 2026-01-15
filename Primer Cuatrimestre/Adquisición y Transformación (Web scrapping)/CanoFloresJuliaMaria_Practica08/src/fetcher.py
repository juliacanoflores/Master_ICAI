import os
import requests

#Función que descarga PDFs desde un archivo de enlaces. 
def fetcher_desde_txt(archivo_enlaces): #Recibe un fichero 
    if not os.path.exists(archivo_enlaces): #Comprueba si el fichero existe.
        print(f"No existe el archivo: {archivo_enlaces}")   #Si no existe, se informa
        return  #Y se sale de la función

    nombre_archivo = os.path.basename(archivo_enlaces)

    # Obtener la fecha del nombre del archivo
    fecha_str = (
        nombre_archivo.replace("enlaces_", "")  #Quitamos el nombre inicial
                       .replace(".txt", "") #Quitamos la extensión
    ) #Y nos quedamos únicamente con la fecha

    carpeta_pdfs = f"data/outputs/fetcher/pdfs_{fecha_str}"  #La carpeta con los PDF se va a crear con la fecha para crear siempre nuevas
    os.makedirs(carpeta_pdfs, exist_ok=True) #Comprueba si existe, sino la crea. 

    # Abrir el archivo de los enlaces
    with open(archivo_enlaces, "r", encoding="utf-8") as f:
        urls = [line.strip() for line in f.readlines() if line.strip()]     #Coge todas las URL de descarga del fichero pasado.

    for url in urls:    #Recorremos todas las URL 
        try:
            response = requests.get(url)    #Hacemos la petición de descarga
            response.raise_for_status()     #Verifica que haya ido bien
        except Exception as e:
            print(f" Error al descargar {url}: {e}")    #Sino reporta el error
            continue    #Si hay un error en la descarga de un enlace, se pasa directamente al siguiente enlace.  

        nombre_pdf = url.split("/")[-1] #El nombre del pdf será la última parte de la URL. 

        ruta_pdf = os.path.join(carpeta_pdfs, nombre_pdf)   #Creamos la ruta destino del pdf con la carpeta creada anteriormente. 

        with open(ruta_pdf, "wb") as f:
            f.write(response.content)   #Guardamos el PDF en la carpeta destino. 

    print(f"Descarga completada. Los PDFs están en: {carpeta_pdfs}")    #Se informa de la descarga correcta. 


