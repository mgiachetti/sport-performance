# Pod: mecánica, producción y certificación

Complementa a `pod-v0.md` (diseño eléctrico) y a `pod-f3.md` (partes y costos). Sale de la revisión completa del plan de la Fase 3 (fabricación, mecánica, prueba y certificación) y de las decisiones del 08/11/2026 (ADR 0105):

- **Solo contactos (pads) para la base de pogo** hacia afuera: el producto no lleva USB-C. El USB-C queda en las placas de desarrollo.
- **Batería de 500–600 mAh**, fijada ahora porque define el tamaño de la carcasa. **Desde el 30/11/2026: celda de 30 × 40 mm**, con la 603040 (6 mm, unos 800 mAh) como preferida y el NTC en la placa (ADR 0105, "Registro de decisiones").
- **Usuarios: M19 y plantel superior** (adultos y jugadores de 17 y 18 años). Los menores siguen alcanzados por las reglas de privacidad y de seguridad (consentimiento de ubicación aparte, imán del chaleco).

Todo lo que dice **no verificado** se confirma antes de cerrar la decisión que depende de eso.

## 1. Envolvente mecánica antes de fijar el contorno de la placa

El contorno de 45 × 65 mm de `pod-v0.md` era provisorio: desde el 14/11/2026 la placa es de **50 × 70 mm** con muescas en las esquinas ([`pod-v0-ubicacion-y-carcasa.md`](pod-v0-ubicacion-y-carcasa.md), con la carcasa de prueba). La envolvente 3D, con el apilado completo:

| Capa | Qué | Medida | Fuente |
|---|---|---|---|
| Tapa superior | Carcasa con la ventana de la antena GNSS | Pared de 1,5–2 mm (a validar en el impacto) | — |
| Antena GNSS | **Patch pasivo apilado L1 + L5 soldado en la placa** (decisión del usuario): **Taoglas GVLB258.A** de 25 × 25 × 8,12 mm y 18 g, un pin a 2,5 mm del centro (desde el 09/11/2026; antes la GVLB208.A de 20 × 20 × 8,8 mm). La Taoglas AGVLB.25B activa (carcasa de 35 × 35 × 12 mm, 18 g) queda como rescate por U.FL y no entra en la envolvente | 25 × 25 mm de base (elemento de arriba de 18 × 18), **8,12 ± 0,4 mm** de alto | [Hoja del GVLB258.A, SPE-21-8-082-H](https://www.taoglas.com/datasheets/GVLB258.A.pdf), sección 3 |
| Placa | 6 capas (desde el 23/11/2026; antes 4), 1,6 mm, módulos de un solo lado | 50 × 70 mm (zona del patch de 30 × 30 mm); unos 10,5 g desnuda y 14,5–16,5 g armada (estimación) | `pod-v0-ubicacion-y-carcasa.md` |
| Batería | LiPo de 500–600 mAh con PCM y NTC | Unos 40 × 30 × 5 mm (**no verificado**, según la celda elegida) | Proveedor |
| Batería (propuesta del 14/11/2026) | LiPo **503048** de unos 720 mAh con PCM y NTC: mismo espesor, más superficie | 5 × 30 × 48 mm (**no verificado** con el proveedor) | `pod-v0.md` |
| Batería (desde el 30/11/2026) | LiPo **603040** de unos 800 mAh con PCM, de 2 cables (NTC en la placa, `R101`) o de 3; también la 503040 o la 423040 con espuma | 6 × 30 × 40 mm, hueco de 6,2 mm (**no verificado** con el proveedor) | ADR 0105, `pod-v0.md` |
| Hueco de hinchazón | Espacio libre sobre la celda | ≥ 10 % del espesor de la celda (**no verificado**, lo pide el proveedor) | — |
| Antena LoRa | Antena chip **KYOCERA AVX M620720** de 868/915 MHz **soldada en la placa**, al borde de abajo (desde el 15/11/2026, ADR 0105; antes la FPC Molex 2111400100 pegada en la carcasa, que queda en el kit de banco). Va en el reflow con el resto: no hay FPC que pegar ni U.FL que enchufar. Eficiencia en la carcasa y en el cuerpo **no verificada** | 6,0 × 2,0 × 1,08 mm | [Hoja TDS-ANT-0048](https://datasheets.kyocera-avx.com/ethertronics/AVX-E_M620720.pdf) · [DigiKey](https://www.digikey.com/en/products/detail/kyocera-avx/M620720/6072490) |
| Tapa inferior | Cara contra el cuerpo, contactos (pads) para la base de pogo y Hall | — | — |
| Inserto de contactos (propuesta del 14/11/2026) | Cinco pines de oro duro sellados en la tapa inferior, bajo el patch, con resortes internos hasta la placa | Unos 16 × 6 mm, atraviesa la capa de la batería (unos 7 mm) | `pod-v0.md` |

**Metas** (a contrastar con Catapult Vector, cuyo peso y espesor **no están verificados** en esta revisión):

- **Decisión del usuario (08/11/2026): patch pasivo apilado L1 + L5 en la placa, sin solo L1.** Un patch plano de una capa (unos 4 mm) pierde alrededor de 6 dB en L5, así que **≤ 15 mm con L5 no se puede**.
- **Suma de alturas con el patch** (estimación): paredes (2 × 1,5–2 mm) + patch (8,12 mm el GVLB258.A, 8,8 mm el GVLB208.A anterior; los módulos van al lado y no suman: el LC29H se toma de **2,7 mm**, el máximo de 2,5 ± 0,2 mm del Hardware Design V1.4 y el alto del archivo oficial de Quectel) + placa (1,6 mm) + partes de abajo (Hall y pasivos, alrededor de 1 mm) + batería (unos 5 mm) + hueco de hinchazón (unos 0,5 mm) ≈ **19–21 mm**. Con la Taoglas pegada arriba eran unos 24–26 mm.
- **Meta: espesor de unos 19–21 mm y masa ≤ 50 g** (con el hueco de 6 mm de la celda, desde el 30/11/2026, el pod queda en unos 20–22 mm; la 603040 tiene el mismo volumen que la 503048, así que la masa casi no cambia). El patch con su cadena pesa unos 5–8 g menos que la Taoglas (estimación, `pod-f3.md`). **Corrección del 14/11/2026:** la cuenta anterior (unos 42–45 g) no sumaba la placa. Una placa de 50 × 70 × 1,6 mm de 4 capas pesa unos **10 g desnuda** (FR4 de unos 1,85 g/cm³ más el cobre) y unos **14–16 g armada**; la de 6 capas (desde el 23/11/2026), unos 0,5 g más por los dos planos internos de cobre (**no verificado**), así que el total sube a unos 75–77 g; con las tapas impresas (unos 24 g en PA12), el patch (17,5 g) y la celda 503048 (unos 14,5 g), el pod queda en unos 70 g, y con los tornillos, los insertos y el inserto de contactos en **unos 74–76 g contra la meta de 50 g** (**no verificado**: sale de pesar la primera placa y la carcasa). Las palancas (paredes de 1,5 mm, un patch más liviano como el Kyocera AVX 1005620) están en `pod-v0-ubicacion-y-carcasa.md`, sección 9.
- **Abajo del patch (paso obligatorio del armado, revisión del 14/11/2026)**: el pin del GVLB258.A sale 2,4 ± 0,4 mm por debajo de la cerámica, así que con la placa de 1,6 mm sobresale unos 0,8 mm (de 0,24 a 1,36) más el cono de soldadura, y la celda está a 1,0 mm justo debajo. El pin se **corta a su largo antes de montarlo** (pin y soldadura en 0,3 mm o menos de la cara de abajo; cortarlo después de soldar golpea la junta del electrodo de arriba; para las 100, versión de pin corto pedida a Taoglas) y, ya soldado, se **pega encima un escudo rígido** de 0,3 mm o más (FR4 o policarbonato): queda en −0,7 mm como mucho y la celda no se mueve. Si eso no se puede garantizar, la celda baja hasta quedar 1 mm o más por debajo de la punta en el peor caso (unos 1,7 mm más de espesor) o se corre para no quedar debajo del pin (`pod-v0-ubicacion-y-carcasa.md`, sección 6).
- **Patch contra los tackles**: la cerámica de 8,12 mm queda como la parte más alta. El GVLB258.A son **18 g de cerámica sobre un solo pin**, con impactos de 30–50 g: la sujeción es **obligatoria**. La tapa lleva un **apoyo de presión** (desde el 02/12/2026, tres apoyos que bajan del techo hasta 0,4 mm nominales sobre el escalón de la base, que mide 4,0 mm de alto según el STEP de Taoglas; nervio o almohadilla de espuma o elastómero contra el **borde de la base de 25 × 25 mm**, fuera del elemento radiante de 18 × 18 de arriba) que frena la cerámica contra la placa, sin apretarla, para que un golpe no la despegue ni le cargue el pin; la pared de arriba no apoya directo sobre la cara radiante. Además del adhesivo de la base (21,5 × 21,5 mm, sección 3 de la hoja), que no alcanza solo. La carcasa deja el hueco de **25 × 25 mm más la tolerancia de ±0,4 mm** (unos 26 × 26 mm) y la lengüeta del liner del adhesivo se saca antes de montar (detalle A de la sección 3 de la hoja; el DXF no dibuja el liner). Su efecto sobre la sintonía se mide con la carcasa puesta.
- **Adhesivo elástico en las esquinas del patch** (propuesta del 14/11/2026): además del adhesivo de la base y del apoyo de presión, un punto de silicona RTV o poliuretano en cada esquina de la base de 25 × 25 mm. **Nunca epoxi rígido**: la cerámica y la placa se deforman distinto en el golpe y el epoxi duro puede fisurar la cerámica. El pin no carga esfuerzo (solo conduce la RF): su soldadura se revisa con rayos X o con un corte de una muestra después de las pruebas de caída. El efecto del adhesivo sobre la sintonía se mide con el NanoVNA.
- **Placa atornillada a la tapa inferior** con 3 tornillos M2 en triángulo a postes internos (insertos de bronce o tornillos para plástico), sin atravesar la carcasa; posiciones y reglas en `pod-v0.md` (ubicación de partes). Los postes y los insertos entran en el CAD de la envolvente. La batería va acolchada, no rígida.
- **Carcasa de prueba de 55 × 75 mm en forma de cuña** (22,1 mm en la nuca y 17,6 mm en el extremo de abajo desde el 30/11/2026; antes, 21,1 y 16,6 mm) con la placa de 50 × 70 mm, cerrada con 4 tornillos M2 desde la cara del cuerpo y con una guía de luz impresa para el LED: fuentes en `hardware/pod-v0/carcasa/` y decisiones en [`pod-v0-ubicacion-y-carcasa.md`](pod-v0-ubicacion-y-carcasa.md) (**no impresa ni probada**). Desde el 15/11/2026 la v0 no lleva el DWM3000 (ya no hace falta la carcasa aparte para el UWB) ni la FPC de LoRa: la antena LoRa es una antena chip en la placa, así que la carcasa no se alarga.
- Bordes redondeados (radio ≥ 3 mm) y sin aristas: va sobre la columna, debajo de los tackles.
- La antena LoRa va soldada en la placa desde el 15/11/2026 (antena chip M620720 al borde de abajo): la carcasa no lleva FPC ni cable, y no hay que pegar nada en el armado.

El CAD se hace **antes** de diseñar la placa, junto con el bolsillo del chaleco (sección 3).

## 2. Estanqueidad, impacto y temperatura

**Meta: IP67** (sumergible 1 m durante 30 min) y resistencia al sudor y al protector solar.

- **Una sola interfaz externa: contactos (pads) para la base de pogo.** Sin USB-C ni agujeros para botón. La guía de luz del LED va sellada (pieza transparente sobremoldeada o pegada con adhesivo estanco).
- **El MJF PA12 es poroso**: se sella con alisado por vapor o con un recubrimiento, o se pasa a un sobremoldeo cuando haya serie. Sin sellar no cumple IP67.
- **Ventilación del barómetro**: membrana de ePTFE con canal sellado hasta el sensor, **protegida de aplastamiento** por el bolsillo (rejilla o rebaje). El protector solar y los aceites ensucian la membrana y le hacen perder la clasificación: se prueba con sudor artificial.
- **Contactos del pod** (desde el 14/11/2026, ADR 0105): **cinco pines de oro duro sellados en un inserto de la tapa inferior**, unidos a la placa por resortes internos; los pads de la placa quedan en ENIG. Lo que sigue en este punto es la propuesta anterior, que queda como registro: pads planos con oro duro electrolítico selectivo de ≥ 0,5 µm (no el oro de inmersión, ENIG, de unos 0,05–0,1 µm, que se gasta con los ciclos de los resortes), al ras de la carcasa, con junta alrededor. **Los resortes (pogo) van en la base, no en el pod**: un resorte en algo que se usa en el cuerpo junta suciedad y se rompe (`pod-f3.md` y `pod-v0.md` ya lo reflejan). El VBUS del pod solo tiene tensión en la base (ver sección 5), así nunca queda energizado con sudor.
- **Prueba de estanqueidad en producción**: caída de presión de cada pod cerrado, **con la ventilación tapada** (la membrana de ePTFE respira y haría fallar la prueba) o antes de montar la membrana, que se prueba aparte con su propia junta.

**Especificación ambiental** (se prueba con la carcasa antes de comprometer la electrónica):

| Prueba | Valor propuesto | Estado |
|---|---|---|
| Caída | 1,5 m sobre césped y sobre cemento, 6 caras y 4 esquinas | Propuesto |
| Compresión | Carga de un tackle sobre la columna (un jugador de 100 kg cayendo) | Valor a definir con datos (**no verificado**) |
| Vibración | Transporte en bolso | Propuesto |
| Temperatura de uso | −10 a +50 °C (sol sobre el chaleco, auto cerrado aparte) | Propuesto |
| Temperatura de carga | Ventana de la celda, aplicada con el NTC y el JEITA del BQ25180 (sección 4) | A confirmar con la celda |
| Agua | IP67 (inmersión) y rociado con sudor artificial | Propuesto |

**Reglamentos deportivos:** World Rugby Regulation 12 (equipamiento) y su anexo de dispositivos para usar en el cuerpo; reglas de la URBA para juveniles y de la federación de hockey (FIH y Confederación Argentina de Hockey). Los límites exactos (tamaño, forma, ubicación, aprobación) **no están verificados**: se preguntan antes del piloto, porque un dispositivo no aprobado no se puede usar en partido.

## 3. Seguridad del imán del chaleco

Los usuarios son M19 y plantel superior, pero un imán de neodimio suelto sigue siendo un riesgo (ingestión, pellizco) y hay jugadores de 17 años.

- **Imán encapsulado** (por ejemplo, dentro de un disco de silicona o TPU) y **retenido** (cosido en un bolsillo propio o pegado con refuerzo), nunca suelto en la tela.
- **Prueba de lavado**: ciclos de lavado y secado en las condiciones del club, midiendo el campo después.
- **Campo medido**: el que se necesita para detectar con el DRV5032FA (o la FB) a la distancia del bolsillo, y el que no dispara el Hall de otro pod cercano (bolsos, la base).
- **Tolerancia de alineación por talle**: el bolsillo fija la posición del pod frente al imán en todos los talles.
- **Envío**: verificar si el campo de 100+ imanes los vuelve carga peligrosa en avión (**no verificado**).

**Logística de los chalecos:** cantidad por plantel con repuestos, talles, proceso de lavado del club, pods que se llevan a casa y su devolución.

## 4. Batería y transporte

Una celda de hobby no sirve: sin informes, el courier no la acepta y la polaridad del conector suele venir invertida.

**Requisitos al proveedor:**

- Informe **UN38.3** e **IEC 62133** de la celda, y hoja de seguridad (MSDS).
- **PCM** (protección de la celda) incluido y verificado.
- **NTC de 10 kΩ** en la celda, cableado al TS del BQ25180. **Desde el 30/11/2026 el NTC va en la placa (`R101`)**: la celda es de 2 cables y el pin 3 del conector no se cablea (ADR 0105).
- **Conector con clave y polaridad definida** por escrito: el BAT del BQ25180 y el LC29H no se protegen contra tensión invertida.
- Capacidad (603040, unos 800 mAh, desde el 30/11/2026), medidas y tolerancias para el hueco de hinchazón.

**Carga:** ventana de temperatura de la celda aplicada por el NTC (JEITA del BQ25180, a configurar), corriente de carga de unos 300 mA (cargador lineal dentro de una carcasa cerrada; ver `pod-v0.md`), y control de temperatura dentro de la base.

**Transporte:** cada pod lleva una celda de unos 2 Wh **contenida en el equipo** (UN3481). **Celdas de repuesto o enviadas sueltas** son UN3480 (instrucción de embalaje 965), con estado de carga ≤ 30 % y muchas veces solo en avión de carga. Se confirma con el courier el régimen aplicable para las 5 placas, los 10 del piloto y los 100.

## 5. Base de carga y descarga (B-907)

Una base de **20 lugares**.

- **Contactos (adoptado el 14/11/2026, ADR 0105): pod parado en una ranura**, con contactos de lámina que rozan los cinco pines del inserto de la tapa inferior (ver `pod-v0.md`). La forma de la ranura hace de llave (un pod girado no entra, así nunca pone 5 V en un pin de datos) y no hacen falta imanes; 20 lugares en dos filas de diez. Reemplaza a la propuesta anterior de pogo con patrón asimétrico e imanes.
- **El pod entra con la nuca para abajo**, porque los pines están a unos 6–13 mm de esa punta: la ranura tiene unos 15–18 mm de profundidad y tapa solo esa parte. El LED de estado está en la cara del tackle, en (6; 28,5) de la placa, y queda a la vista desde el frente de la base (ADR 0105, 28/11/2026).
- **Orden de los pines del inserto**, de x = 18 a x = 32 en el sistema de la placa (vista desde el lado del patch, nuca arriba; desde la cara del cuerpo se ven al revés): **D+, D−, GND, DETECT y VBUS**, a 3,5 mm de paso (así el par USB y VBUS salen hacia lados opuestos en la placa; `pod-v0-ubicacion-y-carcasa.md`, sección 6). Las láminas de la base siguen ese orden.
- **Orden de contacto de las láminas**: **GND la más larga** (primera en hacer contacto y última en soltar), después VBUS, D+ y D−, y **DETECT la más corta**: la base habilita VBUS recién cuando la última toca, con la tierra ya hecha.
- **Imanes y Hall** (solo aplicaba a la base con imanes; queda como registro): el sensor Hall del pod va a **≥ 15 mm de cada imán de la base** (Ø5 × 2 mm N35, que da unos 4,8 mT a unos 9–10 mm sobre su eje; estimación **no verificada**), para que la base no lo dispare (`pod-v0.md`).
- **Por lugar**: load switch con límite de corriente, y VBUS habilitado **solo con un pod detectado**, así el contacto expuesto nunca queda energizado solo. La detección usa un **quinto pad, DETECT**: el pod lo ata a GND (o a una resistencia que identifica la revisión) y la base habilita VBUS solo cuando lo ve. El pad está en `pod-v0.md`.
- **USB**: el nRF52840 es full-speed (12 Mbps). 20 pods × 49 MB son cerca de 1 GB: con un hub de un solo TT se comparte un canal de 12 Mbps (más de 15 min). Hacen falta **hubs multi-TT**, respetando la cantidad de niveles.
- **Fuente**: 20 pods a unos 300 mA son 6 A a 5 V, más los hubs y el host: fuente de unos 50 W con margen.
- **Host**: una mini-PC o Raspberry Pi por base, con **cola de subida local** y reintentos (100 pods suben unos 5 GB por día; con la subida de un club puede llevar horas).
- **Recuperación**: el watchdog del BQ25180 (`WATCHDOG_15S_ENABLE`, bit 1 de SYS_REG, 0x0A; hoja SLUSE99C) hace un reset por hardware (corta y vuelve a dar SYS) si no hay I2C dentro de los 15 s después de conectar VIN. Viene en 0: el firmware lo habilita en cada arranque. Así un pod colgado se recupera al ponerlo en la base (`pod-v0.md`).
- Costo y lista de partes propios (sección 10).

## 6. Prueba de fin de línea y plantilla

Cada pod pasa una prueba antes de cerrarse y otra después.

| Prueba | Cómo | Límite |
|---|---|---|
| Autotest del firmware | Por USB en la plantilla de pogo | Todos los sensores responden |
| LoRa | Radiada con la carcasa cerrada (RSSI contra un gateway de referencia a distancia fija). La conducida solo en las placas de medición, por el U.FL de prueba sin montar | A definir con el banco |
| GNSS | Caja blindada con repetidor, o cielo abierto | C/N0 mínimo a definir |
| Corriente | En cada estado (activo, espera, System OFF, envío) | Contra el presupuesto de `pod-v0.md` |
| IMU | Autotest de la LSM6DSV32X (WHO_AM_I 70h) | Pasa |
| Barómetro | Lectura contra una referencia | Dentro de la tolerancia |
| LED, Hall | Patrones, imán de prueba | Pasa |
| Estanqueidad | Caída de presión con la ventilación tapada | Pasa |

- **Plantilla de pogo** barata con agujeros de alineación: la placa necesita **agujeros y fiduciales** para la plantilla (y para el Tag-Connect sin patas), y eso entra en el contorno **antes** de diseñarla.
- **Registro**: número de serie, resultado y valores medidos de cada pod.
- Sin antenas por cable en el armado normal: la de LoRa está en la placa y no hay FPC que pegar ni U.FL que enchufar. Solo en los pods de rescate (la Taoglas por su U.FL, o la Molex por el U.FL de prueba de LoRa) se arma con una plantilla y se verifica después de cerrar: un U.FL tiene pocos ciclos y sin retención puede salirse en un tackle (alivio de tensión y adhesivo).

## 7. Programación de producción

En este orden:

1. Primera grabación por SWD: la UICR con `NFCPINS` y `PSELRESET` (P0.18 como reset), el número de serie en la UICR, el bootloader y la imagen.
2. **MCUboot con imágenes firmadas**; actualizaciones solo firmadas. La clave de firma la guardamos nosotros, nunca la clave de desarrollo por defecto (ADR 0106, en revisión).
3. **Claves por pod** derivadas del identificador del chip (FICR) y de la clave del club, inyectadas en la base; nunca una clave única para todo el club (derivación en el ADR 0106, en revisión).
4. **APPROTECT al final**, después de la UICR y de las imágenes, y el firmware lo mantiene bloqueado al arrancar (en el nRF Connect SDK, `CONFIG_NRF_APPROTECT_LOCK`): si el firmware no lo vuelve a bloquear, las revisiones nuevas del chip lo abren solas.
5. **Etiqueta** con el número de serie y un código QR, ligada al identificador del chip en la app.
6. **Modo envío** como último paso antes de embalar.
7. **VID/PID USB propio**: los de prueba de Nordic o Zephyr no sirven para distribuir. Un VID propio de USB-IF cuesta unos US$ 6.000 (**no verificado**); pid.codes solo sirve para hardware abierto.

Nota: hay revisiones viejas del nRF52840 con APPROTECT vulnerable a fallas inducidas; se pide la revisión de silicio actual: el BMD-340-A-R-10 trae el nRF52840 rev. 2 o posterior (tabla 9 de su hoja).

## 8. Etiquetado y trazabilidad

- Número de serie, QR, revisión de hardware y lote en cada pod (grabado láser o etiqueta resistente al agua), con el lugar reservado en el dibujo de la carcasa.
- Marca de ENACOM y número de homologación, marcas de batería y de residuos electrónicos según la norma local (RAEE; por ejemplo, la Ley 14.321 de la provincia de Buenos Aires, **no verificado**).
- Declaraciones RoHS y REACH de los fabricantes de módulos y partes.

## 9. Fabricación en PCBWay

Antes de pedir, se manda **el diseño (no solo los Gerbers)** para una revisión de fabricación (DFM):

- **DSBGA de 0,4 mm** (BQ25180; los load switches pasaron a TPS22919 en SC-70-6 el 09/11/2026): confirmar que lo arman; los rayos X no ven bien las bolillas que apoyan sin fundirse (head-in-pillow) en un DSBGA de 8 bolillas, así que se confía en la prueba funcional.
- **LGA** (LSM6DSV32X, BMP581) y los pads debajo del módulo BMD-340 (68 pads de 0,5 × 0,5 mm): plantilla de pasta escalonada o fina.
- **Panel**: rieles lejos de la antena del BMD-340 y de la zona libre del borde (4,4 mm); sin V-score ni puentes al lado de la antena.
- **Las dos caras**: se buscaba una sola, pero la ubicación del 15/11/2026 pone abajo 84 de las 149 partes de la placa congelada del 04/12/2026 (desacoples debajo de sus pines y varias partes chicas), así que el armado es de dos pasadas.
- Reglas de vías en el pad, puentes de máscara y apilado confirmados por PCBWay (las del `.kicad_dru` son valores iniciales).
- **Pads de la base**: desde el 14/11/2026 el oro duro va en los pines del inserto, no en la placa; los pads donde apoyan los resortes internos quedan en ENIG. La nota de oro duro selectivo ya salió del pedido a PCBWay: oro duro grueso debajo de la soldadura de un resorte fragiliza la junta.
- **Patch GVLB258.A**: es de un pin por agujero metalizado (Ø1,0 mm) soldado abajo; PCBWay lo compra afuera de LCSC y lo suelda después del SMT.
- Flux sin limpieza debajo de los LGA.

## 10. Riesgos de la lista de partes y costo

**Registro de riesgos:**

| Parte | Riesgo | Acción |
|---|---|---|
| LSM6DSV32X | Resuelto (09/11/2026): reemplaza a la LSM6DSV320X sin stock (LCSC 3.032, DigiKey 24.971) | ±32 g en lugar de ±320 g. El ADXL372 de las 2 placas de medición (variante `pod-v0-highg`) **salió de la v0 el 14/11/2026** (ADR 0105): con el pod en la espalda alcanza ±32 g; vuelve en una v2 solo si se ve saturación o aparece uno de ±200 g más barato |
| Patch GVLB258.A | DigiKey 895 (09/11/2026), fuera de LCSC; ajuste sobre una tierra chica; posición del pin verificada contra el DXF el 02/12/2026 | Comprar 150 ya; la Taoglas AGVLB.25B por U.FL como rescate |
| LC29H (EA) | Sin stock ni precio | Preguntar a Quectel |
| BMD-340 | Resuelto (09/11/2026): DigiKey 10.055, FCC 2AA9B10, IC 12208A-10, CE | Pedir la revisión -10 |
| XL-1615RGBC-RF | Parte poco conocida, hoja sin verificar | Alternativa conocida |
| DW3110 / DWM3000 | Sin stock | Fuera de la v0 desde el 15/11/2026; el banco de UWB (B-911) usa un DWM3000EVB |
| Antena chip M620720 | Una sola fuente (DigiKey 37.777, fábrica 20 semanas, 15/11/2026); footprint verificado contra el DXF de AVX (04/12/2026) | Comprar 150 al aprobar la v0; revisión de la ubicación por AVX (consulta 9); rescate por el U.FL de prueba con la Molex |
| W25N02 vs W25N04 | Resuelto (09/11/2026): la v0 monta la W25N02KV de 2 Gbit (unas 8 sesiones de 3 h, 7,81 a 100) | La W25N04KV de 4 Gbit (14,59 a 100) en el mismo lugar si hace falta más capacidad |
| Partes de alimentación | Todavía candidatas | Elegir y cotizar |

- **Cotizaciones vivas** a cantidad 5, 10 y 100, con plazos de entrega.
- Los números de parte son de LCSC, pero se fabrica en PCBWay: ellos compran en DigiKey o Mouser, con su recargo y sus mínimos.

**Planilla de costo de abajo hacia arriba**, con cortes por cantidad (5, 10, 100):

- **Por pod**: todas las partes, incluidas las que faltan en la tabla de `pod-f3.md` (buck-boost, LDO, load switches, traductores, SAW, cristal de 32 kHz, TVS, U.FL, pads/inserto de contactos), PCB, armado, carcasa sellada, batería certificada y etiqueta. Estimación realista: **US$ 85–95 a nivel de placa** (contra US$ 75–85 de `pod-f3.md`; **no verificado**).
- **Por chaleco**: chaleco con bolsillo e imán encapsulado.
- **Infraestructura por lugar**: base de 20 lugares con host, **gateway de exterior con GPS**: el GPS alinea su propia transmisión (baliza y RTCM) con la hora del GNSS afuera; bajo techo manda la baliza. La elección del RAK7268V2 de `pod-f3.md` la reemplaza B-918 (ADR 0106, en revisión), porque el RAK7268V2 es de interior y no tiene PPS de GPS para la baliza: va un modelo de exterior o un gabinete, con alimentación, puesta a tierra y protección contra robo, base GNSS de la cancha (LG290P).
- **NRE**: VID de USB-IF, custodia de la clave de firma de MCUboot, vueltas de placa, plantilla de prueba, herramental de la carcasa si se sobremoldea, ensayo de laboratorio de ENACOM, importación y despachante.
- **Repuestos y rendimiento**: 10–15 % extra.
- **Posventa**: devoluciones, etiquetas, esfuerzo de firmware.

## 11. Cronograma con dos vueltas

Una primera placa con GNSS, LoRa y BLE rara vez sale bien de entrada, aun en 6 capas (desde el 23/11/2026; con 4 no cerraba el ruteo). Se planean **dos vueltas (v0 y v0.1) antes del piloto**, con fechas en cada puerta:

1. **ENACOM y despachante** (sección 12), antes de pedir la v0.
2. **CAD de la envolvente** y prueba de la carcasa (estanqueidad, caída).
3. **Revisión previa al pedido** de la v0:
   - esquemático y diseño revisados por alguien que no sea el autor;
   - cada footprint comparado con el dibujo del fabricante (`hardware/lib/README.md`), con un segundo revisor para el LC29H, el BMD-340, el Ra-01SH, el BQ25180, la LSM6DSV32X y el BMP581;
   - los puntos abiertos de `pod-v0.md` cerrados o aceptados por escrito;
   - revisión de fabricación de PCBWay (sección 9).
4. **v0**: 10 placas, 5 armadas, puesta en marcha de `pod-v0.md`.
5. **v0.1**: correcciones de la v0, con la carcasa real y las pruebas de fin de línea.
6. **Piloto de 10 pods** (B-910).
7. **Tanda de 100.**

Plazos a sumar: compra en DigiKey o Mouser, PCBWay (unas 3 semanas, **no verificado**), courier y aduana para placas con radio.

## 12. ENACOM y homologación antes del piloto

- Desde el **01/12/2026** el nuevo RAMATEL cuenta el **comodato como comercialización** (ADR 0105). Prestar 10 pods al club para el piloto ya es comercializar, y necesita **Homologación** con ensayo de laboratorio.
- **Antes de pedir la v0** se pregunta a ENACOM o a un laboratorio: potencia máxima en 915–928 MHz, si se puede usar canal fijo o hay que saltar de canal (eso cambia el protocolo, B-905), si alcanzan los módulos certificados, y qué régimen aplica al piloto.
- **Modelo de propiedad del piloto**: si los pods son del club (compra) o nuestros en préstamo (comodato) define el trámite. Se decide con el club.
- **Despachante**: opinión sobre la importación de equipos con radio, incluidos prototipos, kits de prueba, el gateway y la base.
