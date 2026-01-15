import argparse

from src.spider import spider_un_dia, spider_desde_fichero
from src.fetcher import fetcher_desde_txt
from src.crawler import crawler_un_pdf, crawler_directorio 
from src.wrangler import wrangler_directorio_json


if __name__ == '__main__':

    argument_parser = argparse.ArgumentParser(
        description='Download and parse data from Borme.'
    )

    argument_parser.add_argument(
        '-p',
        '--phase',
        required=True,
        help='Execution phase. Can be spider, fetcher or crawler'
    )

    argument_parser.add_argument(
        '-d',
        '--day',
        help='Target date. Format YYYYMMDD or path to dates file.'
    )

    argument_parser.add_argument(
        '-fp',
        '--filepath',
        help='Target file. Must be a TXT (fetcher) or a PDF (crawler).'
    )

    argument_parser.add_argument(
        '-dp',
        '--directorypath',
        help='Target directory. Must be a directory full of PDFs.'
    )

    # Parse execution arguments:
    args = argument_parser.parse_args()

    # =========================================================
    #                     LÓGICA DE EJECUCIÓN
    # =========================================================

    # -------------------------
    #        SPIDER
    # -------------------------
    if args.phase == "spider":
        if args.day: 
            if args.day.isdigit() and len(args.day) == 8: # Caso: Solo se mete una fecha YYYYMMDD
                spider_un_dia(args.day)
            else: # Caso: Introducir un archivo .txt con fechas
                spider_desde_fichero(args.day)
        else:
            print("ERROR: la fase spider requiere --day con fecha o archivo .txt")

    # -------------------------
    #        FETCHER
    # -------------------------
    elif args.phase == "fetcher":
        if args.filepath:
            fetcher_desde_txt(args.filepath)
        else:
            print("ERROR: la fase fetcher requiere --filepath con archivo de enlaces .txt")

    # -------------------------
    #        CRAWLER
    # -------------------------
    elif args.phase == "crawler":
        if args.filepath:
            crawler_un_pdf(args.filepath)
        elif args.directorypath:
            crawler_directorio(args.directorypath)
        else:
            print("ERROR: la fase crawler requiere --filepath o --directorypath")

    # -------------------------
    #        WRANGLER
    # -------------------------
    elif args.phase == "wrangler":
        if args.directorypath:
            wrangler_directorio_json(args.directorypath)
        else:
            print("ERROR: la fase wrangler requiere --directorypath crawler / json_YYYYMMDD")
    # -------------------------
    #        DEFAULT
    # -------------------------
    else:
        print("ERROR: phase debe ser spider, fetcher o crawler")
