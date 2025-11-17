# /lib/controls.py
from machine import Pin
import time

class Controls:
    """
    Gestiona la lectura de los 5 botones (UP, DOWN, LEFT, RIGHT, ENTER/EXIT).
    """

    def __init__(self):
        # Mapeo de Pines del Esquema (AJUSTADO SEGÚN LA ÚLTIMA ESPECIFICACIÓN)
        
        # Mapeo: GPIO -> Función Lógica
        # GPIO 8 -> UP
        self.up_btn = Pin(8, Pin.IN, Pin.PULL_UP)
        # GPIO 6 -> DOWN
        self.down_btn = Pin(6, Pin.IN, Pin.PULL_UP)
        # GPIO 9 -> LEFT
        self.left_btn = Pin(9, Pin.IN, Pin.PULL_UP)
        # GPIO 7 -> RIGHT
        self.right_btn = Pin(7, Pin.IN, Pin.PULL_UP)
        # GPIO 5 -> EXIT/ENTER (Usamos 'enter_btn' por su función lógica en el menú)
        self.enter_btn = Pin(5, Pin.IN, Pin.PULL_UP) 
        
        # Simple debounce
        self.last_press_time = 0
        self.debounce_ms = 200 # 200 milisegundos

    def get_action(self):
        """
        Lee el estado de los botones (valor 0 cuando se presiona).
        """
        current_time = time.ticks_ms()
        if time.ticks_diff(current_time, self.last_press_time) < self.debounce_ms:
            return None 

        action = None
        
        # Lectura de los botones
        if self.up_btn.value() == 0:
            action = "UP"
        elif self.down_btn.value() == 0:
            action = "DOWN"
        elif self.left_btn.value() == 0:
            action = "LEFT"
        elif self.right_btn.value() == 0:
            action = "RIGHT"
        elif self.enter_btn.value() == 0:
            action = "ENTER" # Botón 'btn_exit' usado como acción 'ENTER' en el menú

        if action:
            self.last_press_time = current_time
        
        return action