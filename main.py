'''
import menuold as menu
menu.start()
'''
# main.py
# El archivo más limpio: ¡solo importa y ejecuta el menú!

try:
    # Importar y ejecutar la función de inicio del menú
    from lib.menu import run_menu
    run_menu()

except Exception as e:
    # Manejo de errores si el menú principal falla al arrancar
    # En un entorno sin pantalla, esto iría a la terminal
    print("Fallo critico al arrancar el menú:")
    print(e)
    # Si quieres que la pantalla lo muestre antes de un reinicio:
    # from machine import Pin, I2C
    # from lib.ssd1306 import SSD1306_I2C
    # ... inicializar OLED y mostrar el error ...