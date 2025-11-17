# Juego tipo Shooter Clásico (nave a la izquierda, enemigos vienen de la derecha).
# Se ha eliminado el sistema de puntuación.

import time
import random

# --- CONFIGURACIÓN DE ELEMENTOS ---
SHIP_WIDTH = 5
SHIP_HEIGHT = 7
ASTEROID_SIZE = 5
BULLET_WIDTH = 5
BULLET_HEIGHT = 1
MAX_SPEED = 0.015
SPAWN_INTERVAL = 1.0 # Intervalo de aparición de asteroides

# --- CLASES DE JUEGO ---

class GameObject:
    """Clase base para la nave, asteroides y balas."""
    def __init__(self, x, y, w, h, dx, dy=0):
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

    def draw(self, oled):
        """Dibuja el objeto en la pantalla OLED."""
        # El área de dibujo es toda la pantalla (y >= 0)
        if 0 <= self.x < 128 and 0 <= self.y < 64:
             oled.fill_rect(int(self.x), int(self.y), self.w, self.h, 1)

    def is_collision(self, other):
        """Verifica la colisión AABB."""
        return (self.x < other.x + other.w and
                self.x + self.w > other.x and
                self.y < other.y + other.h and
                self.y + self.h > other.y)

# --- VARIABLES GLOBALES DE JUEGO (Se inicializan en reset_game) ---
ship = None
asteroids = []
bullets = []
game_speed = 0.04
last_spawn_time = 0

def reset_game():
    """Inicializa o reinicia todas las variables de juego."""
    global ship, asteroids, bullets, game_speed, last_spawn_time
    
    # Nave a la izquierda de la pantalla
    ship_x = 5
    ship_y = (64 - SHIP_HEIGHT) // 2
    ship = GameObject(ship_x, ship_y, SHIP_WIDTH, SHIP_HEIGHT, dx=0)
    
    asteroids = []
    bullets = []
    game_speed = 0.04 # Velocidad inicial
    last_spawn_time = time.time()

def update_game_state():
    """Actualiza la posición de todos los objetos, maneja colisiones y dificultad."""
    global game_speed, last_spawn_time, asteroids, bullets

    current_time = time.time()

    # Generación de asteroides
    if current_time - last_spawn_time > SPAWN_INTERVAL:
        # Los asteroides se generan en toda el área vertical (0 a 64 - ASTEROID_SIZE)
        y_pos = random.randint(0, 64 - ASTEROID_SIZE)
        # Los asteroides nacen en la derecha (x=128) y se mueven a la izquierda (dx negativo)
        speed_x = random.uniform(0.5, 1.5)
        asteroids.append(GameObject(128, y_pos, ASTEROID_SIZE, ASTEROID_SIZE, dx=-speed_x))
        last_spawn_time = current_time

    # Mover objetos
    for bullet in bullets: bullet.move()
    for asteroid in asteroids: asteroid.move()
        
    # Colisión bala-asteroide
    asteroids_to_remove = []
    bullets_to_remove = []

    for asteroid in asteroids:
        for bullet in bullets:
            if asteroid not in asteroids_to_remove and bullet not in bullets_to_remove:
                if asteroid.is_collision(bullet):
                    asteroids_to_remove.append(asteroid)
                    bullets_to_remove.append(bullet)
                    break
    
    asteroids = [a for a in asteroids if a not in asteroids_to_remove]
    bullets = [b for b in bullets if b not in bullets_to_remove]

    # 1. Colisión nave-asteroide (GAME OVER)
    for asteroid in asteroids:
        if ship.is_collision(asteroid):
            return False 
            
    # 2. Asteroides que pasan el borde izquierdo (GAME OVER)
    for asteroid in asteroids:
        if asteroid.x < 0:
            return False # Pierde
            
    # Limpieza de objetos fuera de pantalla
    bullets = [b for b in bullets if b.x < 128]
    asteroids = [a for a in asteroids if a.x > 0 - ASTEROID_SIZE]

    return True

def handle_input(action):
    """Maneja el movimiento de la nave y los disparos."""
    global bullets, ship
    
    # Mover nave (UP/DOWN)
    if action == "UP": ship.y -= 5
    elif action == "DOWN": ship.y += 5

    # Limitar el movimiento de la nave al área vertical (0 a 64 - SHIP_HEIGHT)
    ship.y = max(0, min(64 - SHIP_HEIGHT, ship.y))

    # Disparar (RIGHT)
    if action == "RIGHT":
        if len(bullets) < 5:
            # La bala sale de la nave y va hacia la derecha (dx=5)
            new_bullet = GameObject(ship.x + SHIP_WIDTH,
                                    ship.y + ship.h//2 - BULLET_HEIGHT//2,
                                    BULLET_WIDTH, BULLET_HEIGHT,
                                    dx=5)
            bullets.append(new_bullet)

def draw_game(oled):
    """Dibuja todos los elementos en el OLED."""
    oled.fill(0)
    
    # Dibujar nave
    ship.draw(oled)

    # Dibujar otros objetos
    for bullet in bullets: bullet.draw(oled)
    for asteroid in asteroids: asteroid.draw(oled)

    oled.show()

def game_over(oled, controls):
    """Maneja la pantalla de Game Over y espera una acción."""
    oled.fill(0)
    # Posición ajustada para mejor centrado:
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
            time.sleep(game_speed)

        # Si pierde: pantalla de game over
        result = game_over(oled, controls)

        if result == "EXIT":
            return