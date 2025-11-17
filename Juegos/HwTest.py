# /Juegos/HardwareTest.py - Test de Botones y LEDs (como módulo de juego)

import time
from machine import Pin
# Nota: La librería SSD1306_I2C ya no se necesita importar aquí.
import neopixel # Módulo para los LEDs WS2812B

# --- 1. CONFIGURACIÓN GENERAL DE LEDs ---
LED_PIN = 2
NUM_LEDS = 4
BRIGHTNESS_FACTOR = 0.2  # Brillo reducido al 20% (ajusta entre 0.0 y 1.0)

# Definición de Colores BASE (Máximo Brillo 255)
MAX_RED = (255, 0, 0)
MAX_GREEN = (0, 255, 0)
MAX_BLUE = (0, 0, 255)
MAX_YELLOW = (255, 255, 0)
MAX_WHITE = (255, 255, 255)
OFF = (0, 0, 0)

# --- 2. FUNCIÓN DE UTILIDAD ---
def scale_color(color_tuple, factor):
    """Escala un color RGB (0-255) por un factor (0.0-1.0)."""
    r = int(color_tuple[0] * factor)
    g = int(color_tuple[1] * factor)
    b = int(color_tuple[2] * factor)
    # Devolver el color escalado (asegura que no excede 255)
    return (min(r, 255), min(g, 255), min(b, 255))

# --- 3. BUCLE DE TEST (Función RUN para el menú) ---
def run(oled, controls):
    """
    Ejecuta el test de hardware, llamado por /lib/menu.py.
    Recibe los objetos oled y controls inicializados.
    """
    
    # Inicialización Específica de LEDs dentro del módulo (siempre es local)
    try:
        np = neopixel.NeoPixel(Pin(LED_PIN), NUM_LEDS)
        np.fill(OFF) 
        np.write()
    except Exception as e:
        oled.fill(0)
        oled.text("ERROR NP: " + str(e), 0, 0)
        oled.show()
        time.sleep(3)
        return

    # Pre-escalar los colores para el test
    RED = scale_color(MAX_RED, BRIGHTNESS_FACTOR)
    GREEN = scale_color(MAX_GREEN, BRIGHTNESS_FACTOR)
    BLUE = scale_color(MAX_BLUE, BRIGHTNESS_FACTOR)
    YELLOW = scale_color(MAX_YELLOW, BRIGHTNESS_FACTOR)
    WHITE = scale_color(MAX_WHITE, BRIGHTNESS_FACTOR)
    
    # Mensaje de bienvenida del test
    oled.fill(0)
    oled.text("TEST DE HARDWARE", 0, 0)
    oled.text("Brillo: {}%".format(int(BRIGHTNESS_FACTOR * 100)), 0, 10)
    oled.text("UP/DWN/LFT/RGT: LED individual", 0, 30)
    oled.text("RIGHT: LED 4 / EXIT (GPIO5): TODOS", 0, 40)
    oled.text("ENTER (GPIO5): Volver Menu", 0, 50)
    oled.show()

    while True:
        action = controls.get_action()
        # El buffer se apaga por defecto en cada iteración
        led_buffer = [OFF] * NUM_LEDS 
        status_text = None
        
        # --- Lógica de la Prueba ---
        if action == "UP":
            led_buffer[0] = RED 
            status_text = "UP -> LED 1"
        elif action == "DOWN":
            led_buffer[1] = GREEN
            status_text = "DOWN -> LED 2"
        elif action == "LEFT":
            led_buffer[2] = BLUE
            status_text = "LEFT -> LED 3"
        elif action == "RIGHT":
            led_buffer[3] = YELLOW
            status_text = "RIGHT -> LED 4"
        elif action == "ENTER": # Botón RETURN/EXIT para salir del test
            # Antes de salir, apagar todos los LEDs
            np.fill(OFF)
            np.write()
            # Retornar para volver al menú
            return 
        elif action == "EXIT": # Si tienes un botón de EXIT adicional (GPIO5) para activar todos
             led_buffer = [WHITE] * NUM_LEDS 
             status_text = "EXIT -> TODOS ON"
        
        # --- Actualización de LEDs ---
        for i in range(NUM_LEDS):
            np[i] = led_buffer[i]
        np.write()
        
        # --- Actualización de OLED ---
        oled.fill_rect(0, 60, 128, 6, 0) # Borra la línea de estado inferior
        if status_text:
            oled.text(status_text, 0, 60)
        
        oled.show()
        
        time.sleep_ms(50)