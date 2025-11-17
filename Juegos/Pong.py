# Pong adaptado para control universal desde el menú

import time

# === PARÁMETROS DEL JUEGO ===
PADDLE_HEIGHT = 15
PADDLE_WIDTH = 3
BALL_SIZE = 3

# === VARIABLES DINÁMICAS ===
def reset_game():
    global paddle_y, ball_x, ball_y, ball_dx, ball_dy, speed
    paddle_y = (64 - PADDLE_HEIGHT) // 2
    ball_x = 64
    ball_y = 30
    ball_dx = -1
    ball_dy = 1
    speed = 0.03

reset_game()

def draw(oled):
    oled.fill(0)
    oled.fill_rect(2, paddle_y, PADDLE_WIDTH, PADDLE_HEIGHT, 1)
    oled.fill_rect(ball_x, ball_y, BALL_SIZE, BALL_SIZE, 1)
    oled.show()

def update_paddle(action):
    global paddle_y

    if action == "UP":
        paddle_y -= 2
    elif action == "DOWN":
        paddle_y += 2

    # Limites
    paddle_y = max(0, min(64 - PADDLE_HEIGHT, paddle_y))

def update_ball():
    global ball_x, ball_y, ball_dx, ball_dy, speed

    ball_x += ball_dx
    ball_y += ball_dy

    # Rebote vertical
    if ball_y <= 0 or ball_y >= 64 - BALL_SIZE:
        ball_dy = -ball_dy

    # Rebote con la paleta
    if ball_x <= 2 + PADDLE_WIDTH:
        if paddle_y <= ball_y <= paddle_y + PADDLE_HEIGHT:
            ball_dx = -ball_dx
            speed *= 1.05
        else:
            return False  # Pierde

    # Rebote lado derecho
    if ball_x >= 128 - BALL_SIZE:
        ball_dx = -ball_dx

    return True

def game_over(oled, controls):
    oled.fill(0)
    oled.text("GAME OVER", 30, 10)
    oled.text("UP  = retry", 20, 30)
    oled.text("ENTER = menu", 5, 45)
    oled.show()

    while True:
        action = controls.get_action()
        if action == "UP":
            return "RETRY"
        if action == "ENTER":
            return "EXIT"
        time.sleep_ms(80)

def run(oled, controls):
    """Función principal llamada desde el menú."""

    while True:
        reset_game()
        running = True

        while running:
            action = controls.get_action()

            if action == "ENTER":
                return  # salir al menú

            update_paddle(action)
            running = update_ball()
            draw(oled)
            time.sleep(speed)

        # Si pierde: pantalla de game over
        result = game_over(oled, controls)

        if result == "EXIT":
            return
