# boot.py - Deja el rele apagado cuanto antes
import machine
from machine import Pin
import config

Pin(config.PIN_CWT_POWER, Pin.OUT, value=1 - config.RELE_ON, hold=False)
machine.freq(80000000)
