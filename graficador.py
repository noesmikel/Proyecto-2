import os
import pygame
import random
listaArchivosGrandes = []       
listaDirectoriosPoblados = []   


def formatearTamaño(tamañoEnBytes):
    """
    Descripción: Convierte un tamaño en bytes a (KB, MB, GB).
    Entradas:
        - tamañoEnBytes: Tamaño en bytes.
    Salidas:
        - str: Cadena formateada con la unidad correspondiente.
    Restricciones:
        - El valor debe ser un número entero no negativo.
    """
    if tamañoEnBytes >= 1073741824:
        return f"{tamañoEnBytes / 1073741824:.2f} GB"
    elif tamañoEnBytes >= 1048576:
        return f"{tamañoEnBytes / 1048576:.2f} MB"
    elif tamañoEnBytes >= 1024:
        return f"{tamañoEnBytes / 1024:.2f} KB"
    else:
        return f"{tamañoEnBytes} Bytes"


def obtenerColorAleatorio():
    """
    Descripción: Genera un color RGB aleatorio con tonos claros para usar en el gráfico.
    Entradas: Ninguna.
    Salidas:
        - tuple: (R, G, B) con valores enteros entre 150 y 240.
    Restricciones: Ninguna.
    """
    return (random.randint(150, 240), random.randint(150, 240), random.randint(150, 240))


def mostrarListasConsola():
    """
    Descripción: Imprime en la consola los 10 archivos más grandes y los 10 directorios
                 con más archivos encontrados durante el análisis.
    Entradas: Ninguna.
    Salidas: Ninguna.
    Restricciones: Las listas globales deben estar previamente pobladas por analizarDirectorio().
    """
    print("\n 10 Archivos más Grandotes.")
    archivosOrdenados = sorted(listaArchivosGrandes, key=lambda x: x[0], reverse=True)[:10]
    for i, (tamaño, ruta, nombre) in enumerate(archivosOrdenados, 1):
        print(f"{i}. {nombre} ({formatearTamaño(tamaño)}) - {ruta}")

    print("\n 10 Direcciones con más Archivos.")
    dirOrdenados = sorted(listaDirectoriosPoblados, key=lambda x: x[0], reverse=True)[:10]
    for i, (cant, ruta, nombre) in enumerate(dirOrdenados, 1):
        print(f"{i}. {nombre} ({cant} archivos) - {ruta}")


def analizarDirectorio(rutaDirectorio):
    """
    Descripción: Recorre recursivamente el directorio dado y construye un árbol con el tamaño total
                 de cada nodo. Además, actualiza las listas globales de archivos y directorios.
    Entradas:
        - rutaDirectorio (str): Ruta absoluta del directorio a analizar.
    Salidas:
        - list: Estructura de árbol con formato [nombre, tamaño_total, [hijos], color],
                 donde 'hijos' es una lista de nodos con la misma estructura.
    Restricciones:
        - La ruta debe ser un directorio existente y tener permisos de lectura.
        - Maneja excepciones de permisos y otros errores de E/S, devolviendo un nodo vacío en caso de fallo.
    """
    global listaArchivosGrandes, listaDirectoriosPoblados
    tamañoTotalDirectorio = 0
    listaHijos = []
    cantidadArchivosDirectos = 0
    nombreElemento = os.path.basename(rutaDirectorio) or rutaDirectorio

    try:
        elementos = os.listdir(rutaDirectorio)
    except (PermissionError, OSError):
        return [nombreElemento, 0, [], obtenerColorAleatorio()]

    for elemento in elementos:
        rutaCompleta = os.path.join(rutaDirectorio, elemento)
        try:
            if os.path.isfile(rutaCompleta):
                tamaño = os.path.getsize(rutaCompleta)
                tamañoTotalDirectorio += tamaño
                cantidadArchivosDirectos += 1
                listaArchivosGrandes.append((tamaño, rutaCompleta, elemento))
                listaHijos.append([elemento, tamaño, [], obtenerColorAleatorio()])
            elif os.path.isdir(rutaCompleta):
                nodoHijo = analizarDirectorio(rutaCompleta)
                tamañoTotalDirectorio += nodoHijo[1]
                listaHijos.append(nodoHijo)
        except (PermissionError, OSError):
            continue

    listaDirectoriosPoblados.append((cantidadArchivosDirectos, rutaDirectorio, nombreElemento))
    listaHijos.sort(key=lambda x: x[1], reverse=True)
    return [nombreElemento, tamañoTotalDirectorio, listaHijos, obtenerColorAleatorio()]


def dibujarGrafico(superficie, fuenteTexto, nodoActual, xActual, yActual, factorEscala, profundidadActual):
    """
    Descripción: Dibuja recursivamente rectángulos horizontales que representan el espacio ocupado
                 por cada nodo del árbol. El ancho de cada rectángulo es proporcional al tamaño del nodo.
    Entradas:
        - superficie: Superficie donde se dibuja.
        - fuenteTexto: Fuente para mostrar etiquetas.
        - nodoActual: Nodo del árbol con formato [nombre, tamaño, hijos, color].
        - xActual: Coordenada X de la esquina superior izquierda del rectángulo.
        - yActual: Coordenada Y de la esquina superior izquierda del rectángulo.
        - factorEscala: Factor para convertir bytes a píxeles.
        - profundidadActual: Nivel de profundidad actual (se limita a 6).
    Salidas: Ninguna.
    Restricciones:
        - La profundidad máxima es 6.
        - Solo dibuja si el ancho resultante es mayor o igual a 2 píxeles.
        - Las etiquetas se muestran solo si el ancho supera 50 píxeles.
    """
    if profundidadActual > 6:
        return
    nombre, tamaño, hijos, colorBloque = nodoActual
    anchoRectangulo = tamaño * factorEscala
    if anchoRectangulo < 2:
        return
    altoNivel = 40
    rect = pygame.Rect(xActual, yActual, anchoRectangulo, altoNivel)
    pygame.draw.rect(superficie, colorBloque, rect)
    pygame.draw.rect(superficie, (50, 50, 50), rect, 1)
    if anchoRectangulo > 50:
        etiqueta = f"{nombre} ({formatearTamaño(tamaño)})"
        textoSuperficie = fuenteTexto.render(etiqueta, True, (0, 0, 0))
        if textoSuperficie.get_width() < anchoRectangulo:
            superficie.blit(textoSuperficie, (xActual + 5, yActual + 5))
    xHijo = xActual
    for hijo in hijos:
        anchoHijo = hijo[1] * factorEscala
        if anchoHijo >= 1:
            dibujarGrafico(superficie, fuenteTexto, hijo, xHijo, yActual + altoNivel, factorEscala, profundidadActual + 1)
        xHijo += anchoHijo

def main():
    """
    Descripción: Función principal del programa, solicita la ruta al usuario, analiza el directorio,
                 muestra las listas en consola y abre la ventana gráfica con el treemap.
    Entradas: Ninguna.
    Salidas: Ninguna.
    Restricciones:
        - La ruta ingresada debe ser un directorio existente y accesible.
    """
    rutaInicial = input("Ingrese la ruta absoluta del directorio a analizar: ").strip()
    if not os.path.isdir(rutaInicial):
        print("Error!!! La ruta no es un directorio válido.")
        return
    global listaArchivosGrandes, listaDirectoriosPoblados
    listaArchivosGrandes = []
    listaDirectoriosPoblados = []
    nodoRaiz = analizarDirectorio(rutaInicial)
    mostrarListasConsola()

    pygame.init()
    fuente = pygame.font.SysFont('Arial', 10)
    pantalla = pygame.display.set_mode((1200, 600))
    pygame.display.set_caption("Graficador de Espacio en Disco")
    anchoUtil = 1190
    if nodoRaiz[1] > 0:
        factorEscala = anchoUtil / nodoRaiz[1]
    else:
        factorEscala = 0

    corriendo = True
    while corriendo:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                corriendo = False
        pantalla.fill((255, 255, 255))
        if factorEscala > 0:
            dibujarGrafico(pantalla, fuente, nodoRaiz, 5, 5, factorEscala, 1)
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()
