# poner_hora.py - Ejecutar una vez desde el PC, con el nodo por USB.
# Toma la hora que Thonny (o mpremote rtc --set) pone en el ESP32 al conectar.

from machine import Pin, I2C, RTC
import config
from ds1307 import DS1307

i2c = I2C(0, scl=Pin(config.I2C_SCL), sda=Pin(config.I2C_SDA))
y, mes, d, dia_sem, h, mi, s, _ = RTC().datetime()
if y < 2026:
    print("El ESP32 no tiene la hora del PC. No se cambio el reloj.")
else:
    DS1307(i2c).datetime((y, mes, d, dia_sem + 1, h, mi, s, 0))
    print("Hora del reloj:", DS1307(i2c).datetime())
