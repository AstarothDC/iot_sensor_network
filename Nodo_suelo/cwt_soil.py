# cwt_soil.py - Lectura Modbus RTU del sensor CWT 7 en 1 (4800 8N1)

from machine import UART, Pin
import time

# (nombre, divisor), en el orden de los registros 0x0000 a 0x0008
CAMPOS = (
    ("humidity", 10), ("temperature", 10), ("conductivity", 1), ("pH", 10),
    ("nitrogen", 1), ("phosphorus", 1), ("potassium", 1),
    ("salinity", 1), ("tds", 1),
)


def crc16(data):
    crc = 0xFFFF
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return bytes([crc & 0xFF, crc >> 8])


class CWT_Soil:
    def __init__(self, tx_pin, rx_pin, de_re_pin, baudrate=4800, addr=1):
        self.addr = addr
        self.de = Pin(de_re_pin, Pin.OUT, value=0)
        self.uart = UART(2, baudrate=baudrate, bits=8, parity=None, stop=1,
                         tx=tx_pin, rx=rx_pin)

    def _leer(self, reg, qty):
        """Devuelve qty registros como lista de enteros, o None."""
        req = bytes([self.addr, 3, reg >> 8, reg & 0xFF, 0, qty])
        self.uart.read()
        self.de.value(1)
        time.sleep_ms(2)
        self.uart.write(req + crc16(req))
        self.uart.flush()
        time.sleep_ms(3)
        self.de.value(0)

        largo = 5 + 2 * qty
        resp = b""
        inicio = time.ticks_ms()
        while len(resp) < largo and time.ticks_diff(time.ticks_ms(), inicio) < 500:
            resp += self.uart.read() or b""
            time.sleep_ms(2)

        # Al cambiar de direccion puede entrar un byte espurio antes de la trama
        i = resp.find(bytes([self.addr, 3, 2 * qty]))
        if i < 0:
            return None
        trama = resp[i:i + largo]
        if len(trama) < largo or crc16(trama[:-2]) != trama[-2:]:
            return None
        return [(trama[3 + 2 * k] << 8) | trama[4 + 2 * k] for k in range(qty)]

    def read_all(self):
        """Los 9 valores en una sola consulta; si falla, uno por uno."""
        regs = self._leer(0, len(CAMPOS))
        if regs is None:
            regs = []
            for r in range(len(CAMPOS)):
                time.sleep_ms(50)
                v = self._leer(r, 1)
                regs.append(v[0] if v else None)
        datos = {}
        for (nombre, div), v in zip(CAMPOS, regs):
            if v is not None:
                if nombre == "temperature" and v > 0x7FFF:
                    v -= 0x10000      # bajo cero, complemento a dos
                v = v / div if div > 1 else v
            datos[nombre] = v
        return datos
