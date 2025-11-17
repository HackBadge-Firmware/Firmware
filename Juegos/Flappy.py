# Juego tipo Jumpy Box (Flappy Bird simplificado) para OLED.

import time
import random

# --- CONFIGURACIÓN DE ELEMENTOS ---
BOX_SIZE = 3            # Tamaño del cuadrado jugable
GAP_HEIGHT = 23         # Espacio vertical entre las barreras superior e inferior
MAX_OBSTACLES = 3       # Máximo de barreras en pantalla
OBSTACLE_SPEED = -1.5   # Velocidad de desplazamiento horizontal (negativa = hacia la izquierda)
GRAVITY = 0.4           # Fuerza que tira del cuadro hacia abajo
JUMP_IMPULSE = -5.0     # Impulso vertical al saltar (negativo = hacia arriba)
TIME_STEP = 0.05        # Controla la velocidad de simulación (pausa por iteración)
SPAWN_INTERVAL = 3.0    # Tiempo entre la aparición de nuevas barreras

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
        """Aplica gravedad al objeto (solo para el cuadro)."""
        self.dy += GRAVITY
        
    def draw(self, oled):
        """Dibuja el objeto en la pantalla OLED."""
        # Se dibuja en toda el área (0 a 64)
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
    
    # El cuadro jugable se inicia a la izquierda
    box_x = 20
    box_y = (64 - BOX_SIZE) // 2
    box = GameObject(box_x, box_y, BOX_SIZE, BOX_SIZE, dx=0)
    
    obstacles = []
    last_spawn_time = time.time()

def spawn_obstacle():
    """Genera un nuevo par de barreras (superior e inferior)."""
    global obstacles
    
    # 1. Calcular la posición vertical del hueco central
    # 64 - GAP_HEIGHT es la altura máxima que puede tener la barrera superior.
    # El +1 y -1 es para evitar generar justo en los bordes.
    max_top_h = 64 - GAP_HEIGHT - 1 
    top_h = random.randint(5, max_top_h - 5) 
    
    # 2. Crear barrera superior
    # x=128 (nace fuera de la pantalla)
    # y=0 (empieza arriba)
    # h=top_h (altura calculada)
    top_bar = GameObject(128, 0, 8, top_h, dx=OBSTACLE_SPEED)
    
    # 3. Crear barrera inferior
    # y=top_h + GAP_HEIGHT (el espacio vertical + la altura de la barrera superior)
    # h=64 - (top_h + GAP_HEIGHT) (el resto de la pantalla)
    bottom_y = top_h + GAP_HEIGHT
    bottom_h = 64 - bottom_y
    bottom_bar = GameObject(128, bottom_y, 8, bottom_h, dx=OBSTACLE_SPEED)
    
    obstacles.append(top_bar)
    obstacles.append(bottom_bar)

def update_game_state():
    """Actualiza la posición de todos los objetos y maneja colisiones."""
    global last_spawn_time, obstacles
    
    current_time = time.time()
    
    # Generación de obstáculos
    if current_time - last_spawn_time > SPAWN_INTERVAL and len(obstacles) < MAX_OBSTACLES * 2:
        spawn_obstacle()
        last_spawn_time = current_time

    # Aplicar gravedad y mover el cuadro
    box.apply_gravity()
    box.move()
    
    # Mover las barreras
    for obs in obstacles: 
        obs.move()
    
    # --- Detección de Colisiones ---
    
    # 1. Colisión contra límites de pantalla (arriba/abajo)
    #if box.y < 0 or box.y + box.h > 64:
    #    return False # GAME OVER
        
    # 2. Colisión contra barreras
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
    
    # Usamos UP o RIGHT para saltar
    if action == "UP" or action == "RIGHT": 
        box.dy = JUMP_IMPULSE # Asignar el impulso hacia arriba

def draw_game(oled):
    """Dibuja todos los elementos en el OLED."""
    oled.fill(0)
    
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
            time.sleep(TIME_STEP) # Usamos TIME_STEP para control fino de la velocidad

        # Si pierde: pantalla de game over
        result = game_over(oled, controls)

        if result == "EXIT":
            return  