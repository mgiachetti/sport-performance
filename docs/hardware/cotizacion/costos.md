# Costos del pod v0 (B-909)

Planilla de costo de abajo hacia arriba que pide `pod-mecanica-produccion.md` (sección 10), para 5, 10 y 100 placas. Los precios de las partes se leyeron el **08/11/2026** en LCSC, JLCPCB y DigiKey (fuente de cada una en [`partes_pod_v0.csv`](../../../hardware/tools/datos/partes_pod_v0.csv)). El resto (placa, armado, envío, importación, NRE) son **estimaciones** marcadas como tales: se reemplazan con las cotizaciones de [`pedido-pcbway.md`](pedido-pcbway.md).

Todo en US$, sin IVA ni impuestos argentinos.

## 1. Partes

**Desde el 09/11/2026 la placa usa solo partes en stock** (BMD-340, Ra-01SH, LSM6DSV32X, GVLB258.A y TPS22919; ADR 0105, "Registro de decisiones"). [`costo-partes-pod-v0.csv`](costo-partes-pod-v0.csv) tiene cada fila de la lista (57 partes distintas, 141 componentes montados por placa con la placa ruteada, 27/11/2026) con la cantidad que se compra, el precio unitario y el total para 5, 10 y 100 placas. La genera `hardware/tools/bom_pcbway.py` desde la netlist y la planilla de partes, y el CI falla si queda desactualizada.

Reglas del cálculo:

- **Cantidad comprada** = cantidad por placa × placas, más **10 de desperdicio** por fila en resistencias, capacitores, bobinas y ESD (lo que suele pedir el armador). Si queda por debajo del mínimo de venta, se paga el mínimo (el primer escalón de la planilla).
- **Precio** del escalón que corresponde a esa cantidad, de la fuente con stock y menor precio (la columna `fuente_precio`). DigiKey da el BMD-340 a 9,60 a 1 y 9,66 a 1.000: a 100 se usa el de 1 unidad.
- **Variante base**: LC29H(AA), sin UWB, con el patch pasivo. Las 5 placas de la v0 se arman **iguales** (una sola lista para PCBWay): el ADXL372 y la variante `pod-v0-highg` salieron de la v0 el 14/11/2026 (ADR 0105, "Registro de decisiones"). Las otras variantes, abajo.

Las tablas de abajo las escribe `bom_pcbway.py` en este archivo (entre los marcadores), con los mismos números de [`costo-partes-pod-v0.csv`](costo-partes-pod-v0.csv): no se editan a mano.

<!-- generado por hardware/tools/bom_pcbway.py: no editar a mano -->

| Placas | Partes por placa | Total de partes |
|---|---|---|
| 5 | **81,60** | 408,01 |
| 10 | **71,29** | 712,90 |
| 100 | **58,25** | 5.825,17 |

**Lo que más pesa** (a 100 placas, por placa):

| Parte | Cant. | US$ por placa | Fuente |
|---|---|---|---|
| LC29HAAMD | 1 | 12,25 | digikey |
| BMD-340-A-R | 1 | 9,60 | digikey |
| W25N02KVZEIR | 1 | 7,81 | lcsc |
| GVLB258.A | 1 | 7,05 | digikey |
| Ra-01SH | 1 | 2,99 | lcsc |
| LSM6DSV32XTR | 1 | 2,90 | lcsc |
| Las otras 58 filas | — | 15,66 | — |

**Lo que no se suelda** ([`bom-pod-v0-extras.csv`](bom-pod-v0-extras.csv)), total del pedido:

| Parte | Para qué | 5 placas | 10 placas | 100 placas |
|---|---|---|---|---|
| AGVLB.25B.07.0060A | Rescate y referencia de banco por el U.FL (2 por cada 5 placas); no se suelda | 62,18 | 124,36 | 1.031,70 |
| 2111400100 | Kit de banco: FPC LoRa para el A/B de RSSI contra la antena chip, por el U.FL de prueba (2 por cada 5 placas) | 5,22 | 10,44 | 85,17 |
| U.FL-R-SMT-1(10) | Kit de banco: J302, puerto de prueba de LoRa sin montar, a mano en las placas de medición | 1,16 | 1,16 | 9,24 |
| LQW15AN10NG00D | Kit de banco: L de entrada del LNA en alta ganancia | 0,48 | 0,96 | 7,90 |
| LQW15AN12NG00D | Kit de banco: L de entrada del LNA en bajo consumo | 0,89 | 0,89 | 7,28 |
| 0402WGF1000TCE | Kit de banco: serie del atenuador de unos 12,5 dB con la Taoglas (en lugar del 0 Ω) | 0,11 | 0,11 | 0,22 |
| 0402WGF820JTCE | Kit de banco: los dos paralelos del atenuador de unos 12,5 dB con la Taoglas | 0,12 | 0,12 | 0,48 |
| PESD5V0F1BL,315 | Kit de banco: ESD de silicio de 0,4 pF para el nodo del U.FL | 0,86 | 1,72 | 11,70 |
| **Total** | | **71,02** | **139,76** | **1.153,69** |

<!-- fin de lo generado -->

Notas a las tablas:

- **NAND**: la del diseño es la **W25N02KVZEIR** (2 Gbit, unas 8 sesiones de 3 h; `pod-f3.md`), a 7,81 a 100. Contra la W25N04KVZEIR (4 Gbit, 14,59 a 100) ahorra **6,78** por placa a 100, 5,29 a 10 y 19,48 a 5 (LCSC vende la de 4 Gbit de a 10 y la de 2 Gbit de a 1). La W25N04KVZEIR queda como alternativa en el mismo lugar para una variante de más capacidad (mismos pines y comandos según las hojas de Winbond). La GigaDevice **GD5F4GQ6UEYIGR** (4 Gbit, WSON-8 de 8 × 6) sería la segunda fuente de esa variante, pero hoy **no ahorra**: sin stock en LCSC (14,46 a 100 sin stock) ni en DigiKey (solo el carrete de 3.000 a 20,33, sin pedido pendiente). Sus pines y su juego de comandos (ECC, lectura continua, registros de estado) difieren en detalle de la W25N: si se suma, el driver del firmware tiene que soportar las dos (**no verificado**).
- **Variantes** (a 100 placas, por placa): LC29H(EA) en lugar de la AA, **+12,41** (24,66 en LCSC contra 12,25). Si se toma la opción de 2 EA en el pedido de 5 (la base es con las 5 AA), las partes suben unos **+6,3 por placa** promedio: 2 × (31,78 − 16,04) / 5, con los precios a 1 unidad. El UWB DWM3000 salió de la v0 el 15/11/2026 (ADR 0105): el banco de UWB usa un DWM3000EVB, fuera de este pedido.
- **Antena LoRa**: desde el 15/11/2026 la **KYOCERA AVX M620720** en la placa (`AE301`, DigiKey 37.777, 1,33 a 100; fábrica 20 semanas) con sus dos capacitores Murata GJM de alto Q (`C313`, `C314`): unos **+1,30 por placa a 100** en las partes soldadas. La **Molex 2111400100** (que había reemplazado a la Ebyte TX915-FPC-4510) pasa al kit de banco para el A/B por el U.FL de prueba: sale de cada pod (1,96 a 100 que no se compran).
- **Contra el 09/11/2026**: **74,05 / 65,13 / 53,98** antes, 76,08 / 66,75 / 55,28 con la antena chip y sus capacitores soldados (+2,03 / +1,62 / +1,30), y **77,01 / 67,27 / 55,61** desde el cambio del ESD de USB del mismo día (USBLC6-2SC6 → TPD2E2U06DRLR, a precio de DigiKey: +0,93 / +0,52 / +0,33; sale la tapa blindada, que iba sin montar).
- **Contra el diseño anterior** (MDBT50Q, E22, LSM6DSV320X, GVLB208.A, TPS22916C y TX915): **84,08 / 73,44 / 61,30** por placa a 5 / 10 / 100 antes, **74,05 / 65,13 / 53,98** ahora (−10,03 / −8,31 / −7,32).

## Plan de stock

Auditoría completa, parte por parte, en [`stock.md`](stock.md) (leída el **09/11/2026** para 100 pods más las 5 de la v0). Para la v0 alcanza con lo que hay; para las 100 se compra ya lo barato que depende de una sola fuente y se reserva lo caro al aprobar la v0:

| Parte | Estado el 09/11/2026 | Plan | Respaldo |
|---|---|---|---|
| **BMD-340-A-R** (`U301`) | ✓ DigiKey 10.055 (stock propio; fábrica 20 semanas) | **150 en DigiKey** (revisión -10) | Fanstel BT840 (otro footprint; DigiKey 10.247) |
| **Ra-01SH** (`U302`) | ✓ LCSC 2.239 | **10 ya** para la puerta de banco de frecuencia; **150** al pasarla | NiceRF LoRa1262-915TCXO (otro footprint, con TCXO; LCSC 1.232) |
| **LSM6DSV32XTR** (`U401`) | ✓ LCSC 3.032, DigiKey 24.971 | **150 en LCSC** ya | LSM6DSV320X o 80X pin a pin cuando vuelvan (otro `compatible`) |
| **GVLB258.A** (`AE201`) | ✓ DigiKey 895 | **150 en DigiKey** ya | Taoglas AGVLB.25B activa por el U.FL |
| **LC29H(AA)** (`U201`) | ⚠ DigiKey 522, una sola fuente | **150 en DigiKey** ya | LC29H(EA) en el mismo lugar (+12,41) |
| **TPS22919DCKR** (`U303`; `U105` y `U502` sin montar) | ✓ LCSC 19.720 | 150 en LCSC (450 si se montan los tres) | TPS22918 / TPS22917 (otro footprint) |
| **DRV5032FA** (`U406`) | ✓ LCSC 47.200 | **150 en LCSC** ya | La **FB**, alternativa aprobada cuando vuelva |
| **M620720** (`AE301`, antena LoRa en la placa, desde el 15/11/2026) | ✓ DigiKey 37.777 (15/11/2026; fábrica 20 semanas) | **150 en DigiKey** al aprobar la v0 (10 para la v0 y el banco) | La Molex 2111400100 por el U.FL de prueba (kit de banco) |
| 2111400100 (antena LoRa FPC, kit de banco desde el 15/11/2026) | ✓ DigiKey 5.706 | **10 en DigiKey** para el A/B | Taoglas FXP890.07.0100C (DigiKey 197) |
| BGA525N6 (`U205`) | ✓ LCSC 1.801; DigiKey 0 (40 semanas) | **150 en LCSC** ya | Ninguno pin a pin con L1 + L5: con la Taoglas activa se puentea |
| TPS7A2032P (`U104`) | ✓ DigiKey 3.348; LCSC 0 | **150 en DigiKey** ya | Ninguna aprobada: la LP5907MFX-3.2 queda pendiente (pide menos de 10 µF a la salida; ADR 0105) |
| SAW B39162B8389P810 (`FL201`, `FL202`) | ✓ DigiKey 7.710, LCSC 218 | 300 en DigiKey al aprobar la v0 | — |

Lo que se compra ya (BMD-340, LSM6DSV32X, GVLB258.A, LC29H, BGA525N6, TPS7A2032P y 10 Ra-01SH) suma unos **US$ 4.920** (ya sin las 10 ADXL372, unos 177; detalle en `stock.md` y en [`alternativas-en-stock.md`](alternativas-en-stock.md)).

## 2. Placa desnuda

Placa de **6 capas** (desde el 23/11/2026; antes 4: ADR 0105, "Registro de decisiones"), 1,6 mm, 50 × 70 mm, FR4 Tg 150+ (S1000H), ENIG, máscara verde, impedancia controlada, ENIG también en los 5 pads de los resortes del inserto (el oro duro pasó a los pines del inserto, 14/11/2026), vía mínima de 0,45/0,2 mm. **Sin vías en los pads desde el 27/11/2026**, así que sin relleno de resina ni tapa (POFV); solo quedan las 4 vías térmicas del pad expuesto del TPS63900, abiertas ([`pedido-pcbway.md`](pedido-pcbway.md), "Placa").

Precio en línea de PCBWay del 27/11/2026, placa sola, sin envío (todas las variantes en [`pedido-pcbway.md`](pedido-pcbway.md), "Precios por variante"):

| Concepto | 10 placas (para 5 armadas) | 100 placas | Base |
|---|---|---|---|
| 6 capas, ENIG, impedancia, sin POFV (esta placa) | 234,25 | 317,89 | Cotización en línea de PCBWay; por placa 23,4 con 10 y 3,18 con 100 |
| Con POFV (la placa de antes, pedido W237290AS5P2) | 596,69 | 854,28 | Misma cotización con "via in pad" y relleno de resina; por placa 59,7 con 10 y 8,54 con 100 |

## 3. Armado (estimación)

Datos de la placa congelada (de `bom_pcbway.py` y `fabricacion.py`, 04/12/2026): **64 partes distintas**, **149 componentes**, unas **500 juntas SMD** (502 pads de cobre en las partes montadas), SMT de las dos caras (65 partes arriba y 84 abajo, dos pasadas de reflujo) salvo el pin del patch (a mano, después del reflujo). Encapsulados de riesgo: **DSBGA de 0,4 mm** (BQ25180; los load switches pasaron a SC-70-6), **LGA** (LSM6DSV32X, BMP581), TSNP-6 de 0,4 mm (BGA525N6), SAW de 1,4 × 1,1 mm, WSON con pad expuesto (TPS63900, NAND), módulos con pads abajo (BMD-340 de 68, LC29H) y el Ra-01SH almenado: rayos X en unos 8 por placa.

Con las tarifas publicadas de JLCPCB (Standard PCBA, la única que arma 0,4 mm; [tarifas](https://jlcpcb.com/help/article/pcb-assembly-price), leídas el 08/11/2026) como referencia:

| Concepto | 5 placas | 100 placas |
|---|---|---|
| Setup de las dos caras + dos stencils (desde el 27/11/2026: el armado es de dos caras) | 2 × (25,56 + 8,21) | 2 × (25,56 + 8,21) |
| Carga de partes "extended" (unas 50 × 1,53) | 76,50 | 76,50 |
| Colocación y prerreflujo (0,0016 + 0,016 por junta) | 42 | 847 |
| Rayos X (9 por placa: 1,64 hasta 10 piezas, 0,49 de 51 a 200) | 22–74 | 441 |
| Soldadura a mano del patch | 3,66 | 5,22 |
| Fixture, manipulación y por placa | 34 | 104 |
| **Total JLCPCB (cálculo)** | **unos 250–300** (50–60 por placa) | **unos 1.545** (15,5 por placa) |

**PCBWay** no publica tarifa por junta: se toma el mismo orden, **150–350 para 5 placas** y **12–20 por placa a 100** (**estimación**, a reemplazar con su cotización). El stencil con marco, si no viene incluido: 15–30 (**no verificado**).

## 4. Envío e importación (lugares a completar)

| Concepto | 5 placas | 10 | 100 | Fuente |
|---|---|---|---|---|
| Courier de China (placas armadas, sin batería) | 40–80 | 50–90 | 120–250 | **Estimación**; se cotiza con el pedido |
| Partes de DigiKey que compra PCBWay (turnkey completo desde el 04/12/2026; antes, el patch mandado por nosotros) | 30–60 | 30–60 | 60–120 | **Estimación** |
| Impuestos y despachante en Argentina | **A definir** | **A definir** | **A definir** | Consulta 4 de [`consultas.md`](consultas.md). Para el cálculo de abajo, **supuesto de trabajo** de 50 % sobre el valor en origen más los honorarios, **no verificado** |

## 5. Costo por pod

Placa armada en origen, sin batería, carcasa ni importación (variante base AA; los rangos suman los extremos de cada fila):

| | 5 placas | 10 placas | 100 placas |
|---|---|---|---|
| Partes (tabla generada de la sección 1) | 74,05 | 65,13 | 53,98 |
| Placa desnuda de 6 capas sin POFV (se piden 10 para armar 5; precio en línea de PCBWay, sección 2) | 46,85 | 23,43 | 3,18 |
| Armado | 30–70 | 20–35 | 12–20 |
| Envío desde China | 14–28 | 8–15 | 2–4 |
| **Placa armada en Buenos Aires, sin impuestos** | **unos 165–219** | **unos 117–139** | **unos 71–81** |
| Batería certificada, carcasa MJF con junta y etiqueta (de `pod-f3.md`, **no verificado**) | 12–18 | 12–18 | 11–16 |
| **Pod completo, sin impuestos** | **unos 177–237** | **unos 129–157** | **unos 82–97** |

- A 100, la placa armada (71–81 con 6 capas y la placa al precio en línea sin vías en los pads, 27/11/2026; 73–88 con la estimación de antes; 71–84 en 4 capas; sin el oro duro selectivo desde el 14/11/2026) queda en el orden de los 85–95 a nivel de placa de `pod-mecanica-produccion.md`, y el pod completo, **arriba de los US$ 80** del ADR 0105. Lo que más mueve: la **LC29H** (12,25), el **BMD-340** (9,60), el armado, la NAND y el **patch** (7,05 la GVLB258.A) (la de 2 Gbit ya está en el diseño; la variante de 4 Gbit suma **+6,78**).
- Con la EA en todas: **+12,41** por pod a 100.
- Con los impuestos argentinos (supuesto de 50 %), multiplicar por 1,5 lo que viene de afuera.

## 6. NRE (una vez, estimación)

| Concepto | US$ | Nota |
|---|---|---|
| v0: 10 placas, 5 armadas, partes y envío | 1.000–1.500 | Secciones 1–4 con 5 placas |
| v0: lo que no se suelda (2 Taoglas AGVLB.25B de rescate y el kit de banco, con 2 FPC Molex para el A/B de LoRa) | unos 72 | Tabla generada de la sección 1 |
| v0.1: segunda vuelta igual | 800–1.300 | Dos vueltas antes del piloto (sección 11 de `pod-mecanica-produccion.md`) |
| Plantilla de prueba con pogo (fin de línea) | 300–800 | **No verificado** |
| Base de carga de prueba (B-907) | 200–500 | **No verificado** |
| Ajuste del patch por Taoglas (servicio CSA.20) o cámara | 1.000–3.000 | **No verificado**; consulta 6 |
| Ensayos de laboratorio y certificado para ENACOM | 3.000–8.000 | **No verificado**; consulta 3 |
| VID de USB-IF | unos 6.000 | De `pod-mecanica-produccion.md`, **no verificado** |
| Despachante (por envío) | A definir | Consulta 4 |

## Cómo actualizar

1. Cambiar el precio o la fuente de una parte en `hardware/tools/datos/partes_pod_v0.csv` (escalones `cantidad:precio` separados por `;`, con la fecha).
2. Correr `python3 hardware/tools/bom_pcbway.py`: reescribe las listas y [`costo-partes-pod-v0.csv`](costo-partes-pod-v0.csv), y muestra los totales por placa.
3. Las tablas de la sección 1 (entre los marcadores) se reescriben solas en el paso 2. A mano: la sección 5 con los totales nuevos y las secciones 2–4 con las cotizaciones de PCBWay y JLCPCB.
