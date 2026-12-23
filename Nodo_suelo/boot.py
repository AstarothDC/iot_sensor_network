# boot.py - Deja el rele y los modulos apagados cuanto antes
import machine
from machine import Pin
import config

Pin(config.PIN_CWT_POWER, Pin.OUT, value=1 - config.RELE_ON)
Pin(config.PIN_PERIF, Pin.OUT, value=1 - config.PERIF_ON)
machine.freq(80000000)
