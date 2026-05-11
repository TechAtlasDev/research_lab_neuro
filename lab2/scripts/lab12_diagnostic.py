import pygame
import numpy as np
import matplotlib.pyplot as plt
from lib.brain import Brain
import pyhoox
import random

# --- CONFIGURACIÓN ---
SCREEN_WIDTH = 1100
SCREEN_HEIGHT = 700
MATRIX_SIZE = 400 # Tamaño del heatmap en pantalla
FPS = 30

def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Brain Diagnostic - Weight Matrix & Connectivity")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("monospace", 15)

    # 1. Setup del Cerebro
    brain = Brain()
    brain.enable_standard_laws()
    
    # Grupos de neuronas para diagnóstico
    sensors = ["S1", "S2", "S3"]
    motors = ["M1", "M2"]
    internal = [f"N{i}" for i in range(20)] # Menos neuronas para que la matriz sea legible
    
    all_test_neurons = sensors + internal + motors
    for n_id in all_test_neurons:
        brain.add_neuron(n_id)

    # 2. Tracking de Datos
    tick_history = []
    dopamine_history = []
    
    # Función para obtener la matriz de pesos actual
    def get_weight_matrix():
        mat = np.zeros((len(all_test_neurons), len(all_test_neurons)))
        for i, u in enumerate(all_test_neurons):
            for j, v in enumerate(all_test_neurons):
                if (u, v) in brain.edges:
                    mat[i, j] = brain.edges[(u, v)]
        return mat

    running = True
    auto_stimulus = True
    
    while running:
        screen.fill((15, 15, 20))
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    auto_stimulus = not auto_stimulus
                if event.key == pygame.K_d:
                    brain.dopamine_level = 1.0 # Inyección manual de dopamina
                if event.key == pygame.K_s:
                    brain.nodes["S1"].inject(1.5) # Pulso manual

        # --- SIMULACIÓN DE CICLO DE APRENDIZAJE ---
        if auto_stimulus:
            # Simulamos un "buen comportamiento": 
            # S1 dispara -> inyectamos dopamina para que se conecte a M1
            if brain.tick_count % 10 == 0:
                brain.nodes["S1"].inject(1.2)
                # Si queremos que aprenda, la dopamina debe estar alta cuando hay causalidad
                brain.dopamine_level = 0.8 
            else:
                brain.dopamine_level *= 0.9
        
        brain.tick()

        # --- RENDERIZADO DE LA MATRIZ (HEATMAP) ---
        matrix = get_weight_matrix()
        cell_size = MATRIX_SIZE // len(all_test_neurons)
        
        start_x, start_y = 50, 80
        for i, u in enumerate(all_test_neurons):
            # Dibujar etiquetas de filas
            color = (200, 200, 200)
            if u.startswith("S"): color = (0, 255, 100)
            if u.startswith("M"): color = (255, 100, 100)
            txt = font.render(u, True, color)
            screen.blit(txt, (start_x - 35, start_y + i * cell_size))
            
            # Dibujar etiquetas de columnas
            txt_v = pygame.transform.rotate(txt, 90)
            screen.blit(txt_v, (start_x + i * cell_size, start_y - 35))

            for j, v in enumerate(all_test_neurons):
                weight = matrix[i, j]
                # Escala de color: Negro (0) -> Azul (0.5) -> Blanco (1.0)
                r = min(255, int(weight * 255 * 2))
                g = min(255, int(weight * 255))
                b = min(255, int(weight * 500))
                
                pygame.draw.rect(screen, (r, g, b), 
                                 (start_x + j * cell_size, start_y + i * cell_size, 
                                  cell_size - 1, cell_size - 1))

        # --- PANEL DE INFORMACIÓN ---
        info_x = 550
        screen.blit(font.render(f"TICK: {brain.tick_count}", True, (255, 255, 255)), (info_x, 80))
        screen.blit(font.render(f"DOPAMINA: {brain.dopamine_level:.2f}", True, (0, 255, 0)), (info_x, 100))
        screen.blit(font.render(f"SINAPSIS TOTALES: {len(brain.edges)//2}", True, (100, 100, 255)), (info_x, 120))
        
        # Guía de Controles
        screen.blit(font.render("CONTROLES:", True, (255, 255, 0)), (info_x, 200))
        screen.blit(font.render("[SPACE] Toggle Auto-Estímulo (S1 -> M1)", True, (200, 200, 200)), (info_x, 220))
        screen.blit(font.render("[D] Inyectar Dopamina Manual", True, (200, 200, 200)), (info_x, 240))
        screen.blit(font.render("[S] Disparar Sensor S1", True, (200, 200, 200)), (info_x, 260))

        # Explicación del Heatmap
        screen.blit(font.render("LECTURA DEL HEATMAP:", True, (0, 150, 255)), (50, 520))
        screen.blit(font.render("Eje Y: Origen | Eje X: Destino", True, (180, 180, 180)), (50, 540))
        screen.blit(font.render("Brillo = Fuerza de la Sinapsis", True, (180, 180, 180)), (50, 560))
        screen.blit(font.render("Si ves puntos brillantes fuera de la diagonal,", True, (255, 150, 0)), (50, 590))
        screen.blit(font.render("el cerebro está creando rutas de información.", True, (255, 150, 0)), (50, 610))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()

if __name__ == "__main__":
    main()
