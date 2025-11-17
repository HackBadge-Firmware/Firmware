# Juego tipo Jumpy Box (Salto Simple sobre Obstáculos Inferiores).

import time
# Se elimina 'import random' ya que no se utiliza en esta versión.

# --- CONFIGURACIÓN DE ELEMENTOS ---
BOX_SIZE = 4            # Tamaño del cuadrado jugable
OBSTACLE_WIDTH = 8      # Ancho del obstáculo
OBSTACLE_HEIGHT = 8     # Altura del obstáculo
OBSTACLE_SPEED = -2.0   # Velocidad de desplazamiento horizontal (negativa = hacia la izquierda)
JUMP_IMPULSE = -5.0     # Impulso vertical inicial del salto (negativo = hacia arriba)
GRAVITY = 0.5           # Fuerza que tira del cuadro hacia abajo (termina el salto)
TIME_STEP = 0.04        # Controla la velocidad de simulación
SPAWN_INTERVAL = 1.5    # Tiempo entre la aparición de nuevas barreras

# Posición Y fija en el "suelo" (la parte inferior de la pantalla)
FLOOR_Y = 64 - BOX_SIZE

# --- CLASES DE JUEGO ---

class GameObject:
    """Clase base para el cuadro y las barreras."""
    def __init__(self, x, y, w, h, dx=0, dy=0):
        self.x = float(x)
        self.y = float(y)
        self.w = w
        self.h = h
        self.dx = float(dx)
        self.dy = float(dy)

    def move(self):
        """Actualiza la posición del objeto."""
        self.x += self.dx
        self.y += self.dy
    
    def apply_gravity(self):
        """Aplica gravedad al objeto para terminar el salto."""
        self.dy += GRAVITY
        
    def draw(self, oled):
        """Dibuja el objeto en la pantalla OLED."""
        if 0 <= self.x < 128 and 0 <= self.y < 64:
             oled.fill_rect(int(self.x), int(self.y), self.w, self.h, 1)

    def is_collision(self, other):
        """Verifica la colisión AABB."""
        return (self.x < other.x + other.w and
                self.x + self.w > other.x and
                self.y < other.y + other.h and
                self.y + self.h > other.y)

# --- VARIABLES GLOBALES DE JUEGO ---
box = None
obstacles = []
last_spawn_time = 0

def reset_game():
    """Inicializa o reinicia todas las variables de juego."""
    global box, obstacles, last_spawn_time
    
    # El cuadro jugable se inicia en el suelo
    box_x = 20
    box = GameObject(box_x, FLOOR_Y, BOX_SIZE, BOX_SIZE, dx=0, dy=0)
    
    obstacles = []
    last_spawn_time = time.time()

def spawn_obstacle():
    """Genera un nuevo obstáculo inferior."""
    global obstacles
    
    # El obstáculo siempre se genera en el suelo
    obs_y = 64 - OBSTACLE_HEIGHT
    
    # x=128 (nace fuera de la pantalla)
    obstacle = GameObject(128, obs_y, OBSTACLE_WIDTH, OBSTACLE_HEIGHT, dx=OBSTACLE_SPEED)
    
    obstacles.append(obstacle)

def update_game_state():
    """Actualiza la posición de todos los objetos y maneja colisiones."""
    global last_spawn_time, obstacles
    
    current_time = time.time()
    
    # Generación de obstáculos
    if current_time - last_spawn_time > SPAWN_INTERVAL:
        spawn_obstacle()
        last_spawn_time = current_time

    # Aplicar gravedad y mover el cuadro (solo si está en el aire)
    if box.y < FLOOR_Y:
        box.apply_gravity()
        
    box.move()
    
    # Aterrizaje: Si el cuadro toca el suelo, detiene el movimiento vertical.
    if box.y >= FLOOR_Y:
        box.y = FLOOR_Y
        box.dy = 0
    
    # Mover las barreras
    for obs in obstacles: 
        obs.move()
    
    # --- Detección de Colisiones ---
    
    # 1. Colisión contra barreras
    for obs in obstacles:
        if box.is_collision(obs):
            return False # GAME OVER

    # Limpieza de obstáculos que están fuera de pantalla
    # Se eliminan si pasan del borde izquierdo (x < 0)
    obstacles = [obs for obs in obstacles if obs.x + obs.w > 0] 

    return True

def handle_input(action):
    """Maneja el salto del cuadro."""
    global box
    
    # Solo permite saltar si el cuadro está en el suelo (dy == 0)
    if (action == "UP" or action == "RIGHT") and box.dy == 0: 
        box.dy = JUMP_IMPULSE # Asignar el impulso hacia arriba

def draw_game(oled):
    """Dibuja todos los elementos en el OLED."""
    oled.fill(0)
    
    # Dibujar suelo (línea para referencia)
    oled.hline(0, 64 - 1, 128, 1)

    # Dibujar cuadro
    box.draw(oled)

    # Dibujar barreras
    for obs in obstacles: obs.draw(oled)

    oled.show()

def game_over(oled, controls):
    """Maneja la pantalla de Game Over y espera una acción."""
    oled.fill(0)
    oled.text("GAME OVER", 30, 20) 
    oled.text("UP  = retry", 20, 40)
    oled.text("ENTER = menu", 5, 55)
    oled.show()

    while True:
        action = controls.get_action()
        if action == "UP":
            return "RETRY"
        if action == "ENTER":
            return "EXIT"
        time.sleep_ms(80)

def run(oled, controls):
    """Función principal llamada desde el menú (ENTRY POINT)."""

    while True:
        reset_game()
        running = True
        
        while running:
            action = controls.get_action()
            
            if action == "ENTER":
                return # salir al menú
            
            handle_input(action)
            running = update_game_state()
            draw_game(oled)
            time.sleep(TIME_STEP)

        # Si pierde: pantalla de game over
        result = game_over(oled, controls)

        if result == "EXIT":
            return