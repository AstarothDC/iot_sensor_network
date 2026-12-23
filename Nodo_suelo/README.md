# Nodo de suelo (sin Wi-Fi)

Mide con el sensor CWT una vez por hora, guarda en la microSD y duerme. Usa los pines de `Master_nodo_hijo/config.py`.

## Esquemático

`esquematico/nodo_suelo_easyeda.json` se abre en EasyEDA Standard con *Archivo > Abrir > EasyEDA...*. También hay PDF y PNG. `nodo_suelo_cableado` muestra lo mismo con los módulos dibujados y cada cable de pin a pin. Es un diagrama de conexión entre módulos; la placa está en un archivo aparte (ver PCB).

| GPIO | Va a |
|---|---|
| 21 / 22 | SDA / SCL del reloj |
| 17 / 16 | DI / RO del MAX3485 |
| 4 | DE + RE del MAX3485 |
| 5, 18, 23, 19 | CS, SCK, MOSI, MISO de la microSD |
| 33 | Relé del CWT (alto = encendido) |
| 25 | Corte de SD, reloj y RS485 (bajo = encendidos) |
| 32 | LED de estado |

Sensor: café +12 V, negro GND, amarillo A, azul B. Verificar los colores en la etiqueta del suyo.

## Antes de conectar

- Ajustar el MT3608 a 12 V **antes** de conectar el sensor.
- Apagar SW1 siempre que se conecte el USB del ESP32.
- Reloj DS3231. El DS1307 necesita 5 V y no responde a 3,3 V.
- Módulo microSD de 3,3 V sin regulador. Los que traen AMS1117 esperan 5 V.
- MAX3485 o SP3485. El MAX485 es de 5 V.
- El relé del esquema es activo en alto. En el nodo hijo actual es activo en bajo: si se reutiliza ese módulo, poner `RELE_ON = 0` y comprobar que queda apagado con el ESP32 dormido. Un módulo de 5 V no sirve con esta alimentación.

## Batería para 30 días (estimado, sin medir en el equipo)

| Consumo | Cálculo | Ah en 30 días |
|---|---|---|
| Midiendo | 315 mA × 72 s × 720 mediciones | 4,5 |
| Dormido | 2 a 5 mA (LED y conversor USB del DevKit) | 1,4 a 3,6 |
| **Total** | | **6 a 8** |

Los 315 mA son: bobina del relé 120, sensor a su máximo de 0,5 W a través del MT3608 160, ESP32 y módulos 35.
Cuatro 18650 de 3000 mAh reales en paralelo dan 12 Ah, unos 9,6 útiles.

- Quitar el LED de encendido del DevKit baja el consumo dormido.
- Medir la corriente dormido antes de dejarlo. Por encima de 6 mA no llega al mes con esta batería.
- `CALENTAMIENTO_S` es lo que más pesa. Con 60 s son 4,5 Ah; con 5 min serían unos 20 Ah. Una hoja de datos de este tipo de sensor indica hasta 5 min de estabilización, así que conviene comparar en su suelo una lectura a 60 s con una a 5 min.

## Puesta en marcha

1. Copiar los `.py` al ESP32.
2. Con el USB conectado y SW1 apagado, ejecutar `poner_hora.py` desde Thonny.
3. Quitar el USB y encender SW1. A los 80 s aproximadamente, el LED avisa:
   - 3 parpadeos lentos: sensor, SD y reloj bien.
   - Parpadeo rápido: algo falló, revisar antes de dejarlo.
4. Al recogerlo, los datos están en `suelo_36.json`, una línea JSON por medición. Si la SD falló, lo que no se pudo guardar queda en `/pendientes.json` dentro del ESP32.

## PCB (borrador, sin comparar con piezas reales)

`pcb/nodo_suelo_pcb.json` se abre en EasyEDA Standard igual que el esquemático; el botón *3D* muestra la placa armada. Mide 100 × 100 mm, 2 capas. Pasa el DRC de EasyEDA con 0 errores y sus 26 redes son las del esquemático.

**No mandarla a fabricar antes de medir las piezas.** Las huellas son de módulos comunes:

| Pieza | Lo que supone la placa |
|---|---|
| ESP32 | DevKit V1 de 30 pines, filas a 25,4 mm entre centros, sobre conector hembra |
| MT3608 | Módulo de 36 × 17 mm, pads a 30,6 × 6,6 mm |
| MAX3485 | Módulo de 44 × 14 mm con 4 + 4 pines, filas a 40,6 mm. El azul común trae MAX485 de 5 V |
| microSD | Módulo pequeño de 3,3 V con pines 3V3, CS, MOSI, CLK, MISO, GND. El de 24 × 42 mm con regulador tiene otro orden y no sirve |
| DS3231 | Módulo ZS-042 con su conector acodado de 6 pines, queda de pie |
| Q1 | PN2222A con patas E-B-C. El P2N2222A las trae al revés |
| Relé, borneras, portafusible 5 × 20 | SRD-03VDC-SL-C, paso de 5,08 mm, portafusible con patas a 22 mm |

SW1 es una bornera: ahí va el interruptor de la caja. Los cables de la batería y del sensor entran por los bordes.

Huellas y modelos 3D basados en la biblioteca oficial 嘉立创EDA/EasyEDA ([lceda.cn](https://lceda.cn/), [easyeda.com](https://easyeda.com)) y en modelos aportados por sus usuarios.
