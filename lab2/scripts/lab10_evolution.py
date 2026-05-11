import pygame
import random
import math
import pyhoox
from lib.brain import Brain

# --- CONFIGURACIÓN ESTÉTICA ---
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
FPS = 60
BG_COLOR = (5, 5, 10)
NEON_BLUE = (0, 150, 255)
NEON_GREEN = (0, 255, 100)
NEON_RED = (255, 50, 50)
NEON_PURPLE = (200, 50, 255)

class Organism:
    def __init__(self, x, y):
        self.pos = pygame.Vector2(x, y)
        self.angle = random.uniform(0, 2*math.pi)
        self.speed = 2.0
        self.radius = 15
        self.alive = True
        self.sensor_ranges = [0, 0, 0]
        self.sensor_angles = [-math.pi/4, 0, math.pi/4]
        self.sensor_length = 200

    def get_sensor_data(self):
        self.sensor_ranges = [self.sensor_length] * 3
        for i, s_angle in enumerate(self.sensor_angles):
            ray_angle = self.angle + s_angle
            ray_end = self.pos + pygame.Vector2(math.cos(ray_angle), math.sin(ray_angle)) * self.sensor_length
            if ray_end.x < 0: self.sensor_ranges[i] = min(self.sensor_ranges[i], self.pos.x / -math.cos(ray_angle) if math.cos(ray_angle) != 0 else self.sensor_length)
            if ray_end.x > SCREEN_WIDTH: self.sensor_ranges[i] = min(self.sensor_ranges[i], (SCREEN_WIDTH - self.pos.x) / math.cos(ray_angle) if math.cos(ray_angle) != 0 else self.sensor_length)
            if ray_end.y < 0: self.sensor_ranges[i] = min(self.sensor_ranges[i], self.pos.y / -math.sin(ray_angle) if math.sin(ray_angle) != 0 else self.sensor_length)
            if ray_end.y > SCREEN_HEIGHT: self.sensor_ranges[i] = min(self.sensor_ranges[i], (SCREEN_HEIGHT - self.pos.y) / math.sin(ray_angle) if math.sin(ray_angle) != 0 else self.sensor_length)
        return [(self.sensor_length - r) / self.sensor_length for r in self.sensor_ranges]

    def update(self, turn):
        self.angle += turn * 0.1
        self.pos += pygame.Vector2(math.cos(self.angle), math.sin(self.angle)) * self.speed
        if self.pos.x < 0 or self.pos.x > SCREEN_WIDTH or self.pos.y < 0 or self.pos.y > SCREEN_HEIGHT:
            self.alive = False

def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Lab 10: Dynamic Evolution & Neurogenesis")
    clock = pygame.time.Clock()
    
    brain = Brain()
    brain.enable_standard_laws()
    
    # Pool inicial pequeño
    for i in range(50): brain.add_neuron(f"N{i}")
    sensors = ["S_LEFT", "S_CENTER", "S_RIGHT", "S_M_LEFT", "S_M_RIGHT"]
    pain_sensors = ["P_LEFT", "P_RIGHT"]
    motors = ["M_LEFT", "M_RIGHT"]
    for s in sensors + pain_sensors + motors: brain.add_neuron(s)
    
    # Instintos
    brain.add_edge("P_LEFT", "M_RIGHT", 2.0)
    brain.add_edge("P_RIGHT", "M_LEFT", 2.0)
    brain.add_edge("S_M_LEFT", "M_LEFT", 0.2)
    brain.add_edge("S_M_RIGHT", "M_RIGHT", 0.2)
    
    organism = Organism(SCREEN_WIDTH//3, SCREEN_HEIGHT//2)
    running = True
    tick = 0
    motor_activity = {"M_LEFT": 0, "M_RIGHT": 0}
    recent_activity = [] # Historial para neurogenesis

    @pyhoox.hook("neuron_spike")
    def handler(brain, neuron, tick):
        if neuron.id in motor_activity: motor_activity[neuron.id] += 1

    while running:
        screen.fill(BG_COLOR)
        tick += 1
        mouse_pos = pygame.Vector2(pygame.mouse.get_pos())
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT: running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                main() # Reinicio recursivo simple para el lab
                return

        if organism.alive:
            s_data = organism.get_sensor_data()
            for i in range(3):
                if s_data[i] > 0.1: brain.nodes[sensors[i]].inject(s_data[i] * 0.4)
                if s_data[i] > 0.7:
                    if i == 0: brain.nodes["P_LEFT"].inject(0.8)
                    if i == 2: brain.nodes["P_RIGHT"].inject(0.8)
            
            to_mouse = (mouse_pos - organism.pos)
            if to_mouse.length() > 0:
                diff_angle = (math.atan2(to_mouse.y, to_mouse.x) - organism.angle + math.pi) % (2 * math.pi) - math.pi
                if diff_angle < -0.2: brain.nodes["S_M_LEFT"].inject(0.8)
                elif diff_angle > 0.2: brain.nodes["S_M_RIGHT"].inject(0.8)

            brain.tick()
            
            # --- LEY DE NEUROGÉNESIS (Aburrimiento) ---
            # Contamos disparos en este tick
            spikes = len([n for n in brain.nodes.values() if n.last_spike_tick == tick])
            recent_activity.append(spikes)
            if len(recent_activity) > 200: recent_activity.pop(0)
            
            avg_activity = sum(recent_activity) / len(recent_activity) if recent_activity else 0
            if avg_activity < 0.5 and tick % 100 == 0:
                # El cerebro está "aburrido", creamos neurona nueva
                new_id = f"EVO_{tick}"
                brain.add_neuron(new_id)
                # Le damos una posición central para que se conecte rápido
                brain.nodes[new_id].embedding["position"] = (0.5 + random.uniform(-0.1, 0.1), 0.5 + random.uniform(-0.1, 0.1), 0.5)

            # --- LEY DE APOPTOSIS (Muerte por desuso) ---
            if tick % 5000 == 0:
                to_delete = []
                for n_id, n in brain.nodes.items():
                    if n_id not in sensors + pain_sensors + motors:
                        if tick - n.last_spike_tick > 10000: # 10k ticks sin disparar
                            to_delete.append(n_id)
                for n_id in to_delete:
                    # En nuestro Graph simple, borrar un nodo requiere limpiar aristas
                    del brain.nodes[n_id]
                    brain.adjacency[n_id] = [] # Limpiamos salida
                    # Limpiamos entradas (un poco costoso en este Graph pero necesario)
                    for src in brain.adjacency:
                        if n_id in brain.adjacency[src]: brain.adjacency[src].remove(n_id)

            diff = motor_activity["M_RIGHT"] - motor_activity["M_LEFT"]
            organism.update(max(-1, min(1, diff)))
            motor_activity["M_LEFT"] *= 0.8
            motor_activity["M_RIGHT"] *= 0.8
            
            dist_to_mouse = organism.pos.distance_to(mouse_pos)
            if dist_to_mouse < 200:
                brain.dopamine_level = min(1.0, brain.dopamine_level + 0.05)
            else:
                brain.dopamine_level *= 0.98
            
            if not organism.alive:
                organism = Organism(SCREEN_WIDTH//3, SCREEN_HEIGHT//2)
                brain.dopamine_level = -0.5
        
        # RENDER
        pygame.draw.circle(screen, NEON_GREEN, (int(organism.pos.x), int(organism.pos.y)), organism.radius, 2)
        pygame.draw.circle(screen, (0, 40, 20), mouse_pos, 200, 1)
        
        # Panel Actividad
        panel_x = SCREEN_WIDTH - 300
        pygame.draw.rect(screen, (15, 15, 25), (panel_x, 0, 300, SCREEN_HEIGHT))
        for n in brain.nodes.values():
            nx = panel_x + int(n.embedding["position"][0] * 250)
            ny = 60 + int(n.embedding["position"][1] * 250)
            color = NEON_PURPLE if tick - n.last_spike_tick < 5 else (40, 40, 60)
            pygame.draw.circle(screen, color, (nx, ny), 3)

        # UI
        font = pygame.font.SysFont("Arial", 16)
        screen.blit(font.render(f"Neuronas: {len(brain.nodes)}", True, NEON_BLUE), (20, SCREEN_HEIGHT-60))
        screen.blit(font.render(f"Actividad Avg: {avg_activity:.2f}", True, NEON_PURPLE), (20, SCREEN_HEIGHT-40))
        pygame.display.flip()
        clock.tick(FPS)

if __name__ == "__main__": main()
