# main.py - Despierta, mide el suelo, guarda en la SD y vuelve a dormir.
# Nunca enciende el Wi-Fi.

import machine
from machine import Pin, I2C, SPI, WDT
import os
import time
import json
import config
import sdcard
from ds1307 import DS1307        # el DS3231 usa los mismos registros de hora
from cwt_soil import CWT_Soil, CAMPOS

rele = Pin(config.PIN_CWT_POWER, Pin.OUT, value=1 - config.RELE_ON)
perif = Pin(config.PIN_PERIF, Pin.OUT, value=1 - config.PERIF_ON)
led = Pin(config.LED_PIN, Pin.OUT, value=0)


def parpadear(veces, ms):
    for _ in range(veces):
        led.value(1)
        time.sleep_ms(ms)
        led.value(0)
        time.sleep_ms(ms)


def leer_hora():
    """(año, mes, dia, h, m, s) del reloj, o None si no responde o perdio la hora."""
    try:
        i2c = I2C(0, scl=Pin(config.I2C_SCL), sda=Pin(config.I2C_SDA))
        if i2c.readfrom_mem(0x68, 0x0F, 1)[0] & 0x80:
            print("El reloj perdio la hora: ejecutar poner_hora.py")
            return None
        y, mes, d, _, h, mi, s, _ = DS1307(i2c).datetime()
        return y, mes, d, h, mi, s
    except Exception as e:
        print("Reloj sin respuesta:", e)
        return None


def montar_sd():
    for _ in range(3):
        try:
            spi = SPI(2, baudrate=400000, sck=Pin(config.SPI_SCK),
                      mosi=Pin(config.SPI_MOSI), miso=Pin(config.SPI_MISO))
            os.mount(sdcard.SDCard(spi, Pin(config.SD_CS, Pin.OUT, value=1)), "/sd")
            return True
        except Exception as e:
            print("SD no montada:", e)
            time.sleep_ms(500)
    return False


def mediana(valores):
    v = sorted(x for x in valores if x is not None)
    return v[len(v) // 2] if v else None


def medir(wdt):
    sensor = CWT_Soil(config.UART_RS485_TX, config.UART_RS485_RX, config.RS485_DE_RE)
    lecturas = []
    rele.value(config.RELE_ON)
    try:
        for _ in range(config.CALENTAMIENTO_S):
            time.sleep(1)
            wdt.feed()
        for i in range(config.LECTURAS):
            if i:
                time.sleep(config.PAUSA_LECTURAS_S)
            lecturas.append(sensor.read_all())
            wdt.feed()
    finally:
        rele.value(1 - config.RELE_ON)
    return {n: mediana([l[n] for l in lecturas]) for n, _ in CAMPOS}


def guardar(linea, sd_ok):
    """En la SD; si falla, en la flash interna hasta que la SD vuelva."""
    if sd_ok:
        try:
            pendientes = ""
            try:
                with open(config.PATH_PENDIENTES) as f:
                    pendientes = f.read()
            except OSError:
                pass
            with open(config.PATH_DATOS, "a") as f:
                f.write(pendientes + linea + "\n")
            os.sync()
            if pendientes:
                os.remove(config.PATH_PENDIENTES)
            return True
        except Exception as e:
            print("Error escribiendo en la SD:", e)
    with open(config.PATH_PENDIENTES, "a") as f:
        f.write(linea + "\n")
    return False


def segundos_a_dormir(hora, transcurrido):
    """Tiempo hasta el proximo multiplo de INTERVALO_S segun el reloj."""
    intervalo = config.INTERVALO_S
    if hora is None:
        return max(1, intervalo - transcurrido)
    ahora = hora[3] * 3600 + hora[4] * 60 + hora[5] + transcurrido
    falta = intervalo - ahora % intervalo
    # El temporizador del ESP32 deriva: si desperto un poco antes de la hora,
    # no repetir la medicion a los pocos minutos.
    if falta < intervalo // 4:
        falta += intervalo
    return falta


def ciclo():
    inicio = time.ticks_ms()
    hora = None
    encendido = machine.reset_cause() == machine.PWRON_RESET
    if encendido:
        print("Ctrl-C en 3 s para detener")
        time.sleep(3)
    wdt = WDT(timeout=60000)
    try:
        perif.value(config.PERIF_ON)
        time.sleep_ms(500)           # el DS3231 tarda hasta 300 ms en responder
        hora = leer_hora()
        t_hora = time.ticks_ms()
        sd_ok = montar_sd()
        datos = medir(wdt)
        registro = {
            "id": config.NODE_ID,
            "timestamp": "{:04d}-{:02d}-{:02d}T{:02d}:{:02d}:{:02d}".format(*hora) if hora else None,
            "soil_cwt": datos,
        }
        linea = json.dumps(registro)
        print(linea)
        guardado = guardar(linea, sd_ok)
        inicio = t_hora
        if encendido:
            if hora and guardado and None not in datos.values():
                parpadear(3, 500)    # todo bien
            else:
                parpadear(40, 100)   # revisar antes de dejarlo
    except Exception as e:
        print("Error en el ciclo:", e)
    finally:
        rele.value(1 - config.RELE_ON)
        try:
            os.umount("/sd")
        except Exception:
            pass
        # Sin alimentacion en los modulos, no dejar pines empujando corriente
        for p in (config.SD_CS, config.SPI_SCK, config.SPI_MOSI, config.SPI_MISO,
                  config.UART_RS485_TX, config.UART_RS485_RX, config.RS485_DE_RE,
                  config.I2C_SCL, config.I2C_SDA):
            Pin(p, Pin.IN, None)
        perif.value(1 - config.PERIF_ON)
        led.value(0)
    transcurrido = time.ticks_diff(time.ticks_ms(), inicio) // 1000
    dormir = segundos_a_dormir(hora, transcurrido)
    print("Dormir", dormir, "s")
    machine.deepsleep(dormir * 1000)


if __name__ == "__main__":
    ciclo()
