import pygame
import sys
import math

class GraphEngine:
    """
    A premium interactive graphics engine for Pygame.
    Features: Panning, Zooming, Node Dragging, and Modern (Shadcn-like) Modals.
    """

    # Design Tokens (Shadcn-inspired Palette)
    COLORS = {
        "background": (10, 10, 10),      # Darker Background
        "node_fill": (25, 25, 35, 200),  # Muted Slate
        "node_border": (50, 100, 250),   # Vibrant Accents
        "node_text": (240, 240, 245),
        "edge": (45, 45, 60),
        "edge_highlight": (80, 140, 255),
        "glow": (60, 120, 255, 30),
        "modal_bg": (20, 20, 25),        # Shadcn Card
        "modal_border": (40, 40, 50),    # Subtle Border
        "modal_overlay": (0, 0, 0, 160), # Backdrop
        "text_muted": (160, 160, 180)    # Subtitle text
    }

    def __init__(self, width: int = 1200, height: int = 800):
        pygame.init()
        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((self.width, self.height), pygame.RESIZABLE)
        pygame.display.set_caption("Antigravity Graph Engine")
        self.clock = pygame.time.Clock()
        
        # Load modern fonts
        try:
            self.font_title = pygame.font.SysFont("Inter, Roboto, Arial", 24, bold=True)
            self.font_body = pygame.font.SysFont("Inter, Roboto, Arial", 18)
            self.font_ui = pygame.font.SysFont("Inter, Roboto, Arial", 14)
        except:
            self.font_title = pygame.font.Font(None, 28)
            self.font_body = pygame.font.Font(None, 20)
            self.font_ui = pygame.font.Font(None, 16)
        
        # Interaction State
        self.offset_x = 0
        self.offset_y = 0
        self.zoom = 1.0
        self.dragging_view = False
        self.dragging_node = None
        self.selected_node = None
        self.click_start_pos = (0, 0)
        
        self.running = True
        self.node_positions = {}

    def _draw_glass_circle(self, surface, center, radius, color, border_color, glow_color):
        radius = max(1, int(radius * self.zoom))
        if radius < 2: return

        # Glow effect
        glow_size = int(radius * 2.2)
        glow_surf = pygame.Surface((glow_size * 2, glow_size * 2), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, glow_color, (glow_size, glow_size), glow_size)
        surface.blit(glow_surf, (center[0] - glow_size, center[1] - glow_size), special_flags=pygame.BLEND_ADD)

        # Body
        circle_surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(circle_surf, color, (radius, radius), radius)
        surface.blit(circle_surf, (center[0] - radius, center[1] - radius))

        # Sharp Border
        pygame.draw.circle(surface, border_color, center, radius, 2)

    def _draw_modal(self, name, data):
        """Draws a modern shadcn-like modal card."""
        modal_w, modal_h = 320, 200
        modal_x = (self.width - modal_w) // 2
        modal_y = (self.height - modal_h) // 2
        
        # Overlay
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill(self.COLORS["modal_overlay"])
        self.screen.blit(overlay, (0, 0))

        # Modal Card Shadow/Glow
        shadow_rect = pygame.Rect(modal_x - 4, modal_y - 4, modal_w + 8, modal_h + 8)
        pygame.draw.rect(self.screen, (0, 0, 0, 50), shadow_rect, border_radius=12)

        # Modal Main Body
        modal_rect = pygame.Rect(modal_x, modal_y, modal_w, modal_h)
        pygame.draw.rect(self.screen, self.COLORS["modal_bg"], modal_rect, border_radius=10)
        pygame.draw.rect(self.screen, self.COLORS["modal_border"], modal_rect, 1, border_radius=10)

        # Header
        title_surf = self.font_title.render(f"Node: {name}", True, self.COLORS["node_text"])
        self.screen.blit(title_surf, (modal_x + 20, modal_y + 20))
        
        # Divider
        pygame.draw.line(self.screen, self.COLORS["modal_border"], (modal_x + 20, modal_y + 55), (modal_x + modal_w - 20, modal_y + 55))

        # Content
        y_offset = 75
        labels = ["X Coordinate", "Y Coordinate", "Dimensions"]
        values = [f"{data[0]:.2f}", f"{data[1]:.2f}", f"{len(data)}"]
        
        for label, val in zip(labels, values):
            lbl_surf = self.font_ui.render(label, True, self.COLORS["text_muted"])
            val_surf = self.font_body.render(val, True, self.COLORS["node_text"])
            self.screen.blit(lbl_surf, (modal_x + 20, modal_y + y_offset))
            self.screen.blit(val_surf, (modal_x + 20, modal_y + y_offset + 20))
            y_offset += 45

        # Footer Instruction
        close_text = self.font_ui.render("Click outside to close", True, self.COLORS["text_muted"])
        self.screen.blit(close_text, (modal_x + modal_w // 2 - close_text.get_width() // 2, modal_y + modal_h - 25))

    def _to_screen(self, coords):
        x = (coords[0] * 50 * self.zoom) + self.width // 2 + self.offset_x
        y = (coords[1] * 50 * self.zoom) + self.height // 2 + self.offset_y
        return int(x), int(y)

    def _to_world(self, pos):
        wx = (pos[0] - self.width // 2 - self.offset_x) / (50 * self.zoom)
        wy = (pos[1] - self.height // 2 - self.offset_y) / (50 * self.zoom)
        return wx, wy

    def render(self, graph_obj):
        if not graph_obj.graph:
            print("Engine: Graph is empty.")
            return

        while self.running:
            mouse_pos = pygame.mouse.get_pos()
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                
                elif event.type == pygame.VIDEORESIZE:
                    self.width, self.height = event.size
                    self.screen = pygame.display.set_mode((self.width, self.height), pygame.RESIZABLE)

                elif event.type == pygame.MOUSEBUTTONDOWN:
                    self.click_start_pos = mouse_pos
                    if self.selected_node:
                        # Close modal if clicked outside
                        modal_rect = pygame.Rect((self.width - 320) // 2, (self.height - 200) // 2, 320, 200)
                        if not modal_rect.collidepoint(mouse_pos):
                            self.selected_node = None
                        continue

                    if event.button == 1:
                        for name, pos in self.node_positions.items():
                            dist = math.hypot(pos[0] - mouse_pos[0], pos[1] - mouse_pos[1])
                            if dist < 25 * self.zoom:
                                self.dragging_node = name
                                break
                        if not self.dragging_node:
                            self.dragging_view = True
                    elif event.button == 3:
                        self.dragging_view = True
                    elif event.button == 4: self.zoom *= 1.1
                    elif event.button == 5: self.zoom /= 1.1
                
                elif event.type == pygame.MOUSEBUTTONUP:
                    # Handle selection (click vs drag)
                    if not self.selected_node and event.button == 1:
                        moved_dist = math.hypot(mouse_pos[0] - self.click_start_pos[0], mouse_pos[1] - self.click_start_pos[1])
                        if moved_dist < 5: # If it was a static click
                            for name, pos in self.node_positions.items():
                                dist = math.hypot(pos[0] - mouse_pos[0], pos[1] - mouse_pos[1])
                                if dist < 25 * self.zoom:
                                    self.selected_node = name
                                    break
                    
                    self.dragging_view = False
                    self.dragging_node = None
                
                elif event.type == pygame.MOUSEMOTION:
                    dx, dy = event.rel
                    if self.dragging_view:
                        self.offset_x += dx
                        self.offset_y += dy
                    elif self.dragging_node:
                        wx, wy = self._to_world(mouse_pos)
                        graph_obj.graph[self.dragging_node] = [wx, wy]

            self.screen.fill(self.COLORS["background"])
            
            # Draw Graph
            self.node_positions = {}
            for name, coords in graph_obj.graph.items():
                self.node_positions[name] = self._to_screen(coords)

            for edge in graph_obj.edges:
                u_pos, v_pos = self.node_positions.get(edge[0]), self.node_positions.get(edge[1])
                if u_pos and v_pos:
                    pygame.draw.line(self.screen, self.COLORS["edge"], u_pos, v_pos, max(1, int(2 * self.zoom)))

            for name, pos in self.node_positions.items():
                is_selected = (name == self.selected_node)
                border = self.COLORS["node_border"] if not is_selected else (255, 255, 255)
                self._draw_glass_circle(self.screen, pos, 25, self.COLORS["node_fill"], border, self.COLORS["glow"])
                
                if self.zoom > 0.4:
                    text_surf = self.font_ui.render(name, True, self.COLORS["node_text"])
                    self.screen.blit(text_surf, text_surf.get_rect(center=(pos[0], pos[1] + int(40 * self.zoom))))

            # Draw Modal if selected
            if self.selected_node:
                self._draw_modal(self.selected_node, graph_obj.graph[self.selected_node])

            # UI Info
            info = self.font_ui.render(f"Zoom: {self.zoom:.2f} | Nodes: {len(graph_obj.graph)}", True, self.COLORS["text_muted"])
            self.screen.blit(info, (10, self.height - 25))

            pygame.display.flip()
            self.clock.tick(60)

        pygame.quit()

if __name__ == "__main__":
    class MockGraph:
        def __init__(self):
            self.graph = {"Demo Node": [0, 0]}
            self.edges = []
    engine = GraphEngine()
    engine.render(MockGraph())
