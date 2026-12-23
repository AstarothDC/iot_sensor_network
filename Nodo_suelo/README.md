# Nodo de suelo (sin Wi-Fi)

Mide con el sensor CWT una vez por hora, guarda en la microSD y duerme. Usa los pines de `Master_nodo_hijo/config.py`, sin el BME280 ni el HD-38. Los módulos van directo al ESP32, sin componentes sueltos.

## Conexiones

`esquematico/nodo_suelo_easyeda.json` se abre en EasyEDA Standard con *Archivo > Abrir > EasyEDA...*. También hay PDF y PNG.

| ESP32 | Va a |
|---|---|
| 21 / 22 | SDA / SCL del reloj |
| 17 / 16 | DI / RO del módulo RS485 |
| 4 | DE + RE del módulo RS485 |
| 5, 18, 23, 19 | CS, SCK, MOSI, MISO de la microSD |
| 33 | IN del módulo de relé (bajo = CWT encendido) |
| 3V3 | VCC del reloj, microSD y RS485 |
| VIN | OUT+ del LM2596 (5 V), junto con VCC del relé |

La batería de 12 V va a la entrada del LM2596 y al COM del relé. El NO del relé alimenta el cable café (+) del CWT. Negro a GND, amarillo a A, azul a B; verificar los colores en la etiqueta del sensor. GPIO36, GPIO32 y GPIO25 quedan libres.

## A tener en cuenta

- Ajustar el LM2596 a 5 V con multímetro **antes** de conectar el ESP32.
- El CWT recibe los 12 V de la batería. Confirmar en su etiqueta que los acepta (lo habitual es 4,5 a 30 V).
- El reloj HW-111 trae un DS1307, que por hoja de datos pide 5 V. Va a 3V3 como en el Holter; si no responde, cambiarlo por un DS3231.
- El MAX485 y algunos módulos microSD con regulador también son de 5 V por hoja de datos. A 3V3 suelen funcionar, sin garantía.
- No conectar el USB y la batería a la vez.

## Batería para 30 días (estimado, sin medir en el equipo)

Midiendo cada hora, unos 10,4 Ah a 12 V (rango 6,6 a 16,3): 5,8 son del LM2596, 2,9 del ESP32 y los módulos dormidos, y 1,7 de las mediciones. Con batería de plomo conviene una de 21 Ah o más; con litio, 13 Ah o más.

Cambiar el LM2596 por un módulo de 12 a 5 V que gaste 0,1 mA o menos en reposo lo baja a unos 4,7 Ah.

Para el valor real, medir la corriente de la batería con el nodo dormido: Ah al mes = mA dormido × 0,72 + 1,7.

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
| LM2596 | Módulo de 43 × 21 mm, pads a 39,6 × 17,3 mm. El 3D solo muestra su contorno |
| CWT y batería | Borneras de 5,08 mm |

Huellas y modelos 3D basados en la biblioteca oficial 嘉立创EDA/EasyEDA ([lceda.cn](https://lceda.cn/), [easyeda.com](https://easyeda.com)) y en modelos aportados por sus usuarios.
