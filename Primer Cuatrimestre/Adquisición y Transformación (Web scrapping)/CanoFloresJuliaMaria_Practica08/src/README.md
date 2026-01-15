# BORME Scraper & Fetcher

Este proyecto automatiza el proceso de **descargar y analizar archivos PDF del BORME** (Boletín Oficial del Registro Mercantil). Permite extraer diariamente actos legales de empresas españolas y preparar la información para su análisis.

## Fases del pipeline

- **Spider:** Obtiene enlaces de descarga de PDFs desde la web oficial del BORME, usando fechas específicas. Se puede pasar como parámetro un día concreto o un fichero txt con fechas. 
- **Fetcher:** Descarga los PDFs correspondientes a esos enlaces y los almacena en una carpeta en data/outputs/pdfs_YYYYMMDD.
- **Crawler:** Analiza los PDFs descargados del BORME, detecta y agrupa los párrafos correspondientes a cada empresa (resolviendo saltos de página y limpiando ruido como cabeceras, texto lateral y pies de página). A partir de esos párrafos identifica los actos de “Constitución” y “Extinción”, extrae la información relevante (campos clave del asiento registral) y la almacena en un fichero .json en local. Permite recibir como argumento tanto un único fichero PDF como una carpeta que contenga múltiples PDFs.
- **Wrangler:** El wrangler procesa los ficheros .json generados por el crawler y consolida en un único dataset toda la información de las constituciones registrales. Normaliza y corrige los datos extraídos del domicilio (tipo de vía, nombre de la vía, número y ciudad), homogeniza el tipo de sociedad, estandariza fechas y capitales e identifica posibles valores inconsistentes o mal clasificados. A partir de todos los JSON encontrados en las carpetas json_YYYYMMDD, construye un CSV unificado listo para análisis, asegurando un formato coherente.

## Requisitos

- Python 
- Paquetes: `requests`, `pdfplumber`, `beautifulsoup4`
- Recomendado: entorno virtual (`venv`)

## Uso

### spider.py con un día específico

python -m src -p spider --day YYYYMMDD

### spider.py con un fichero .txt

python -m src -p spider --day data/inputs/fichero_fechas.txt

### fetcher.py con un fichero .txt

python -m src -p fetcher --filepath data/outputs/spider/enlaces_YYYYMMDD.txt

### crawler.py con un fichero .pdf

python -m src -p crawler --filepath data/outputs/fetcher/pdfs_YYYYMMDD/fichero.pdf

### crawler.py con un un directorio que contiene ficheros .pdf

python -m src -p crawler --directorypath data/outputs/fetcher/pdfs_YYYYMMDD

### wrangler.py con un directorio que contiene ficheros .json o un directorio que contiene varios directorios json_YYYYMMDD

python -m src -p wrangler --directorypath data/outputs/crawler/json_YYYYMMDD