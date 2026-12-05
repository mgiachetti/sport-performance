# Pedido de cotización a PCBWay (y a JLCPCB) del pod v0 (B-909)

Todo lo que PCBWay necesita para cotizar la placa y el armado, las preguntas que hay que hacerle, el mail listo para mandar y una versión corta para JLCPCB, para comparar. Los costos estimados están en [`costos.md`](costos.md); las consultas a los demás proveedores, en [`consultas.md`](consultas.md).

**Diseño congelado el 04/12/2026** (después de la auditoría del esquemático, la TVS bidireccional, el PMOS de la celda invertida y la orientación de la antena LoRa; PR #357 a #360). Las cifras de este archivo son las del paquete generado ese día desde `main` (`fabricacion.py`): 149 partes (148 SMT y el pin del patch), 64 filas, unas 500 juntas SMD (502 pads de cobre), 604 vías. **Desde el 04/12/2026 PCBWay compra todo** (decisión del usuario): no mandamos partes; lo que no está en LCSC lo compran en DigiKey. El pedido W237290AS5P2 todavía tiene los archivos de la placa del 27/11/2026: hay que reemplazarlos por los de este paquete (sin POFV) o pedir una cotización nueva. Eso, y mandar el mail, lo hace el usuario.

**Cuándo mandarlo:** el mail 1 (cotización y revisión de fabricación del apilado) se puede mandar ya, con este archivo y las listas. Desde el 27/11/2026 la placa está ubicada y ruteada entera (DRC 0/0) y el paquete de fabricación sale de `hardware/tools/fabricacion.py` (en el CI, artefacto `pod-v0-pcbway`): con él se pide la cotización en línea y la revisión de fabricación (DFM). El pedido en firme sale después de la revisión previa al pedido de `pod-mecanica-produccion.md` (sección 11).

## Qué se adjunta

| Archivo | Qué es | Estado |
|---|---|---|
| [`bom-pod-v0.csv`](bom-pod-v0.csv) | Lista de armado en las columnas de PCBWay (línea, designadores, cantidad, fabricante, MPN, número de distribuidor, descripción, encapsulado, SMT o THT, instrucciones), con LCSC, DigiKey, la columna de lo que mandamos nosotros (vacía desde el 04/12/2026: turnkey completo) y la **alternativa aprobada** de cada fila que la tiene (`Approved Alternate`, de [`stock.md`](stock.md)). 64 filas, 149 componentes | Listo. Las columnas siguen la página de requisitos de armado de PCBWay; que coincidan con su planilla de ejemplo (`Sample_BOM_PCBWay.xlsx`) está **no verificado**: si la piden, se pasan las mismas columnas a esa planilla |
| [`bom-pod-v0-sin-montar.csv`](bom-pod-v0-sin-montar.csv) | Los 24 lugares sin montar (62 componentes): no se arman y no están en el pick and place (salen los DNP) | Listo |
| [`bom-pod-v0-extras.csv`](bom-pod-v0-extras.csv) | Lo que se compra y no se suelda (Taoglas de rescate, kit de banco con la FPC de LoRa para el A/B) | Listo; no va a PCBWay |
| `pod-v0-pcbway.zip`: Gerbers de las 6 capas (con el job file X2), taladros Excellon (PTH y NPTH aparte) con sus mapas, netlist IPC-D-356 para la prueba eléctrica, pick and place (CSV en mm, las dos caras, sin los DNP, origen en la esquina de abajo a la izquierda), las dos listas, el PDF del esquemático y `LEEME-PCBWAY.txt` | `python3 hardware/tools/fabricacion.py` en la imagen de KiCad (`hardware/README.md`, "Salidas de fabricación"); el CI lo genera en cada cambio y lo guarda como artefacto | Listo desde el 27/11/2026. Verifica el pick and place contra la lista y los taladros contra la placa |

Las listas salen de la netlist con `python3 hardware/tools/bom_pcbway.py` (el CI falla si quedan viejas). [`bom-pod-v0-jlcpcb.csv`](bom-pod-v0-jlcpcb.csv) es la misma lista en el formato de JLCPCB.

## Placa

| Parámetro | Valor |
|---|---|
| Capas | **6** (desde el 23/11/2026; antes 4), FR4 Tg 150 o más |
| Espesor terminado | 1,6 mm |
| Tamaño | 50 × 70 mm, con esquinas de radio 5 mm y una muesca de radio 2,7 mm en cada esquina (contorno en la placa de KiCad) |
| Cobre | 1 oz terminado afuera; adentro, el del apilado de impedancia que propongan (el diseño supone 0,5 oz) |
| Pista y separación mínimas | Usadas en la placa: pista de 0,12 mm; separación de 0,11 mm entre las pistas de RF y los pads del LNA de paso 0,4 mm (`U205`) y de 0,15 mm en el resto (las reglas admiten 0,1 / 0,1) |
| Vías | 604, de 0,5/0,2 y 0,6/0,3 mm (las reglas admiten 0,45/0,2) |
| Vías en el pad | **No hacen falta** (desde el 27/11/2026). Ninguna vía de la placa cae en un pad SMD ni a menos de 0,15 mm de uno: el BMD-340 sale con una pista corta a una vía al lado de cada pad, en columnas fijas al costado de sus cuatro columnas de pads del lado de adentro, y la costura y el escape de GND no se apoyan en los pads. `fabricacion.py` falla si aparece una. Las vías van tapadas con máscara de los dos lados (sin relleno). Lo único con agujeros en un pad son las **4 vías térmicas de Ø0,2 mm del pad expuesto del TPS63900** (`U103`, WSON-10, del footprint `..._ThermalVias`), sin rellenar y **tapadas con máscara del lado de abajo** (la máscara de abajo no se abre ahí): con 0,2 mm se llevan poca soldadura. **Hasta el 27/11/2026** el escape del BMD-340 ponía la vía en el pad y había que pedir **todas** las vías rellenas con resina y tapadas (POFV): el pedido W237290AS5P2 se mandó así (ver "Precios por variante") |
| Acabado | **ENIG** en toda la placa |
| Oro duro | **No hace falta** (desde el 14/11/2026): los pads de `J601` a `J605` son pads ENIG donde se sueldan los 5 pogo pins del inserto de contactos (Same Sky CPG-03-SMT-TR, desde el 29/11/2026); el oro duro va en los pines del inserto, en la carcasa. Oro duro grueso debajo de una soldadura es un problema de confiabilidad (fragiliza la junta) |
| Máscara y serigrafía | Verde y blanca; **puente de máscara entre los pads de 0,4 mm** (DSBGA, TSNP) si su mínimo lo permite, y si no, que lo digan (queda una ventana común) |
| Tolerancia de espesor | 1,6 mm ± 10 % (publican ± 0,18 mm en multicapa): que la confirmen, porque fija el alto de los resortes de la base |
| Impedancia controlada | **Sí**: CPWG de 50 Ω en L1 referida a L2 (GNSS 1176/1575 MHz y LoRa 915 MHz) y en L6 referida a L5 (la alimentación del patch), y par diferencial de 90 Ω (USB) en L1 y L6, con su cupón de prueba |
| Agujeros | El pin del patch: agujero metalizado de Ø1,0 mm; dos agujeros de herramienta de 2,1 mm sin metalizar; tres agujeros M2 de Ø2,2 mm metalizados con anillo de vías (tornillos de la placa, a GND); los agujeros del Tag-Connect TC2030-NL |
| Panel | Si lo piden: rieles con fiduciales y agujeros, **lejos de la antena del BMD-340** (borde izquierdo, 4,4 mm sin cobre) y **sin V-score ni puentes en ese borde** |

### Apilado e impedancia (lo primero que hay que cerrar)

El diseño supone hoy, en **6 capas** desde el 23/11/2026 (`hardware/README.md`, "Apilado"; no verificado): L1 de 35 µm, prepreg 7628 de 0,2 mm con εr 4,4, L2 (GND), núcleo de 0,3 mm con εr 4,6, L3, prepreg de 0,46 mm, L4 (alimentación), núcleo de 0,3 mm, L5 (GND), prepreg de 0,2 mm y L6 de 35 µm; las internas de 17,5 µm. Lo que importa para la impedancia es el prepreg de afuera (L1–L2 y L5–L6), el mismo de la placa de 4 capas, así que la geometría no cambió. Con eso, `hardware/tools/impedancia.py` da (las columnas de PCBWay y JLCPCB son sus apilados publicados de 4 capas, leídos el 08/11/2026; con el de 6 capas que propongan se recalcula):

| Línea | Geometría | Con el apilado supuesto | Con el "Design 1" de PCBWay (prepreg 7628 de 0,1855 mm, Dk 4,74) | Con el JLC04161H-7628 (0,2104 mm, Dk 4,4) |
|---|---|---|---|---|
| CPWG de 50 Ω | pista de 0,33 mm, ranura de 0,20 mm | 52,3 Ω (unos 51 con máscara) | **49,0 Ω** sin máscara | 53,4 Ω |
| Par USB de 90 Ω | 0,25 mm, separación de 0,15 mm | 88,9 Ω | **84,0 Ω** | 90,3 Ω |

El "Design 1" es el apilado de 1,6 mm que PCBWay publica en su [página de apilados](https://www.pcbway.com/multi-layer-laminated-structure.html) (leída el 08/11/2026): L1 de 0,5 oz más plateado, prepreg 7628 de 0,1855 mm después de laminar (Dk 4,74), núcleo de 1,03 mm (Dk 4,6) con 1 oz por lado, y simétrico. Con ese apilado la CPWG queda un poco baja y el par USB en 84 Ω: **se le pide a PCBWay que calcule con su solver (SI9000 o el que usen) con la máscara** y que proponga el ancho y la ranura para 50 Ω y para 90 Ω, con su tolerancia (publican ±10 %, ±5 Ω en 50 Ω). Se les pide también su apilado de 6 capas de 1,6 mm (espesores de los núcleos y prepregs de adentro), cuidando que L1–L2 y L5–L6 queden iguales. Con su respuesta se corrigen el apilado de `pod-v0.kicad_pcb`, las clases de red, `pod-v0.kicad_dru` y `impedancia.py`.

## Armado

| Parámetro | Valor |
|---|---|
| Tipo | **Turnkey completo** desde el 04/12/2026: compran todo (la columna "Customer Supplied" queda vacía) |
| Cantidad | 5 armadas de las 10 placas (las otras 5 desnudas, para rescates) |
| Variantes | Las 5 con LC29H(AA) (`U201`, LC29HAAMD), la lista base. **Opcional:** si PCBWay consigue el LC29H(EA) (LC29HEAMD, mismo lugar; su stock está sin verificar), 2 de las 5 con la EA, cotizado aparte. Sin UWB: el DWM3000 salió de la v0 el 15/11/2026 |
| Caras | **Las dos caras** (desde la ubicación del 15/11/2026): 65 partes arriba (los módulos, la cadena RF, los sensores y la NAND) y 84 abajo (desacoples debajo de sus pines, `U104`, `U106`, `U202` a `U204`, `U406`, `U601`, `U602`, `J101`, `J601` a `J605`, `SW301`, `Q102`, `Q201`, `D601`, `D602`): dos pasadas de reflujo |
| Juntas | Unas 500 juntas SMD por placa (502 pads de cobre en las partes montadas; los footprints suman además 26 aberturas de pasta sin cobre en los pads expuestos) y el pin del patch, 64 partes distintas (paquete del 04/12/2026) |
| Paso fino | **DSBGA de 0,4 mm** (`U101` BQ25180), **TSNP-6 de 0,4 mm** (`U205` BGA525N6), SAW de 1,4 × 1,1 mm (`FL201`, `FL202`), **LGA** (`U401` LSM6DSV32X, `U404` BMP581), WSON con pad expuesto (`U103` TPS63900, `U501` NAND), módulos con pads abajo (`U301` BMD-340 de 68 pads de 0,5 mm, `U201` LC29H, `U302` Ra-01SH almenado) |
| Inspección | **Rayos X** de los DSBGA, el TSNP, los LGA y los módulos; AOI del resto |
| Stencil | Con marco; **escalonado o de 0,1 mm** si lo recomiendan por el DSBGA al lado de los pads grandes de los módulos |
| Después del reflujo | **Patch GVLB258.A (`AE201`)**: un pin por agujero metalizado de Ø1,0 mm, soldado a mano desde abajo **después** del SMT. No pasa por el horno. **Antes de soldarlo se corta el pin a 1,6–1,8 mm debajo de la cerámica**, para que pin y soldadura queden a 0,3 mm o menos de la cara de abajo (la celda está a 1,0 mm; `pod-v0-ubicacion-y-carcasa.md`, sección 6). No se corta después de soldar. El escudo aislante sobre la junta lo pegamos nosotros al armar el pod |
| NTC de la celda | **`R101` es un NTC de 10 kΩ** (Murata NCP15XH103F03RC), no una resistencia, montado desde el 30/11/2026: lleva la temperatura de la celda al cargador con las celdas de 2 cables. Va montado en todos los pods: la celda es de 2 cables y el pin 3 de `J101` nunca se cablea (ADR 0105, "Registro de decisiones") |
| Lo que mandamos | **Nada** (desde el 04/12/2026): PCBWay compra todo, también lo que no está en LCSC: `AE201` GVLB258.A (DigiKey 931-GVLB258.A-ND), `AE301` M620720 (478-M620720CT-ND), los 5 pogo pins `J601` a `J605` (2223-CPG-03-SMT-TRCT-ND), el BMD-340 y los Murata GJM. Ya no hay "maybe": el MCU es el BMD-340 (`U301`, DigiKey) y no hace falta comprarlo a Raytac o TME (plan de stock de [`costos.md`](costos.md) y [`stock.md`](stock.md)) |
| Antena LoRa | **Antena chip KYOCERA AVX M620720 (`AE301`) en la placa** desde el 15/11/2026: SMT normal en el reflujo, la compran en DigiKey (478-M620720CT-ND); `C313` y `C314` son Murata GJM de ±0,05 pF (DigiKey). `J302` (U.FL de prueba) y `R327` quedan sin montar. El Ra-01SH (`U302`) puede venir con un **IPEX propio** en paralelo con su pad 1: preguntar si hay variante sin IPEX |
| Polaridad | **`LED302`** (XL-1615RGBC-RF, RGB de ánodo común): el lado de la marca triangular va en los pads 1–2 del footprint (el pad 2, "+", es el ánodo); girado 180° no prende. **`D601`** (SMF12CA) es bidireccional: cualquier orientación sirve. **`AE301`** (M620720): la barra impresa arriba marca el pin 1 (alimentación) y va del lado del punto de serigrafía, hacia `C313` (`pod-v0.md`, "Antes de pedir la placa") |
| Humedad (MSL) | **Hornear según su nivel MSL** las partes sensibles antes del reflujo si estuvieron fuera de la bolsa: módulos (BMD-340, LC29H, Ra-01SH), LGA, DSBGA y el SAW |
| Limpieza | Flux sin limpieza; **no lavar** el BMP581 (encapsulado con ventilación) |
| Programación | No: se graba por el Tag-Connect en Buenos Aires |

## Precios por variante

Placa sola, sin armado ni envío, en US$, para 50 × 70 mm, ENIG y S1000H Tg 150. Son los precios en línea de PCBWay del 27/11/2026: el formulario de cotización rápida, con la combinación de opciones de cada fila. 4/4 contra 5/5 mil de pista y 0,2 contra 0,25 mm de agujero no cambian el precio.

| Variante | 10 | 50 | 100 | Plazo |
|---|---|---|---|---|
| 6 capas, vías rellenas y tapadas (POFV), impedancia: **el pedido W237290AS5P2** | 596,69 | 711,14 | 854,28 | 10–11 días |
| 6 capas, POFV, sin impedancia | 594,43 | 699,22 | 830,42 | |
| **6 capas, sin POFV, impedancia: esta placa desde el 27/11/2026** | **234,25** | **267,38** | **317,89** | 5–6 días |
| 6 capas, sin POFV, sin impedancia | 187,72 | 230,52 | 272,99 | |
| 6 capas, HASL, sin POFV | 167,24 | 202,61 | 243,78 | |
| 8 capas, POFV | 736,43 | 898,59 | 1.101,37 | |
| 8 capas, sin POFV, impedancia | 275,24 | 330,02 | 384,57 | |

El relleno de las vías era el costo: unos US$ 360 en 10 placas y US$ 5,36 por placa en 100. Pasar a 8 capas no lo saca: lo que lo pedía eran las vías en los pads del BMD-340 (0,5 mm a 1,055 mm entre centros), no la falta de capas. El pedido W237290AS5P2 (10 placas, US$ 596,69 + DHL US$ 60,31; armado T-5P3W237290A) se mandó a revisión el 27/11/2026 con la placa de antes; para pedir sin POFV hay que cambiar los archivos por los de esta placa y destildar el relleno.

## Preguntas a PCBWay

1. **Apilado:** materiales, espesores, εr del prepreg y del núcleo a 1–1,5 GHz, espesor y εr de la máscara sobre la pista y en la ranura. Con eso, el ancho y la ranura de la CPWG de 50 Ω en L1 referida a L2, y la pista y la separación del par de 90 Ω, con la tolerancia. ¿Incluyen el cupón y el informe de impedancia?
2. **Cobre de las capas internas (L2 a L5):** ¿0,5 oz o 1 oz con ese apilado? (fija el ancho de las pistas de potencia en capas internas). ¿Pueden dejar L1–L2 y L5–L6 iguales (simétrico)?
3. **Mínimos** que pueden hacer sin recargo: pista/separación, vía (0,45/0,2), anillo, agujero a agujero, cobre al borde, puente de máscara entre pads de 0,4 mm, y la tolerancia del espesor terminado.
4. **Vías térmicas** en el pad expuesto del TPS63900 (4 de Ø0,2 mm, sin rellenar, tapadas con máscara del lado de abajo): ¿las aceptan así?
5. **DSBGA de 0,4 mm y TSNP de 0,4 mm:** ¿los arman sin problema? El BQ25180 (`U101`) va con el land pattern de TI desde el 29/11/2026: bolas de Ø0,23 NSMD y pasta cuadrada de 0,25 para un stencil de 0,10 mm (la nota de armado lo dice). ¿Les sirve ese stencil para toda la placa o prefieren uno escalonado?
6. **Rayos X:** ¿está incluido?, ¿cuánto cuesta por placa o por componente?
7. **Patch soldado a mano después del reflujo:** ¿lo hacen?, costo.
8. **Partes de DigiKey** (patch, antena chip, pogo pins, BMD-340, GJM): ¿las compran ustedes (global sourcing)?, costo, plazo y sobrante que piden.
9. **Humedad:** ¿hornean según el MSL las partes abiertas (módulos, LGA, DSBGA) antes del reflujo?
10. **Panel:** ¿hace falta con 50 × 70 mm? Si lo arman ellos, rieles y puentes lejos del borde izquierdo (antena del BMD-340).
11. **Revisión de fabricación (DFM)** de los Gerbers y del armado antes de fabricar: ¿gratis?, ¿cuánto tarda?
12. **Plazos y precios** de placa y de armado para 5 armadas (de 10 placas), 10 y 100, con el envío por DHL o FedEx a Buenos Aires (sin batería).
13. **Partes de una sola fuente** (LC29H, BGA525N6, TPS7A2032P, GVLB258.A; desde el 09/11/2026 todo lo demás tiene stock de sobra; [`stock.md`](stock.md)): ¿las consiguen?, ¿pueden reservarlas para 100? Las **alternativas aprobadas** de la columna `Approved Alternate` (la DRV5032FB en `U406`, la de 22 Ω, el cristal y la bobina) se pueden montar sin consultarnos; **`U301` (BMD-340) no tiene alternativa** (el Fanstel BT840 es otro footprint: solo con otra placa); cualquier otro cambio, no

## Mail para PCBWay (inglés)

**Para:** service@pcbway.com · **Adjuntos:** `pod-v0-pcbway.zip` (Gerbers, taladros, pick and place y las dos listas) y este archivo en PDF (o el texto de abajo).

> **Subject:** Quote request: 6-layer impedance-controlled PCB + turnkey assembly, 5 / 10 / 100 pcs (wearable GNSS/BLE/LoRa tracker)
>
> Hello PCBWay team,
>
> We would like a quote and an engineering (DFM) review for a small wearable tracker board. The board is placed and fully routed; the Gerbers, drill files, IPC-D-356 netlist and pick and place are attached. We would like to confirm the stack-up and the impedance geometry with you before production.
>
> **PCB**
> - 6 layers (signal / GND / signal / power / GND / signal), FR4 Tg150+, 1.6 mm finished, about 50 × 70 mm, 1 oz outer copper. We assume 0.2 mm 7628 prepreg between L1–L2 and L5–L6, and 0.3 mm cores; please keep it symmetric.
> - Impedance control: 50 Ω grounded coplanar waveguide on L1 referenced to L2 (GNSS 1176/1575 MHz, LoRa 915 MHz) and on L6 referenced to L5, and a 90 Ω differential pair on L1 and L6 (USB). Our current geometry is 0.33 mm track with 0.20 mm gap to coplanar ground (CPWG), and 0.25 mm / 0.15 mm for the pair. Please tell us the stack-up you would use (materials, thicknesses, Dk of prepreg, core and solder mask at 1–1.5 GHz, inner copper weight) and the track/gap you recommend for 50 Ω and 90 Ω from your field solver, with tolerance. With the outer prepreg of your published 4-layer 1.6 mm "Design 1" (7628 prepreg 0.1855 mm, Dk 4.74) our own estimate gives 49 Ω and 84 Ω.
> - Minimums used: 0.12 mm track; 0.11 mm space between the RF tracks and the 0.4 mm-pitch LNA pads (U205), 0.15 mm elsewhere; 604 vias of 0.5 mm pad / 0.2 mm drill and 0.6 / 0.3 mm (design rules allow 0.1/0.1 mm and 0.45/0.2 mm).
> - No via-in-pad: no via touches an SMD pad, so no resin filling or capping is needed; vias are tented on both sides. The only holes in a pad are the 4 thermal vias (0.2 mm drill) of the exposed pad of a WSON-10, tented on the bottom side (no opening in the bottom solder mask): please keep them tented, no filling needed.
> - ENIG finish on the whole board.
> - One plated through hole of Ø1.0 mm (antenna pin), three plated M2 mounting holes of Ø2.2 mm with a via ring, two NPTH tooling holes of 2.1 mm and three NPTH holes of Ø0.99 mm (Tag-Connect TC2030-NL).
>
> **Assembly (full turnkey)**
> - 5 boards assembled out of 10 bare boards; also please quote 10 and 100 assembled.
> - Double-sided SMT: 148 SMT parts plus one hand-soldered through-hole part (149 in total; 65 on top, 84 on the bottom), about 500 SMD joints per board, 64 unique parts. BOM attached (MPN, LCSC and DigiKey numbers). **Please source all parts yourselves (full turnkey): we will not ship any parts.** The parts not at LCSC are at DigiKey: the GVLB258.A patch, the M620720 antenna, the five CPG-03-SMT-TR pogo pins, the u-blox BMD-340 and the Murata GJM capacitors. All 5 boards are assembled from the same bom-pod-v0.csv, with LC29HAAMD at U201. Option, quoted separately: if you can source LC29HEAMD (same footprint), 2 of the 5 boards with it at U201 instead. The LoRa antenna is a KYOCERA AVX M620720 ceramic chip (DigiKey 478-M620720CT-ND, not at LCSC), placed at the board edge in normal reflow. Its orientation matters (feed and ground ends are not interchangeable): the printed bar on top of the antenna marks pin 1 (feed) and goes at the pin-1 dot of the AE301 footprint, on the side of C313; in AVX's tape the marking is on the sprocket-hole side. The five pogo pins of the dock contacts (Same Sky CPG-03-SMT-TR, J601 to J605, bottom side) are also DigiKey parts (2223-CPG-03-SMT-TRCT-ND): normal reflow, and please remove their pick-up caps after the last reflow.
> - Fine pitch: 0.4 mm DSBGA (TI BQ25180YBGR), 0.4 mm TSNP-6 (Infineon BGA525N6), 0.45 mm VQFN-HR-10 (TI TPS259470, U602, bottom side), 1.4 × 1.1 mm SAW filters, LGA sensors (ST LSM6DSV32XTR, Bosch BMP581), WSON with exposed pad, modules with bottom pads (u-blox BMD-340 68 pads of 0.5 mm, Quectel LC29H, castellated Ai-Thinker Ra-01SH). We would like X-ray inspection of the BGA/LGA/module joints. The paste layer assumes a 0.10 mm stencil (the 0.4 mm DSBGA, U101, has 0.25 mm square apertures from TI's land pattern); please advise if you prefer another thickness or a step stencil.
> - After reflow: one through-hole ceramic patch antenna (Taoglas GVLB258.A, 25 × 25 mm, single pin) hand-soldered from the bottom. It must not go through reflow. Please buy it at DigiKey (931-GVLB258.A-ND). **Before soldering, please cut its pin to 1.6–1.8 mm below the ceramic**, so that the pin and its solder fillet stay within 0.3 mm of the bottom copper: a battery sits 1.0 mm under that point. Please do not cut the pin after soldering (it stresses the joint on the antenna side). We glue an insulating shield over the joint ourselves.
> - Polarity: LED302 (XL-1615RGBC-RF, common-anode RGB LED) must be placed with the side of its triangular corner mark on pads 1–2 of the footprint, the side with the silkscreen dot and the "+" mark (pad 2, "+", is the common anode); rotated 180° it does not light. D601 (SMF12CA) is bidirectional, so either orientation is fine.
> - R101 (bottom side) is a 10 kΩ NTC thermistor (Murata NCP15XH103F03RC, LCSC C77131), not a resistor: please place it as listed in the BOM.
> - No-clean flux; please do not wash the board (the barometer has a vent hole). Please bake moisture-sensitive parts (modules, LGA, DSBGA, SAW filters) per their MSL before reflow.
> - Solder-mask dams between 0.4 mm-pitch pads if your process allows it; please tell us your minimum dam and the finished-thickness tolerance.
> - Some parts have a single source (LC29HAAMD, BGA525N6E6327XTSA1, TPS7A2032PDBVR, GVLB258.A): please confirm availability, and whether you can reserve them for a later run of 100. The "Approved Alternate" column lists drop-in substitutes you may use without asking (e.g. DRV5032FBDBZR for U406; there is no alternate for U301, the u-blox BMD-340); please do not substitute anything else without our written approval.
>
> **Please quote**
> 1. PCB and assembly for 5 / 10 / 100 boards, with lead times, X-ray and hand soldering as separate lines if possible.
> 2. Shipping by DHL or FedEx to Buenos Aires, Argentina (no batteries in the shipment).
> 3. Whether the DFM review is free, and how long it takes.
>
> Thank you,
> [Name] · [Company] · Buenos Aires, Argentina · [phone]

## JLCPCB, para comparar

JLCPCB publica sus apilados y tarifas, así que sirve de referencia de precio. **Lo que cambia frente a PCBWay:**

- **Apilado de impedancia propio:** el de 6 capas que elijamos en su calculador, con el prepreg de afuera lo más cerca posible de 0,2 mm (sin leer todavía). Como referencia, el de 4 capas JLC04161H-7628 (L1 de 35 µm, prepreg 7628 de 0,2104 mm con Dk 4,4, núcleo de 1,065 mm con Dk 4,6, cobre interno de 0,5 oz; máscara de Dk 3,8 y unos 15 µm sobre la pista, según su [calculador](https://jlcpcb.com/impedance), leído el 08/11/2026). Con él, 0,33/0,20 mm da 53,4 Ω y el par 90,3 Ω (`impedancia.py`, sin máscara): habría que angostar la ranura o ensanchar la pista con su calculador.
- **Armado Standard** (el Economic no arma 0,4 mm): rayos X automático en BGA, QFN y LGA; cada parte "extended" paga la carga del alimentador (la mayoría de las 64 filas).
- **Vías en el pad** (POFV): ya no hacen falta (27/11/2026, ver la tabla de arriba).
- **Partes de afuera de LCSC** (el patch, la Taoglas, la antena chip de LoRa y los 5 pogo pins CPG-03-SMT-TR): por "global sourcing" (DigiKey) o consignadas en su depósito de Hong Kong (2 % de cargo, mínimo US$ 10).
- **Archivos:** [`bom-pod-v0-jlcpcb.csv`](bom-pod-v0-jlcpcb.csv) (Comment, Designator, Footprint, LCSC Part #) y el CPL (Designator, Mid X, Mid Y, Layer, Rotation): las columnas del pick and place de `fabricacion.py` renombradas (Ref, PosX, PosY, Side, Rot); las rotaciones de JLCPCB pueden diferir de las de KiCad, se revisan en su vista previa.

**Mail corto para JLCPCB** (support@jlcpcb.com; en general alcanza con el pedido en línea, el mail es para lo que el calculador no tiene):

> **Subject:** Pre-order questions: 6-layer impedance board and 0.4 mm DSBGA assembly
>
> Hello JLCPCB team,
>
> Before ordering a 6-layer 1.6 mm board (about 50 × 70 mm, one of your 6-layer impedance stack-ups, ENIG, impedance control for 50 Ω CPWG and a 90 Ω pair) with Standard PCBA (5 / 10 / 100 boards, 149 parts and about 500 SMD joints per board, on both sides), could you confirm:
> 1. That 4 thermal vias (0.2 mm drill) in the exposed pad of a WSON-10, unfilled and tented on the bottom side, are fine; there is no other via in a pad.
> 2. That Standard PCBA assembles 0.4 mm-pitch DSBGA (TI YBG package) and a 0.4 mm TSNP-6, with X-ray.
> 3. Hand soldering of one through-hole antenna pin after reflow, with the part supplied through Global Sourcing (DigiKey 931-GVLB258.A-ND).
> 4. Whether you can reserve low-stock parts (C18337445 BGA525N6, C2764087 Ra-01SH) for a run of 100.
>
> Thank you,
> [Name] · [Company] · Buenos Aires, Argentina
