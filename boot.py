import os
import time
from machine import Pin, I2C
from lib.ssd1306_fix import SSD1306_I2C  # Tu driver ya ajustado

# -------------------------
# CONFIGURACIÓN DE HARDWARE
# -------------------------

# Pantalla I2C
i2c = I2C(0, scl=Pin(0), sda=Pin(1), freq=400000)
oled = SSD1306_I2C(
    128, 
    64, 
    i2c, 
    addr=0x3C,
    col_offset=2   
)

# Botones (pull-up porque se conectan a GND)
btn_up     = Pin(8, Pin.IN, Pin.PULL_UP)
btn_down   = Pin(6, Pin.IN, Pin.PULL_UP)
btn_left   = Pin(9, Pin.IN, Pin.PULL_UP)
btn_right  = Pin(7, Pin.IN, Pin.PULL_UP)
btn_select = Pin(5, Pin.IN, Pin.PULL_UP)  # RETURN

# Antirebote simple
def wait_release(pin):
    while not pin.value():
        time.sleep(0.01)
    time.sleep(0.12)

# -------------------------
# FUNCIONES DEL MENÚ
# -------------------------

def cargar_juegos():
    try:
        lista = os.listdir("Juegos")
        return [f[:-3] for f in lista if f.endswith(".py")]
    except:
        return []

def start():
    time.sleep(0.5)
    juegos = cargar_juegos()
    if not juegos:
        oled.fill(0)
        oled.text("NO HAY JUEGOS", 0, 0)
        oled.show()
        time.sleep(2)
        return

    cursor = 0

    while True:
        # -------- Mostrar menú --------
        oled.fill(0)
        oled.text("== MENU ==", 0, 0)

        for i, nombre in enumerate(juegos):
            pref = "> " if i == cursor else "  "
            oled.text(pref + nombre, 0, 12 + i * 10)

        oled.show()

        # -------- Navegación -------
        if not btn_up.value():
            cursor = (cursor - 1) % len(juegos)
            wait_release(btn_up)

        if not btn_down.value():
            cursor = (cursor + 1) % len(juegos)
            wait_release(btn_down)

        # (Opcional) desplazamiento rápido o futuro submenú:
        if not btn_left.value():
            wait_release(btn_left)

        if not btn_right.value():
            wait_release(btn_right)

        # -------- Selección -------
        if not btn_select.value():
            wait_release(btn_select)
            lanzar_juego(juegos[cursor])

def lanzar_juego(nombre):
    time.sleep(0.05)
    oled.fill(0)
    oled.text("CARGANDO...", 0, 0)
    oled.show()
    time.sleep(0.25)

    # Import dinámico del módulo en /juegos
    mod = __import__("Juegos." + nombre)
    juego_mod = getattr(mod, nombre)

    # Cada juego debe tener un start()
    juego_mod.start()

