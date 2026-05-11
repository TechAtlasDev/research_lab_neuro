import pygame
import random
import math
import pyhoox
from lib.brain import Brain

# --- CONFIGURACIÓN ESTÉTICA ---
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
FPS = 60
BG_COLOR = (10, 10, 15)
NEON_BLUE = (0, 150, 255)
NEON_GREEN = (0, 255, 100)
NEON_RED = (255, 50, 50)
NEON_PURPLE = (200, 50, 255)

class Organism:
    def __init__(self, x, y):
        self.pos = pygame.Vector2(x, y)
        self.angle = random.uniform(0, 2*math.pi)
        self.speed = 2.0 # Velocidad original recuperada
        self.radius = 15
        self.alive = True
        
        # Sensores: [Izquierda, Centro, Derecha]
        self.sensor_ranges = [0, 0, 0]
        self.sensor_angles = [-math.pi/4, 0, math.pi/4]
        self.sensor_length = 200 # Margen equilibrado

    def get_sensor_data(self, obstacles):
        self.sensor_ranges = [self.sensor_length] * 3
        for i, s_angle in enumerate(self.sensor_angles):
            ray_angle = self.angle + s_angle
            ray_end = self.pos + pygame.Vector2(math.cos(ray_angle), math.sin(ray_angle)) * self.sensor_length
            
            # Colisión con bordes (Lógica mejorada)
            if ray_end.x < 0: self.sensor_ranges[i] = min(self.sensor_ranges[i], self.pos.x / -math.cos(ray_angle) if math.cos(ray_angle) != 0 else self.sensor_length)
            if ray_end.x > SCREEN_WIDTH: self.sensor_ranges[i] = min(self.sensor_ranges[i], (SCREEN_WIDTH - self.pos.x) / math.cos(ray_angle) if math.cos(ray_angle) != 0 else self.sensor_length)
            if ray_end.y < 0: self.sensor_ranges[i] = min(self.sensor_ranges[i], self.pos.y / -math.sin(ray_angle) if math.sin(ray_angle) != 0 else self.sensor_length)
            if ray_end.y > SCREEN_HEIGHT: self.sensor_ranges[i] = min(self.sensor_ranges[i], (SCREEN_HEIGHT - self.pos.y) / math.sin(ray_angle) if math.sin(ray_angle) != 0 else self.sensor_length)
            
        return [(self.sensor_length - r) / self.sensor_length for r in self.sensor_ranges]

    def update(self, turn):
        self.angle += turn * 0.1
        move_vec = pygame.Vector2(math.cos(self.angle), math.sin(self.angle)) * self.speed
        self.pos += move_vec
        
        # Bordes
        if self.pos.x < 0 or self.pos.x > SCREEN_WIDTH or self.pos.y < 0 or self.pos.y > SCREEN_HEIGHT:
            self.alive = False

def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Neural Navigation Lab")
    clock = pygame.time.Clock()
    
    # --- SETUP CEREBRAL ---
    brain = Brain()
    brain.enable_standard_laws()
    
    # 1. Crear Población
    for i in range(100): brain.add_neuron(f"N{i}")
    # 2. Sensores (Input)
    sensors = ["S_LEFT", "S_CENTER", "S_RIGHT", "S_M_LEFT", "S_M_RIGHT"]
    for s in sensors: brain.add_neuron(s)
    
    # --- NOCICEPTORES (Dolor / Reflejos) ---
    # Neuronas que disparan ante peligro inminente
    pain_sensors = ["P_LEFT", "P_RIGHT"]
    for p in pain_sensors: brain.add_neuron(p)
    
    # 3. Motores (Output)
    motors = ["M_LEFT", "M_RIGHT"]
    for m in motors: brain.add_neuron(m)
    
    # 🌟 ARCO REFLEJO (Instinto de Supervivencia) 🌟
    # Estas conexiones son la "genética". El dolor de un lado obliga a girar al otro.
    # Fuerza = 2.0 (Super-Sinapsis para garantizar el disparo)
    brain.add_edge("P_LEFT", "M_RIGHT", 2.0) 
    brain.add_edge("P_RIGHT", "M_LEFT", 2.0)
    
    # Instinto de seguimiento (Base de interés en el cursor)
    brain.add_edge("S_M_LEFT", "M_LEFT", 0.2)
    brain.add_edge("S_M_RIGHT", "M_RIGHT", 0.2)
    
    # --- ESTADO DE LA SIMULACIÓN ---
    organism = Organism(SCREEN_WIDTH//3, SCREEN_HEIGHT//2)
    obstacles = [] 
    
    running = True
    tick = 0
    motor_activity = {"M_LEFT": 0, "M_RIGHT": 0}
    
    @pyhoox.hook("neuron_spike")
    def motor_handler(brain, neuron, tick):
        if neuron.id in motor_activity:
            motor_activity[neuron.id] += 1
            # Eliminamos el aumento artificial de umbral. La Homeostasis natural se encargará.

    while running:
        screen.fill(BG_COLOR)
        tick += 1
        
        # Panel derecho
        pygame.draw.rect(screen, (20, 20, 30), (SCREEN_WIDTH - 350, 0, 350, SCREEN_HEIGHT))
        
        mouse_pos = pygame.Vector2(pygame.mouse.get_pos())
        
        # Dibujar Halo de Atracción del Ratón
        pygame.draw.circle(screen, (0, 40, 20), mouse_pos, 200, 1)
        pygame.draw.circle(screen, NEON_GREEN, mouse_pos, 5, 0)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    # ⚡ RESET TOTAL (Lobotomía)
                    brain = Brain()
                    brain.enable_standard_laws()
                    for i in range(100): brain.add_neuron(f"N{i}")
                    
                    # Definir grupos para re-crear
                    sensors = ["S_LEFT", "S_CENTER", "S_RIGHT", "S_M_LEFT", "S_M_RIGHT"]
                    pain_sensors = ["P_LEFT", "P_RIGHT"]
                    motors = ["M_LEFT", "M_RIGHT"]
                    
                    for s in sensors + pain_sensors + motors: brain.add_neuron(s)
                    
                    # Re-instanciar instintos
                    brain.add_edge("P_LEFT", "M_RIGHT", 2.0) 
                    brain.add_edge("P_RIGHT", "M_LEFT", 2.0)
                    brain.add_edge("S_M_LEFT", "M_LEFT", 0.2)
                    brain.add_edge("S_M_RIGHT", "M_RIGHT", 0.2)
                    # Reiniciar organismo
                    organism = Organism(SCREEN_WIDTH//3, SCREEN_HEIGHT//2)
                    tick = 0
                    motor_activity = {"M_LEFT": 0, "M_RIGHT": 0}

        # --- LÓGICA PRINCIPAL (Fuera del bucle de eventos) ---
        if organism.alive:
            # 1. INPUT SENSORIAL (Vista, Ratón y DOLOR)
            s_data = organism.get_sensor_data(obstacles)
            for i in range(3):
                if s_data[i] > 0.1: brain.nodes[sensors[i]].inject(s_data[i] * 0.4)
                
                # --- ACTIVACIÓN DE NOCICEPTORES ---
                # Si la proximidad es extrema (>0.7), se activa el dolor
                if s_data[i] > 0.7:
                    if i == 0: brain.nodes["P_LEFT"].inject(0.8)  # Dolor izquierda
                    if i == 2: brain.nodes["P_RIGHT"].inject(0.8) # Dolor derecha
                    if i == 1: # Si es el centro, inyectamos en ambos para que gire a algún lado
                        brain.nodes["P_LEFT"].inject(0.4)
                        brain.nodes["P_RIGHT"].inject(0.4)

            # Sensores del Ratón
            to_mouse = (mouse_pos - organism.pos)
            if to_mouse.length() > 0:
                angle_to_mouse = math.atan2(to_mouse.y, to_mouse.x)
                diff_angle = (angle_to_mouse - organism.angle + math.pi) % (2 * math.pi) - math.pi
                power = 0.8
                if diff_angle < -0.2: brain.nodes["S_M_LEFT"].inject(power)
                elif diff_angle > 0.2: brain.nodes["S_M_RIGHT"].inject(power)

            # 2. PROCESAMIENTO
            brain.tick()
            
            # 3. OUTPUT MOTOR
            diff = motor_activity["M_RIGHT"] - motor_activity["M_LEFT"]
            organism.update(max(-1, min(1, diff)))
            
            motor_activity["M_LEFT"] *= 0.8
            motor_activity["M_RIGHT"] *= 0.8
            
            # 4. RECOMPENSA Y DOLOR
            dist_to_mouse = organism.pos.distance_to(mouse_pos)
            
            # Placer
            if dist_to_mouse < 200:
                reward = (200 - dist_to_mouse) / 200
                brain.dopamine_level = min(1.0, brain.dopamine_level + reward * 0.15)
            else:
                brain.dopamine_level *= 0.95

            # Miedo/Dolor Preventivo
            max_proximity = max(s_data)
            if max_proximity > 0.5:
                # El dolor resta dopamina (LTD)
                punishment = (max_proximity - 0.5) * 0.3
                brain.dopamine_level = max(-0.4, brain.dopamine_level - punishment)
            
            # 5. CASTIGO FINAL (Colisión)
            if not organism.alive:
                brain.dopamine_level = -0.8
                screen.fill(NEON_RED)
                pygame.display.flip()
                pygame.time.delay(80)
                organism = Organism(SCREEN_WIDTH//3, SCREEN_HEIGHT//2)
                for n in brain.nodes.values(): n.activation = -3.0 

        
        # --- RENDERIZADO ---
        # Dibujar Organismo y Sensores
        pygame.draw.circle(screen, NEON_GREEN, (int(organism.pos.x), int(organism.pos.y)), organism.radius, 2)
        for i, s_angle in enumerate(organism.sensor_angles):
            ray_angle = organism.angle + s_angle
            ray_end = organism.pos + pygame.Vector2(math.cos(ray_angle), math.sin(ray_angle)) * organism.sensor_ranges[i]
            pygame.draw.line(screen, NEON_BLUE if organism.sensor_ranges[i] > 40 else NEON_RED, organism.pos, ray_end, 1)

        # Dibujar ACTIVIDAD CEREBRAL (Panel derecho)
        panel_x = SCREEN_WIDTH - 300
        font_small = pygame.font.SysFont("Arial", 14)
        screen.blit(font_small.render("ACTIVIDAD CEREBRAL (TIEMPO REAL)", True, (100, 100, 150)), (panel_x, 20))
        
        for n in brain.nodes.values():
            nx = panel_x + int(n.embedding["position"][0] * 250)
            ny = 60 + int(n.embedding["position"][1] * 250)
            
            base_color = (50, 50, 80)
            if tick - n.last_spike_tick < 5:
                base_color = NEON_PURPLE if n.embedding["type"] == "excitatory" else NEON_BLUE
            
            pygame.draw.circle(screen, base_color, (nx, ny), 3)

        # UI Info
        font = pygame.font.SysFont("Arial", 18)
        d_color = NEON_GREEN if brain.dopamine_level >= 0 else NEON_RED
        screen.blit(font.render(f"Dopamina / Placer: {brain.dopamine_level:.2f}", True, d_color), (20, SCREEN_HEIGHT - 40))
        screen.blit(font.render(f"E/I Balance: 80/20", True, (150, 150, 150)), (300, SCREEN_HEIGHT - 40))
        screen.blit(font.render(f"Sinapsis: {len(brain.edges)//2}", True, NEON_BLUE), (500, SCREEN_HEIGHT - 40))



        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()

if __name__ == "__main__":
    main()
