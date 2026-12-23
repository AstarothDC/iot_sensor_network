# config.py - Nodo de suelo: solo CWT + SD + reloj, sin Wi-Fi

NODE_ID = "36"
PATH_DATOS = "/sd/suelo_36.json"          # una linea JSON por medicion
PATH_PENDIENTES = "/pendientes.json"      # flash interna, si la SD falla

# Mismos pines que Master_nodo_hijo
I2C_SCL = 22
I2C_SDA = 21
UART_RS485_TX = 17
UART_RS485_RX = 16
RS485_DE_RE = 4
SD_CS = 5
SPI_SCK = 18
SPI_MOSI = 23
SPI_MISO = 19
PIN_CWT_POWER = 33      # rele del sensor
LED_PIN = 32
PIN_PERIF = 25          # corta SD, reloj y RS485 (antes RELAY_CONTROL)

# Nivel que enciende cada etapa. El esquematico usa rele activo en ALTO.
# Un modulo de rele activo en BAJO necesita RELE_ON = 0.
RELE_ON = 1
PERIF_ON = 0

# Tiempos. CALENTAMIENTO_S es lo que mas bateria gasta.
INTERVALO_S = 3600      # una medicion por hora, alineada al reloj
CALENTAMIENTO_S = 60    # igual que el nodo hijo actual
LECTURAS = 3            # se guarda la mediana
PAUSA_LECTURAS_S = 5
