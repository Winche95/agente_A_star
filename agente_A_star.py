import pygame
import random
import sys

# 1. Inicializar el motor de Pygame y su módulo de texto
pygame.init()
pygame.font.init()

# 2. Configurar dimensiones (Cuadrícula de 20x20 celdas de 30px + Panel lateral de 200px)
TAMANO_CELDA = 30
COLUMNAS, FILAS = 20, 20
ANCHO_PANEL = 220  # Ampliado ligeramente a 220px para que los textos de la leyenda quepan holgadamente
ANCHO_PANTALLA = (COLUMNAS * TAMANO_CELDA) + ANCHO_PANEL
ALTO_PANTALLA = FILAS * TAMANO_CELDA

# 3. Crear la ventana del juego
PANTALLA = pygame.display.set_mode((ANCHO_PANTALLA, ALTO_PANTALLA))
pygame.display.set_caption("UNEG - Laboratorio de IA: Agente A*")

# 4. Definición de Fuentes Oficiales
FUENTE_PANEL = pygame.font.SysFont("Arial", 14, bold=True)
FUENTE_TITULO = pygame.font.SysFont("Arial", 12, bold=True)
FUENTE_NODO = pygame.font.SysFont("Arial", 9)  # Letra pequeña para que quepan F, G y H dentro de los 30px

# 5. Colores oficiales del proyecto
NEGRO = (15, 15, 15)
BLANCO = (240, 240, 240)
GRIS_LINEA = (50, 50, 50)
GRIS_PARED = (44, 62, 80)     # Obstáculos
AZUL_INICIO = (52, 152, 219)
PURPURA_META = (155, 89, 182)
VERDE_OPEN = (46, 204, 113)   # Frontera
ROJO_CLOSED = (231, 76, 60)   # Visitados
AMARILLO_RUTA = (241, 196, 15)# Ruta final óptima
TEXTO_GRIS = (160, 160, 160)

# Estructura de Datos para el Algoritmo A*
class Nodo:
    def __init__(self, x, y):
        self.x = x  
        self.y = y  
        self.es_pared = False
        self.inicio = False
        self.meta = False
        
        # Parámetros matemáticos del algoritmo
        self.g = float('inf')  
        self.h = 0             
        self.f = float('inf')  
        self.padre = None      
        self.vecinos = []      

    def registrar_vecinos(self, matriz):
        self.vecinos = []
        direcciones = [(0, -1), (0, 1), (-1, 0), (1, 0)]
        for dx, dy in direcciones:
            nx, ny = self.x + dx, self.y + dy
            if 0 <= nx < COLUMNAS and 0 <= ny < FILAS:
                vecino = matriz[ny][nx]
                if not vecino.es_pared:
                    self.vecinos.append(vecino)

# Función Heurística (Distancia de Manhattan)
def heuristica(nodo_actual, nodo_meta):
    return abs(nodo_actual.x - nodo_meta.x) + abs(nodo_actual.y - nodo_meta.y)

# Función para inicializar el entorno de Nodos
def crear_entorno():
    matriz = [[Nodo(x, y) for x in range(COLUMNAS)] for y in range(FILAS)]
    inicio = matriz[0][0]
    inicio.inicio = True
    meta = matriz[FILAS-1][COLUMNAS-1]
    meta.meta = True
    
    for fila in matriz:
        for nodo in fila:
            if not nodo.inicio and not nodo.meta:
                if random.random() < 0.30:
                    nodo.es_pared = True
                    
    for fila in matriz:
        for nodo in fila:
            nodo.registrar_vecinos(matriz)
            
    return matriz, inicio, meta

fin = False
clock = pygame.time.Clock()

def reiniciar_sistema():
    global matriz_nodos, nodo_inicio, nodo_meta
    global open_set, closed_set, ruta_final
    global busqueda_iniciada, busqueda_finalizada, sin_solucion
    
    matriz_nodos, nodo_inicio, nodo_meta = crear_entorno()
    open_set = [nodo_inicio]
    closed_set = set()
    ruta_final = []
    
    nodo_inicio.g = 0
    nodo_inicio.h = heuristica(nodo_inicio, nodo_meta)
    nodo_inicio.f = nodo_inicio.g + nodo_inicio.h
    
    busqueda_iniciada = False
    busqueda_finalizada = False
    sin_solucion = False

reiniciar_sistema()

# 6. Bucle de control de la ventana
while not fin:
    clock.tick(30)  
    
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            fin = True

        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_g:
                reiniciar_sistema()
                print("-> Sistema reiniciado. Nuevo laberinto listo.")
                
            if evento.key == pygame.K_SPACE:
                if not busqueda_iniciada and not busqueda_finalizada:
                    busqueda_iniciada = True
                    print("-> ¡Búsqueda automatizada iniciada!")

    # --- EJECUCIÓN CONTINUA DEL ALGORITMO A* ---
    if busqueda_iniciada and not busqueda_finalizada:
        if len(open_set) > 0:
            nodo_actual = open_set[0]
            for nodo in open_set:
                if nodo.f < nodo_actual.f:
                    nodo_actual = nodo
                elif nodo.f == nodo_actual.f and nodo.h < nodo_actual.h:
                    nodo_actual = nodo

            if nodo_actual == nodo_meta:
                busqueda_finalizada = True
                print("-> ¡Meta encontrada! Trazando ruta óptima...")
                temp = nodo_actual
                while temp is not None:
                    ruta_final.append(temp)
                    temp = temp.padre
                continue

            open_set.remove(nodo_actual)
            closed_set.add(nodo_actual)

            for vecino in nodo_actual.vecinos:
                if vecino in closed_set:
                    continue

                g_temporal = nodo_actual.g + 1

                if g_temporal < vecino.g:
                    vecino.padre = nodo_actual
                    vecino.g = g_temporal
                    vecino.h = heuristica(vecino, nodo_meta)
                    vecino.f = vecino.g + vecino.h

                    if vecino not in open_set:
                        open_set.append(vecino)
        else:
            busqueda_finalizada = True
            sin_solucion = True
            print("-> Alerta: No existe una ruta válida hacia la meta.")

    # --- Renderizado Gráfico ---
    PANTALLA.fill(NEGRO)

    # --- DIBUJAR LA CUADRÍCULA Y SUS TEXTOS F, G, H ---
    for fila in matriz_nodos:
        for nodo in fila:
            x = nodo.x * TAMANO_CELDA
            y = nodo.y * TAMANO_CELDA
            
            # Jerarquía de colores
            if nodo.es_pared:
                color = GRIS_PARED
            elif nodo.inicio:
                color = AZUL_INICIO
            elif nodo.meta:
                color = PURPURA_META
            elif nodo in ruta_final:
                color = AMARILLO_RUTA
            elif nodo in open_set:
                color = VERDE_OPEN
            elif nodo in closed_set:
                color = ROJO_CLOSED
            else:
                color = BLANCO

            # Dibujar el cuadro base
            pygame.draw.rect(PANTALLA, color, (x, y, TAMANO_CELDA - 1, TAMANO_CELDA - 1))

            # NUEVO: Imprimir valores matemáticos F, G, H dentro de los nodos evaluados (Evitando infinito)
            if not nodo.es_pared and nodo.g != float('inf') and not nodo.inicio and not nodo.meta:
                # El color de la fuente cambia a negro si el fondo es claro para legibilidad
                color_texto = NEGRO if (nodo in open_set or nodo in closed_set or nodo in ruta_final) else TEXTO_GRIS
                
                # Renderizar los textos individuales
                txt_f = FUENTE_NODO.render(str(int(nodo.f)), True, color_texto)
                txt_g = FUENTE_NODO.render(str(int(nodo.g)), True, color_texto)
                txt_h = FUENTE_NODO.render(str(int(nodo.h)), True, color_texto)
                
                # Posicionar según las esquinas solicitadas
                PANTALLA.blit(txt_f, (x + 2, y + 2))               # Arriba - Izquierda: F
                PANTALLA.blit(txt_g, (x + 2, y + TAMANO_CELDA - 11)) # Abajo - Izquierda: G
                PANTALLA.blit(txt_h, (x + TAMANO_CELDA - 13, y + TAMANO_CELDA - 11)) # Abajo - Derecha: H

    # --- DIBUJAR EL PANEL DE CONTROL LATERAL (LEYENDA) ---
    x_panel = (COLUMNAS * TAMANO_CELDA) + 15
    
    # Línea divisoria vertical
    pygame.draw.line(PANTALLA, GRIS_LINEA, (COLUMNAS * TAMANO_CELDA, 0), (COLUMNAS * TAMANO_CELDA, ALTO_PANTALLA), 3)

    # Títulos e Información de la Cátedra
    PANTALLA.blit(FUENTE_TITULO.render("Visualizador Algoritmo A*", True, BLANCO), (x_panel, 15))
    PANTALLA.blit(FUENTE_PANEL.render("IA - UNEG", True, AZUL_INICIO), (x_panel, 35))
    PANTALLA.blit(FUENTE_NODO.render("Función: f(n) = g(n) + h(n)", True, TEXTO_GRIS), (x_panel, 55))
    
    # Controles de Teclado
    PANTALLA.blit(FUENTE_TITULO.render("CONTROLES:", True, BLANCO), (x_panel, 85))
    PANTALLA.blit(FUENTE_PANEL.render("[ESPACIO] - Iniciar IA", True, BLANCO), (x_panel, 105))
    PANTALLA.blit(FUENTE_PANEL.render("[G] - Nuevo Laberinto", True, BLANCO), (x_panel, 125))
    
    # Cuadros de la Leyenda de Colores
    PANTALLA.blit(FUENTE_TITULO.render("LEYENDA:", True, BLANCO), (x_panel, 165))
    
    elementos_leyenda = [
        ("Inicio", AZUL_INICIO),
        ("Meta", PURPURA_META),
        ("Obstáculo (Pared)", GRIS_PARED),
        ("Frontera (Open)", VERDE_OPEN),
        ("Visitado (Closed)", ROJO_CLOSED),
        ("Ruta Final", AMARILLO_RUTA)
    ]
    
    y_offset = 190
    for texto, color_ref in elementos_leyenda:
        pygame.draw.rect(PANTALLA, color_ref, (x_panel, y_offset, 15, 15))
        PANTALLA.blit(FUENTE_PANEL.render(texto, True, BLANCO), (x_panel + 25, y_offset))
        y_offset += 25

    # Mensaje de Estado final en el panel
    if busqueda_finalizada:
        msg = "¡SIN SOLUCIÓN!" if sin_solucion else "¡META ENCONTRADA!"
        color_msg = ROJO_CLOSED if sin_solucion else AMARILLO_RUTA
        PANTALLA.blit(FUENTE_TITULO.render(msg, True, color_msg), (x_panel, y_offset + 15))

    pygame.display.flip()

pygame.quit()