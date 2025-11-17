# /lib/menu.py - Menú Estático Simple (Versión con Inicialización Global)

import os
import time
import sys
from machine import Pin, I2C

# Importar las clases de hardware
from ssd1306 import SSD1306_I2C  
from controls import Controls     

# --- 1. CONFIGURACIÓN Y DECLARACIÓN GLOBAL DE HARDWARE ---
OLED_SCL_PIN = 0
OLED_SDA_PIN = 1
OLED_ADDR    = 0x3C
OLED_COL_OFFSET = 2
LED_PIN = 2
NUM_LEDS = 4

# Inicialización del Hardware a nivel de módulo (global)
# Esto garantiza que el hardware se inicialice una sola vez al cargar el módulo.

i2c = I2C(0, scl=Pin(OLED_SCL_PIN), sda=Pin(OLED_SDA_PIN), freq=400000)
oled = SSD1306_I2C(128, 64, i2c, addr=OLED_ADDR, col_offset=OLED_COL_OFFSET)
controls = Controls() 
    



# --- 2. FUNCIÓN DE CARGA DINÁMICA ---
def get_menu_items():
    """Escanea la carpeta /Juegos y devuelve una lista de nombres de módulos."""
    menu_items = []
    try:
        contents = os.listdir("/Juegos")
        return [f[:-3] for f in contents if f.endswith(".py")] 
    except OSError:
        return []

# --------------------------------------------------------------------------

def run_menu():
    """Ejecuta el bucle de navegación principal usando hardware inicializado globalmente."""

    # Verifica si la inicialización global falló
    if oled is None or controls is None:
        return 

    # 1. Cargar Ítems del Menú
    menu_items = get_menu_items() 
    
    if not menu_items:
        oled.fill(0)
        oled.text("NO HAY APLICACIONES", 0, 0)
        oled.show()
        time.sleep(2)
        return

    cursor = 0
    
    # Después de la prueba inicial, limpiamos la pantalla antes de dibujar el menú.
    oled.fill(0) 
    
    # Bucle Principal
    while True:
        # -------- Mostrar menú --------
        oled.fill(0)
        oled.text("- HACKBAT MENU -", 0, 0)
        
        # Dibujar ítems
        for i, nombre in enumerate(menu_items):
            pref = "> " if i == cursor else "  "
            oled.text(pref + nombre, 0, 12 + i * 10)
        
        oled.show()

        # -------- Navegación (Usando la clase Controls) -------
        action = controls.get_action()

        if action == "UP":
            cursor = (cursor - 1) % len(menu_items)
        elif action == "DOWN":
            cursor = (cursor + 1) % len(menu_items)
        elif action == "ENTER": 
            module_name = menu_items[cursor]
            lanzar_app(module_name)

# --- 3. FUNCIÓN DE LANZAMIENTO ---
def lanzar_app(nombre):
    """Carga y ejecuta la función run() de una aplicación."""
    
    # Usamos las variables globales 'oled' y 'controls'
    if oled is None or controls is None:
        print("Hardware no inicializado, no se puede lanzar la aplicación.")
        return

    oled.fill(0)
    oled.text("CARGANDO " + nombre, 0, 0)
    oled.show()
    time.sleep(0.25)

    try:
        # 1. Recargar el módulo para asegurar un estado limpio
        if nombre in sys.modules:
            del sys.modules[nombre]
        
        # 2. Importar el módulo.
        app_module = __import__(nombre)
        
        # 3. CRÍTICO: Obtener la función 'run' del módulo
        # Estamos seguros de que app_module tiene una función llamada 'run'.
        app_func = getattr(app_module, 'run') 
        
        # 4. Llamar a la función run con los argumentos de hardware
        app_func(oled, controls) 
        
        # Asegurarse de limpiar al volver al menú
        oled.fill(0)
        oled.show()


    except AttributeError:
        # Esto ocurre si el archivo .py no tiene la función run(oled, controls)
        oled.fill(0)
        oled.text("ERROR: Falta run() en", 0, 0)
        oled.text(nombre + ".py", 0, 10)
        oled.show()
        time.sleep(3)

    except Exception as e:
        # Otros errores de ejecución
        oled.fill(0)
        oled.text("ERROR APP: " + str(e), 0, 0)
        oled.show()
        time.sleep(3)