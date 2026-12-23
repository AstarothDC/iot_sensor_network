# Nodo de suelo (sin Wi-Fi)

Mide con el sensor CWT y el HD-38 una vez por hora, guarda en la microSD y duerme. Usa los pines de `Master_nodo_hijo/config.py`, sin el BME280. Los módulos van directo al ESP32, sin componentes sueltos.

## Conexiones

`esquematico/nodo_suelo_easyeda.json` se abre en EasyEDA Standard con *Archivo > Abrir > EasyEDA...*. También hay PDF y PNG.

| ESP32 | Va a |
|---|---|
| 21 / 22 | SDA / SCL del reloj |
| 17 / 16 | DI / RO del módulo RS485 |
| 4 | DE + RE del módulo RS485 |
| 5, 18, 23, 19 | CS, SCK, MOSI, MISO de la microSD |
| 33 | IN del módulo de relé (bajo = CWT encendido) |
| 36 | AO del HD-38 |
| 3V3 | VCC del reloj, microSD, RS485 y HD-38 |
| VIN | +5 V de la batería, VCC y COM del relé |

El NO del relé alimenta el cable café (+) del CWT. Negro a GND, amarillo a A, azul a B; verificar los colores en la etiqueta del sensor. GPIO32 y GPIO25 quedan libres.

## A tener en cuenta

- El CWT recibe 5 V y su mínimo suele ser 4,5 V. Si con la batería baja deja de responder, esa es la primera causa a revisar.
- El reloj HW-111 trae un DS1307, que por hoja de datos pide 5 V. Va a 3V3 como en el Holter; si no responde, cambiarlo por un DS3231.
- El MAX485 y algunos módulos microSD con regulador también son de 5 V por hoja de datos. A 3V3 suelen funcionar, sin garantía.
- No conectar el USB y la batería a la vez.
- Algunos power banks se apagan solos cuando el nodo duerme, porque consume muy poco.

## Batería para 30 días (estimado, sin medir en el equipo)

| Consumo a 5 V | Cálculo | Ah en 30 días |
|---|---|---|
| Midiendo | 210 mA × 72 s × 720 mediciones | 3 |
| Dormido | 15 a 25 mA (módulos siempre encendidos, regulador y LED del DevKit) | 11 a 18 |
| **Total** | | **14 a 21** |

Son unos 22 a 33 Ah en celdas 18650 con elevador a 5 V. Casi todo se va dormido, así que conviene medir esa corriente antes de dejarlo: Ah necesarios = mA dormido × 0,72 + 3.

## Puesta en marcha

1. Copiar los `.py` al ESP32.
2. Por USB, ejecutar `poner_hora.py` desde Thonny.
3. Reiniciar y mirar la consola: a los 80 s aproximadamente dice `TODO BIEN` o `REVISAR`.
4. Quitar el USB y conectar la batería.
5. Al recogerlo, los datos están en `suelo_36.json`, una línea JSON por medición. Si la SD falló, lo pendiente queda en `/pendientes.json` dentro del ESP32.

## PCB (borrador, sin comparar con piezas reales)

`pcb/nodo_suelo_pcb.json` se abre igual que el esquemático; el botón *3D* muestra la placa armada. Mide 138 × 100 mm, 2 capas. Pasa el DRC de EasyEDA con 0 errores y sus 17 redes son las del esquemático.

**No mandarla a fabricar antes de medir las piezas.** La placa supone:

| Pieza | Medida supuesta |
|---|---|
| ESP32 | 38 pines, filas a 25,4 mm (la huella del Holter). Hay placas de 38 pines a 22,9 mm |
| Reloj | 5 pines DS, SCL, SDA, VCC, GND a 2,54 mm |
| microSD | 6 pines GND, VCC, MISO, MOSI, SCK, CS. El modelo 3D es de un módulo más pequeño, con otro orden de pines |
| RS485 | 44 × 14 mm, 4 + 4 pines, filas a 40,6 mm |
| Relé | VCC, GND, IN. El 3D solo muestra el relé; sus contactos van con tres cables a la bornera de la placa |
| HD-38, CWT y batería | Borneras de 5,08 mm |

Huellas y modelos 3D basados en la biblioteca oficial 嘉立创EDA/EasyEDA ([lceda.cn](https://lceda.cn/), [easyeda.com](https://easyeda.com)) y en modelos aportados por sus usuarios.
