# Juego Snake adaptado para control universal desde el menú.

import time
import urandom

# ====== CONFIGURACIÓN DEL JUEGO ======
GRID = 4                     # tamaño de celda
WIDTH = 128 // GRID          # 32 columnas
HEIGHT = 64 // GRID          # 16 filas

def random_pos():
    """Posición aleatoria dentro del grid."""
    # Se mantiene la función de aleatoriedad original
    return urandom.getrandbits(8) % WIDTH, urandom.getrandbits(8) % HEIGHT

def draw_pixel(oled, x, y):
    """Dibuja un bloque de la serpiente/comida."""
    # Asegura que el pixel se dibuja en el grid correcto
    oled.fill_rect(x * GRID, y * GRID, GRID, GRID, 1)

# ====== GAME OVER ======
def game_over(oled, controls, score):
    """Maneja la pantalla de Game Over y espera una acción (UP=retry, ENTER=exit)."""
    oled.fill(0)
    oled.text(" GAME OVER ", 30, 10)
    oled.text("Score: {}".format(score), 5, 25)
    oled.text("UP  = retry", 20, 40)
    oled.text("ENTER = menu", 5, 55)
    oled.show()

    while True:
        action = controls.get_action()
        if action == "UP":
            return "RETRY"
        if action == "ENTER":
            return "EXIT"
        time.sleep_ms(80) # Pequeña pausa para evitar rebotes

def run(oled, controls):
    """Función principal llamada desde el menú."""

    while True:
        # === Estado Inicial/Reset del juego ===
        snake = [(WIDTH // 2, HEIGHT // 2)]
        direction = (1, 0)  # (dx, dy) = derecha
        food = random_pos()
        speed = 0.12
        game_score = 0
        
        running = True
        
        # Bucle de juego principal
        while running:
            # ==== CONTROLES ====
            action = controls.get_action()

            # Evitar que la serpiente se mueva inmediatamente hacia atrás
            if action == "UP" and direction != (0, 1):
                direction = (0, -1)
            elif action == "DOWN" and direction != (0, -1):
                direction = (0, 1)
            elif action == "LEFT" and direction != (1, 0):
                direction = (-1, 0)
            elif action == "RIGHT" and direction != (-1, 0):
                direction = (1, 0)

            # Salir al menú
            if action == "ENTER":
                return

            # ==== ACTUALIZAR SNAKE ====
            head_x, head_y = snake[0]
            dx, dy = direction
            new_head = (head_x + dx, head_y + dy)

            # Colisión contra pared
            if new_head[0] < 0 or new_head[0] >= WIDTH or new_head[1] < 0 or new_head[1] >= HEIGHT:
                running = False
                continue

            # Colisión contra sí mismo
            if new_head in snake:
                running = False
                continue

            # Mover y procesar comida
            snake.insert(0, new_head)
            if new_head == food:
                food = random_pos()
                game_score += 1
                # Aumenta la dificultad (disminuye el tiempo de espera)
                speed = max(0.04, speed * 0.97)
            else:
                snake.pop()  # no comió → eliminar cola

            # ==== DIBUJAR ====
            oled.fill(0)

            # Dibujar puntuación
            oled.text("S: {}".format(game_score), 0, 0)

            # dibujar snake
            for (x, y) in snake:
                draw_pixel(oled, x, y)

            # dibujar comida
            draw_pixel(oled, food[0], food[1])

            oled.show()
            time.sleep(speed)

        # Si el juego termina (running = False), ir a la pantalla de Game Over
        result = game_over(oled, controls, game_score)

        if result == "EXIT":
            return
        # Si es "RETRY", el bucle 'while True:' principal se repite, iniciando una nueva partida.