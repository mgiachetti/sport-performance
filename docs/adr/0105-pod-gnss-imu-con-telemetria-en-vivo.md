# 0105. Pod GNSS + IMU: doble banda L1/L5, telemetría en vivo por LoRa a un gateway en la cancha, cálculo en la tablet con el dominio y posprocesado después de la sesión

- Estado: Propuesto
- Fecha: 2026-11-07
- Issue: #116 (B-901)

## Contexto

La Fase 3 es un pod por jugador con firmware propio sobre hardware genérico. Lo que guarda en storage y en Postgres ya está decidido en [ADR 0005](0005-pod-crudo-en-storage.md). El backlog proponía prototipar con WisBlock: el RAK4631 (nRF52840 + SX1262) y el RAK12500 (u-blox ZOE-M8Q, una sola banda L1), con descarga por BLE.

Con el club se definieron estas condiciones:

- **El GPS tiene que ser bueno en Argentina.** Satélites visibles hay de sobra: GPS, Galileo, GLONASS y BeiDou se ven bien (GLONASS solo en L1). Los problemas son otros tres:
  - **No hay SBAS en Sudamérica**: WAAS y EGNOS no cubren la región.
  - **El retardo ionosférico** es alto: Buenos Aires está bajo la influencia de la cresta sur de la anomalía de ionización ecuatorial, y el ciclo solar viene de su pico. Un receptor de una sola banda no lo cancela.
  - **El multicamino** de tribunas, árboles y el propio cuerpo del jugador.
- **Datos en vivo.** El staff quiere ver durante el partido si un jugador se esforzó de más y hay que cambiarlo. Las bandas de frecuencia cardíaca quedan para el futuro: el esfuerzo se lee de las corridas, los sprints y los contactos.
- **Cantidad y costo:** 100 pods, fabricados en China, a unos US$ 80 por pod o menos (precio en origen).

El relevamiento de partes, precios, regulación y RAMSAC, con sus fuentes, está en [`docs/hardware/pod-f3.md`](../hardware/pod-f3.md). Los precios son de páginas cacheadas o agregadores. Lo que no se pudo confirmar dice "no verificado".

## Decisión

### Hardware del pod

- **GNSS de doble banda L1 + L5** a 10 Hz, con las 4 constelaciones a la vez.
  - **Por qué doble banda:** medir en dos frecuencias cancela el retardo ionosférico y rechaza mejor el multicamino. En L5 se ven desde acá Galileo E5a, GPS L5 y BeiDou B2a. GLONASS aporta solo en L1.
  - **Qué usa Catapult:** según las fotos internas de su presentación ante la FCC (2ADAL-S7401), que revisó el equipo, el Vector S7 lleva un **u-blox EVA-M8Q**, de una sola banda (L1), con 10 Hz en varias constelaciones o 18 Hz solo con GPS. Un receptor de doble banda puede igualarlo o superarlo en la medición cruda; lo que hay que alcanzar es su procesamiento.
  - **Por qué 10 Hz:** es la frecuencia de Catapult Vector. Subir a 18 o 25 Hz aporta poco frente a la precisión.
  - **Quectel LC29H(AA), opción principal del pod**, a unos US$ 7,40 contra unos US$ 19–21 del F10N-20 ([página de la serie](https://www.quectel.com/product/gnss-lc29h)).
    - Posiciona a 10 Hz y se supone que da la **velocidad por Doppler a 10 Hz** (el banco lo confirma, con el filtrado y la latencia del módulo), que es lo que importa para la carga: Vmax, HSR, sprints y aceleraciones. La distancia también se integra mejor desde esa velocidad que desde diferencias de posición.
    - **Crudo de la AA**, según la *LC29H&LC79H Series GNSS Protocol Specification* V1.5 ([`lc29h-protocolo.md`](../hardware/lc29h-protocolo.md)):
      - **La AA no tiene modo base**: `$PQTMCFGRCVRMODE` es solo de BA, CA, DA, EA y EL (§2.3.14).
      - **Saca RTCM3 MSM4 o MSM7** con `$PAIR432` y **efemérides** con `$PAIR436` (§2.4.39 y §2.4.43; tabla 8, sin restricción de variante en la salida), con la salida RTCM3 del UART prendida por `$PQTMCFGPROT` (§2.3.38).
      - La tasa (la página de la serie dice crudo a 1 Hz), si se guarda y si afecta el PVT a 10 Hz **se verifican en el banco**.
      - Sin crudo, el AA sigue sirviendo por el Doppler.
  - **Placa lista para la EA.**
    - Todas las variantes del LC29H tienen el mismo encapsulado, de 12,2 × 16,0 × 2,5 mm ([especificación V1.8](https://quectel.com.cn/wp-content/uploads/2021/08/Quectel_LC29H系列_GNSS_模块产品规格书_V1.8.pdf), [V1.2](https://quectel.com/content/uploads/sites/3/2022/06/Quectel_LC29H_GNSS_Specification_V1.2.pdf)). Que los pines sean iguales uno a uno está **no verificado**: antes de dibujar la placa se compara en el *LC29H Hardware Design* o se consulta a Quectel.
    - La placa conecta el **RX de la UART del GNSS** a la segunda UART del nRF52840, más el PPS y el reset. Así, una tanda lleva AA o EA sin rediseñar. Lo que cambia con la EA es el firmware: pasar el RTCM de LoRa al módulo y leer el estado del RTK.
  - **LC29H(EA) con RTK en vivo, como opción para uso táctico** (distancias entre jugadores, formaciones):
    - Hace RTK a 1–10 Hz con correcciones de una base en la cancha; la EA está a la venta ([Future Electronics](https://www.futureelectronics.com/p/semiconductors--analog--sensors--gyro-angular-rate/lc29heata-quectel-3214812), [hoja de datos](https://xonstorage.blob.core.windows.net/pdf/quectelwireless_lc29heamd_apr22_nocat_xonlink.pdf)).
    - El gateway difunde el RTCM **una sola vez para todos los pods** por LoRa, y los pods escuchan, lo que suma unos pocos mA. **Que entre está no verificado:**
      - MSM7 con 4 constelaciones y doble banda son de varios cientos de bytes a 1 kB/s, contra unos 680 B/s de SF7 / 125 kHz, con tramas de hasta 255 B y límites de permanencia por canal.
      - El gateway SX1302 es half-duplex: mientras difunde, no recibe en ninguno de los 8 canales, y le quita turnos a los 160 pods / 2 s del vivo.
      - Mitigaciones a medir en el banco: MSM4, menos constelaciones, correcciones cada 2–5 s, un canal de bajada de 500 kHz o una radio aparte para transmitir.
    - Con la EA, el PPK pasa a ser un respaldo opcional, para los tramos en que se perdieron correcciones.
  - **u-blox NEO-F10N-00B-20, solo como comparación en el banco.** Es la única variante del F10N con fase portadora (`UBX-RXM-RAWX`). La -00B-00 no tiene salida cruda.
  - **Quectel LG290P como base de la cancha y como referencia** (una por cancha, no por jugador):
    - Recibe 4 bandas (L1/L2/L5/E6) y saca fase portadora a 10–20 Hz según el [foro de Quectel](https://forums.quectel.com/t/lg290p-10-20-hz-raw-carrier-phase-observations-and-multi-receiver-synchronization/61346), **no verificado** contra la hoja de datos ([especificación](https://www.quectel.com.cn/wp-content/uploads/2024/12/Quectel_LG290P系列_GNSS_模块产品规格书_V1.4.pdf)).
    - Consume unos 98 mA y cuesta US$ 67–107 en DigiKey ([LG290P](https://www.digikey.bg/en/product-highlight/q/quectel/lg290p-03-gnss-module)): no entra en el pod.
    - Es la **base principal del PPK y del RTK**, con línea de base casi nula. RAMSAC queda como respaldo.
    - En el banco y en la cancha es la **referencia** para medir qué tan lejos están el AA, la EA y el F10N.
  - **Descartados:**
    - LC79H: generación anterior, con crudo a 1 Hz (AL) o a 1/2/5 Hz (EL), y nada que haga mejor que el LC29H.
    - LG69T: automotriz, más grande y sin precio. Trae funciones que no sirven en un jugador (navegación a estima, rumbo).
    - LC29H BA y CA: navegación a estima pensada para vehículos.
    - LC29H BS como base: el LG290P tiene más bandas y calidad de referencia, y una sola base sirve para PPK, RTK y validación.
    - LC29H DA: RTK solo a 1 Hz.
    - Allystar TAU1201/1202, sin salida cruda confirmada. Unicore UM620N, sin precio ni salida cruda confirmados.
  - **El banco** ([`banco-gnss.md`](../hardware/banco-gnss.md)) se reduce a lo mínimo: un LC29H(AA) en placa para saber si tiene crudo y velocidad Doppler, y los dos LG290P (base y referencia). El RTK de la EA, el consumo y la convivencia con LoRa se miden en la v0.
- **Prototipo: directo a la placa v0 con módulos** ([`pod-v0.md`](../hardware/pod-v0.md)), sin placa intermedia de desarrollo.
  - Solo módulos (Raytac MDBT50Q-P1MV2 con nRF52840, E22-900M22S con SX1262, LC29H), ningún chip de radio soldado directo: el RF de cada módulo ya viene resuelto. El MDBT50Q expone los 48 GPIO del nRF52840, así que el LoRa va en su propio bus SPI, la IMU y el UWB en otro, la NAND en el SPIM3, y queda margen.
  - **LED RGB de estado** con guía de luz en el borde de la nuca: arranque, GNSS, enlace, grabación, batería, base, DFU y "buscar mi pod", siempre con color y patrón; el club elige apagarlo durante el juego. Buzzer opcional sin montar.
  - **Lugares de rescate** para corregir en la mesa sin otra vuelta: 0 Ω y componentes sin montar en la cadena RF del GNSS (SAW, LNA, red pi, bias-T), la antena activa por U.FL como alternativa al patch, IMU de respaldo, puentes en cada riel. El conector de QGNSS del UART del GNSS y los 0 Ω alrededor de los traductores salieron el 25/11/2026: llenaban la esquina de arriba a la izquierda y la placa de 6 capas no se podía rutear ahí; QGNSS habla con el módulo a través del nRF (puente USB-UART en el firmware).
  - Las E/S del LC29H son de 2,8 V: hace falta traductor de niveles con el nRF52840, que corre a unos 3,4 V del riel del sistema (Hardware Design del LC29H, tabla 10). V_BCKP, necesario para que el LC29H arranque, lleva su propio LDO de 3,0 V desde la batería con el EN directo de SYS (se corta en modo envío), y el VCC del GNSS sale de un LDO fijo de 3,2 V con EN y descarga activa, que hace el corte. **WAKEUP va al nRF**: sin él el GNSS no vuelve del backup.
  - Se fabrica en PCBWay (compra las partes que no están en LCSC): 10 placas, 5 armadas.
- **Antena:**
  - **Patch cerámico pasivo apilado L1 + L5 soldado en la placa, con la cadena de SAW y LNA de la placa montada** (decisión del usuario, 08/11/2026). Candidatos: **Taoglas GVLB208.A** (20 × 20 × 8,8 mm) y una opción de 25 × 25 × 8 mm como la **Quectel YFGC000WWAM** (medidas, banda y footprint **no verificados**). Los dos piden un plano de tierra grande (70 × 70 mm el GVLB208): el ajuste sobre la tierra de la placa se mide en el arranque.
  - **No es plano**: un patch de una capa de unos 4 mm pierde alrededor de 6 dB en L5, así que un pod de ≤ 15 mm con L5 no se puede. El espesor objetivo pasa a **unos 19–21 mm** (`pod-mecanica-produccion.md`). **Solo L1** (un patch plano de una banda) **se descartó**: el usuario mantiene L1 + L5.
  - **Cadena por defecto**: patch → ESD → bloqueo de DC → SAW L1 + L5 → LNA BGA525N6 (modo estándar, unos 17 dB) → SAW → atenuador en 0 Ω → red pi → RF_IN. Ganancia total típica de unos 13 dB en L1 y 16 dB en L5, debajo de los < 17 dB que acepta el LC29H; en alta ganancia del LNA, L5 llega a unos 17 dB y va un atenuador de 2–3 dB. El SAW va **antes del LNA** porque el pod transmite LoRa a centímetros del receptor.
  - La **Taoglas AGVLB.25B** (patch activo de 25 × 25 mm en una carcasa de 35 × 35 × 12 mm, 18 g, LNA de unos 29 dB) queda como **referencia de banco y rescate** por el U.FL que ya está en la placa, con su bias-T, el LNA de la placa puenteado y un **atenuador** de 6–10 dB (unos 12,5 dB desde el 04/12/2026, ver el registro). La DC de su bias-T queda del lado del U.FL, detrás de un capacitor: nunca llega al patch ni al SAW (`pod-v0.md`).
  - **Separación física** entre la antena GNSS (arriba, mirando al cielo) y la antena de LoRa (FPC de 45 × 10 mm en la carcasa, del lado opuesto; desde el 15/11/2026 es una antena chip en la placa, ver "Registro de decisiones"). El riesgo de convivencia es el ruido de banda ancha del PA del LoRa dentro de las bandas del GNSS: lo cubren la separación y un pasabajos sin montar del lado del LoRa; los SAW del lado del GNSS sacan lo que está fuera de banda.
  - **Costo y peso**: patch + 2 SAW + LNA + adaptación cuestan unos €8–10 menos que la Taoglas y pesan unos 5–8 g menos (estimaciones, `pod-f3.md`).
- **IMU:**
  - **ST LSM6DSV320X:** en un solo chip, 6 ejes con un canal de ±2–16 g y otro canal de alto rango de ±32–320 g, independientes.
  - El canal de alto rango es para los impactos: con ±16 g los tackles saturan. De esos impactos salen `contacts_n` y `scrums_n`, **solo en rugby**. En hockey no hay contactos ([ADR 0017](0017-deporte-y-sexo-en-el-modelo.md), [ADR 0091](0091-datos-de-cancha-de-hockey.md)).
  - **Respaldo si no hay stock** (LCSC tenía 45 unidades): ICM-42688-P más ADXL372.
- **Barómetro: Bosch BMP581** (respaldo: Infineon DPS368) en el bus I2C, para la altura del pod fusionada con la IMU: la levantada en el line, los saltos y el apoyo a `time_to_feet_s`. Cuesta unos US$ 1,23 y usa el pin que quedaba libre. Necesita una **ventilación con membrana de ePTFE** en la carcasa. Una métrica de altura nueva se define con el club en el diccionario de métricas antes de usarla (`pod-v0.md`).
- **MCU y radio:** nRF52840 (BLE) + SX1262 (LoRa).
  - **nRF52840 en el módulo Raytac MDBT50Q-P1MV2** (antena PCB, los 48 GPIO, cristal de 32 MHz y bobina del DC/DC adentro), unos US$ 6,65–8,50: uno a tres dólares más que el Ebyte E73, que se descartó porque saca solo 31 GPIO y la v0 los usaba todos. FCC ID SH6MDBT50Q; que cubra la -P1MV2, y CE e IC, **no verificados**. La -U1MV2 (U.FL) es el rescate si el cuerpo tapa el BLE.
  - **LoRa con el Ebyte E22-900M22S**, unos US$ 4,63. Sus certificaciones FCC/CE no están verificadas.
  - **Sin interruptor mecánico**: el pod pasa solo entre base, activo, espera, System OFF (despierta por movimiento de la IMU, al conectar la base o al meterlo en el chaleco) y modo envío (sale solo al conectar la base). Un **sensor Hall omnipolar (DRV5032FB) frente a un imán encapsulado en el bolsillo del chaleco** dice si el pod está puesto: solo con el chaleco puesto y movimiento prende el GNSS y graba, y ponerse o sacarse el chaleco marca el inicio y el fin de la sesión. El pod no tiene magnetómetro, así que el imán no afecta los cálculos. Los tiempos entre estados (incluido el de gracia fuera del chaleco) son configuración del club. El GNSS se corta con el EN de su LDO; el E22, con un load switch (para recuperar la radio, no por consumo), y la NAND tiene uno sin montar. Antes de entrar en modo envío (también por batería crítica), el firmware espera que la NAND termine de escribir. En System OFF el pod consume unos 50–70 µA (estimación; lo domina el backup del GNSS), lo que da meses de reposo; para almacenamiento largo está el modo envío (`pod-v0.md`, "Estados de energía y consumo").
  - Por qué nRF52840 y no un STM32: BLE en el mismo chip, USB, AES en hardware, PPI para capturar el PPS sin la CPU, bajo consumo y drivers en Zephyr para el SX126x, la IMU y el barómetro. El procesamiento pesado va en la tablet y el worker, no en el pod. El RAK4630 no entra en la v0 (otro encapsulado).
- **Memoria:** NAND SPI de **2 Gbit**, la **Winbond W25N02KV** (decisión del usuario del 09/11/2026: alcanza si entran unas 8 sesiones; antes era de 4 Gbit). El cálculo está en `pod-f3.md`:
  - Una sesión de 3 h son unos 27 MB sin las mediciones crudas del GNSS, y unos 49 MB con crudo a 1 Hz (con el barómetro). Con los registros del formato v1 del log ([ADR 0106](0106-sistema-del-pod-flota-ubicacion-protocolo-seguridad-y-datos.md)), unos 2,9 kB/s y 4,9 kB/s.
  - En 2 Gbit (256 MB, 2048 bloques) entran **8 sesiones de 3 h** sin crudo y 4 con crudo, después del índice y de los bloques malos que admite la hoja.
  - La **W25N04KV de 4 Gbit** entra en el mismo lugar con el mismo driver (16 sesiones, 9 con crudo) para una variante de más capacidad; cuesta unos US$ 6,78 más por placa a 100.
- **Batería: LiPo de 500–600 mAh** (decisión del usuario; **desde el 30/11/2026, celda de 30 × 40 mm con la 603040 de unos 800 mAh como preferida y el NTC en la placa**, ver "Registro de decisiones"), protegida, de un proveedor con informe UN38.3 e IEC 62133, con NTC y conector con llave. Objetivo de 4–5 h de sesión. Cargador BQ25180 a 300–350 mA (es lineal, dentro de una carcasa cerrada) y medidor de carga MAX17048.
  - El consumo estimado era de unos 50–60 mA en actividad con la Taoglas: la rama del GNSS con el LNA de la antena son unos 42–48 mA, más el nRF52840, la IMU, la NAND y unos pocos mA de promedio de LoRa. Con el patch pasivo, el LNA de la placa toma 2,3 mA en modo estándar contra unos 18 mA del de la Taoglas: unos 15 mA menos (estimación, se mide en el banco).
  - Con 500–600 mAh eso da unas 8–12 h: de 1,6 a 3 veces la sesión, con margen para frío y envejecimiento (se mide en el banco). Con la 603040 de unos 800 mAh (30/11/2026), unas 13–23 h según la antena (`pod-v0.md`).
- **Conexión externa: solo los contactos de la base** (decisión del usuario): pads planos dorados en el pod (VBUS, D+, D−, GND y DETECT; los resortes van en la base, que da VBUS solo con un pod asentado), con llave mecánica e imanes polarizados, switch de entrada con OVP y ESD de ±8 kV por contacto. Sin USB-C, la carcasa queda estanca y no hay dos fuentes de VBUS en paralelo.
- **UWB opcional para deportes bajo techo** (Qorvo DW3110 o su sucesor QM33, canales 5 y 9):
  - La placa lleva **el lugar para el chip, su antena y su cristal**, sin montar en la tanda de 100. Montarlo después no obliga a rediseñar la placa **siempre que el lugar se haya probado**: algunos prototipos de B-909 lo llevan montado para validar el diseño de RF a 6,5–8 GHz.
  - **Encapsulado:** el DW3110 es WLCSP, que puede exigir paso fino o vías en el pad en todas las placas aunque no se monte. Hay que comparar con el DW3210 o el QM33 en un encapsulado más simple antes de cerrar la placa (**no verificado**).
  - **Para qué:** bajo techo (gimnasio, cancha cubierta, deportes indoor) no hay GNSS, y UWB da posición de 10–30 cm. Afuera, el GNSS de doble banda alcanza.
  - **Costo estimado por pod si se monta:** unos US$ 9–12. El chip cuesta US$ 6,64 @100 en LCSC o US$ 8,77 @100 en RFMW, sin stock en ninguno de los dos al relevarlo; se suman antena chip, cristal, pasivos y el armado, cuyo costo **no está verificado**.
  - **Modo TDoA:** el pod solo emite pulsos cortos y las anclas escuchan. El límite de potencia de UWB aplica a quien transmite, así que las anclas pueden usar antenas directivas de más ganancia **en recepción** y recuperar alcance. Si las anclas se sincronizan por el aire, esas tramas sí cuentan contra el límite. Las anclas van altas y alcanza con que cada pod vea al menos 4.
  - **DW3000 y no DW1000, salvo que la prueba diga otra cosa:** consume cerca de un tercio, tiene seguridad 802.15.4z (STS), es más chico y es el producto vigente. El DW1000 tiene más alcance (modo de 110 kbps y canales bajos), pero esos canales tienen restricciones en varios países, y su ciclo de vida es un riesgo.
    - Según las fotos internas de su presentación ante la FCC (2ADAL-S7401), que revisó el equipo, el Catapult Vector S7 usa un DW1000 con antena Taoglas. Es un diseño de 2019–2020, anterior al DW3000.
    - B-911 compara los dos en el mismo lugar bajo techo, con el pod en la espalda de un jugador: alcance y proporción de paquetes recibidos.
  - **Sin GNSS no hay hora para los turnos de LoRa.** Bajo techo, los pods toman la hora de una **baliza LoRa del gateway**: así el pod sigue solo emitiendo en UWB, sin el consumo de escuchar a las anclas.
  - **Anclas e instalación** (unas 4–6 en una cancha cubierta de 40 × 20 m; **no verificado**) se compran solo para el lugar que las necesite. Quedan fuera del objetivo de US$ 80.
- **Ubicación:** en un chaleco, **entre los omóplatos**, con la antena hacia arriba. Es la misma ubicación de Catapult, así lo medido se compara con primera.
- **Objetivo de costo: US$ 80 por pod en origen, para 100 unidades.**
  - El relevamiento da unos **US$ 75–85** en el caso optimista, que es el de la decisión: LC29H(AA), MDBT50Q + E22, LSM6DSV320X, antena Taoglas y NAND de 2 Gbit, con el PCB y la carcasa en el extremo bajo o alto de su rango.
  - **Con la EA**, se suma la diferencia de precio con la AA. La EA no tiene precio relevado; como referencia, la DA cuesta €20,53 @100 contra US$ 7,40 de la AA. La diferencia de unos US$ 12–15 por pod está **no verificada**.
  - Da unos **US$ 113** en el caso pesimista (los extremos altos de la tabla): F10N-20, RAK4630 y antena Linx, cuyo precio está **no verificado**. Queda como referencia, porque el F10N ya no es el GNSS del pod.
  - **Lo que más pesa es la antena GNSS de marca**, de €19,87–21,03 la Taoglas en DigiKey. Hasta con la opción barata, los US$ 80 quedan justos. Con el patch pasivo como antena principal, la antena y su cadena cuestan unos €8–10 menos (estimación): el caso de la decisión baja en esa cifra. Con el F10N, los US$ 80 solo se alcanzan con una antena L1/L5 activa china de unos US$ 4–8, cuyo precio no está verificado.

### Telemetría en vivo

- **Radio y banda:** LoRa en **915–928 MHz únicamente**. La Res. ENACOM 581/2018 declaró esa banda de uso compartido sin autorización para usarla (citada por la Res. 1132/2023). El tramo 902–915 MHz tiene otro régimen y no se usa. La potencia máxima en Argentina **no está verificada**: el pod se configura con la potencia que surja de la norma, no con la del plan AU915.
- **Protocolo propio, no LoRaWAN, con turnos (TDMA)** sincronizados por la hora del GNSS: todos los pods la tienen al microsegundo con el PPS (bajo techo, con la baliza del gateway; ver UWB). Cada pod transmite en su turno, así los paquetes no chocan.
  - **Riesgo regulatorio:** canales fijos podrían no cumplir las reglas de salto de frecuencia o de tiempo de permanencia por canal de la norma Q2-63.03, parecidas a las de la FCC 15.247. La banda útil es de solo 13 MHz. Si la norma lo pide, cada trama cambia de canal siguiendo una secuencia conocida por todos. Es una pregunta explícita de B-903.
- **Qué se transmite:** cada pod arma un resumen por segundo y manda **dos resúmenes juntos cada 2 s**, en unos 40 bytes. El resumen incluye:
  - metros recorridos;
  - velocidad máxima;
  - aceleraciones y desaceleraciones de más de 2 m/s²;
  - impactos de la IMU;
  - carga acelerométrica (`accel_load_au`);
  - posición.
- **Capacidad:**
  - Un paquete de 40 B en SF7 / 125 kHz ocupa unos 82 ms en el aire.
  - Con turnos de unos 100 ms (paquete más tiempo de guarda), una trama de 2 s tiene 20 turnos por canal: **unos 160 pods en 8 canales**. Con el paquete completo (encabezado, estado y MIC) y la bajada, la capacidad baja a **unos 120 pods sin RTK**: ver [ADR 0106](0106-sistema-del-pod-flota-ubicacion-protocolo-seguridad-y-datos.md). Alcanza para entrenar una categoría entera a la vez.
  - 30 pods ocupan cerca del 15 % de cada canal. Cada 1 s sería el 31 %, con capacidad para unos 80 pods: por eso la cadencia es de 2 s.
- **Gateway de 8 canales SX1302** (RAK7268V2, unos US$ 139–170), en un **mástil de 3–5 m** al costado de la cancha, para quedar por encima de los jugadores.
  - Se conecta a la **tablet del staff** por Ethernet o por Wi-Fi local, con un packet forwarder, y **funciona sin internet**.
  - El forwarder tiene que dejar pasar tramas que no son LoRaWAN, con una sync word privada. Se verifica en B-905.
  - Solo si hay conexión al exterior (Wi-Fi del club o 4G), el vivo sube al servidor para que también lo vea quien no está en la cancha.
- **Privacidad y seguridad (son datos de menores):**
  - **Cifrado y autenticación:** cada paquete va cifrado y autenticado con AES-CCM. Las claves por pod, la rotación y el contador persistente están en el [ADR 0106](0106-sistema-del-pod-flota-ubicacion-protocolo-seguridad-y-datos.md).
  - **Sin datos personales en el aire:** el paquete lleva solo el id del pod. Qué pod usa cada jugador lo sabe solo la app, que lo asigna en cada sesión.
  - **Quién ve la pantalla en vivo:** solo el staff, según la matriz de permisos ([ADR 0025](0025-matriz-de-permisos.md)): el entrenador y el preparador físico asignados a la categoría, y la administración. Ningún jugador ve nombres de otros.
  - **Consentimiento:** reemplazado por el consentimiento propio `location` del [ADR 0106](0106-sistema-del-pod-flota-ubicacion-protocolo-seguridad-y-datos.md). Texto anterior: el seguimiento por GNSS necesita el consentimiento de datos del jugador. Si el texto vigente no menciona la ubicación, se publica una versión nueva del texto ([ADR 0043](0043-consentimientos.md)). Sin consentimiento, el pod no se asigna.
  - **Retención:** las trazas de posición tienen una retención propia (ADR 0044), que se define en B-908. Las cubren la exportación y el borrado del titular.
- **El cálculo del vivo se hace en la tablet**, con **las mismas funciones de `packages/domain`** que usa el worker después. El pod solo resume y no decide nada. Así, cambiar una regla no exige actualizar el firmware de 100 pods, y el vivo y el informe calculan igual.
- **Las señales de esfuerzo son reglas declarativas por club**, con valores por defecto en seeds, como el motor de alertas ([ADR 0022](0022-motor-de-reglas-de-alerta.md)):
  - **Volumen del partido, como % del promedio propio por partido:**
    - HSR absoluto (5,5 m/s en varones y 5,28 m/s en mujeres, o el umbral de primera);
    - HSR relativo (más del 60 % de la Vmax del jugador);
    - sprints, aceleraciones y desaceleraciones de más de 2 m/s²;
    - `accel_load_au`.

    Nunca se usa el nombre "PlayerLoad".
  - **Caída de intensidad:** los metros/min de los últimos 5 min frente al pico del partido.
  - **Velocidad máxima reciente frente a la Vmax propia**, que sale del `sprint_40` o del máximo de la temporada.
  - **Esfuerzos repetidos sin recuperar:**
    - en rugby, RHIE: sprint, contacto de la IMU y sprint con poca pausa;
    - en hockey no hay contactos ([ADR 0091](0091-datos-de-cancha-de-hockey.md)), así que se cuentan esfuerzos de alta intensidad repetidos solo con corridas y aceleraciones.
  - **Jugador sin promedio propio todavía:** el estado es "historia insuficiente", como el ACWR con menos de 28 días, y se usan su Vmax y los umbrales absolutos.
- **Es una heurística.** La pantalla dice "sugiere revisar", con ícono y texto. Correr menos puede ser táctico y no fatiga: **el cambio lo decide el entrenador**. No es un dispositivo médico (principio 7).

### Después de la sesión

- **El pod graba todo a tasa completa:** GNSS a 10 Hz, la IMU a 100 Hz o más y las ráfagas de impacto.
- **Se descarga por una base con resortes pogo contra los pads del pod** (el pod no tiene USB-C), que también carga el pod. Por BLE, una sesión de 49 MB con crudo son unos 8 min por pod: con 100 pods no es viable.
- El crudo va a storage como dice [ADR 0005](0005-pod-crudo-en-storage.md).
- **Posprocesado PPK en el worker**, con dos fuentes de corrección:
  - la **base de la cancha (LG290P)**, grabando crudo con la línea de base casi nula;
  - **o, como respaldo, el RINEX de 1 s de RAMSAC** (IGN), de las estaciones IGM0/IGM1 de CABA, a unos 15 km de Munro según una estimación.
- **Cómo se corrige el AA con crudo a 1 Hz:**
  - El error de la posición sola es sobre todo **lento** (ionosfera, órbitas y relojes cambian en minutos). Cada segundo, el PPK da una posición corregida, y la diferencia con la posición propia del pod es un **desvío**. Ese desvío se interpola entre segundos, en tramos que se cortan cuando cambia el conjunto de satélites usados, y se resta a la traza de 10 Hz. **Solo es posible si el AA saca crudo** (no verificado); si no, el AA queda con la posición sola de doble banda.
  - No corrige el multicamino rápido, que filtran la IMU y el procesamiento.
  - La velocidad y la distancia salen del Doppler a 10 Hz, sin depender del crudo.
  - En un jugador en movimiento se espera precisión de **decímetros, no centímetros**: el cuerpo tapa satélites y hace perder la fase portadora, y con crudo a 1 Hz se recupera más lento. Para el mapa de calor y la trayectoria alcanza.
- **Con la EA**, el RTK en vivo ya da centímetros y el PPK es un respaldo opcional.

  Que RAMSAC rastree L5/E5a y si el servicio tiene costo están **no verificados**.
- **Métodos:** el método es `pod` (CLAUDE.md, principio 4), con dos variantes que se guardan las dos:
  - `pod_live`: lo calculado en vivo con los resúmenes;
  - `pod_ppk`: lo procesado después con el crudo y el PPK;
  - `pod_rtk`: la posición RTK en vivo de la EA, si se monta;
  - `pod_uwb`: posición por UWB bajo techo, si se monta (B-911).

  Los informes, el panel y las alertas usan `pod_rtk` cuando su proporción de soluciones "fixed" en la sesión supera el umbral del club; si no, `pod_ppk`; y si no hay ninguno, `pod_live`. Nunca se comparan las variantes entre sí, ni contra Catapult, sin avisar.
- **Bandas de FC:** quedan diferidas, pero el firmware conserva el rol de central BLE para leer una banda estándar y retransmitirla por LoRa, sin cambiar el hardware.

## Alternativas descartadas

- **BLE, Wi-Fi o 2,4 GHz propietario para el vivo.** El cuerpo absorbe mucho los 2,4 GHz, así que con 30 jugadores en 100 × 70 m el alcance hasta el costado no es confiable. Wi-Fi además gasta mucha batería.
- **4G en cada pod.** Tiene costo por jugador, consumo y depende de la cobertura de cada club.
- **GNSS de una sola banda (L1)**, por ejemplo el RAK12500 / ZOE-M8Q del backlog. Ahorra unos US$ 5–10, pero no resuelve la ionosfera ni la falta de SBAS, que son el problema en Argentina.
- **Sin acelerómetro de alto rango.** Ahorra unos US$ 2–4, pero en rugby los contactos saturan un acelerómetro de ±16 g.
- **RTK en vivo en toda la tanda.** Que las correcciones entren por LoRa, con el gateway half-duplex, está **no verificado**; la EA cuesta más que el AA, y la carga no necesita centímetros. Queda como opción para uso táctico, con la placa lista para la EA.
- **LG290P en cada pod.** Tiene el mejor crudo, pero cuesta US$ 67–107 y consume unos 98 mA: va solo como base y referencia.
- **Descarga solo por BLE.** No escala a 100 pods (ver arriba).

## Consecuencias

- **Mecánica, producción y certificación** (solo contactos para la base de pogo, batería de 500–600 mAh, IP67, base, prueba de fin de línea, programación de producción, ENACOM antes del piloto, dos vueltas de placa): `docs/hardware/pod-mecanica-produccion.md`.
- **Homologación ante ENACOM.** El nuevo RAMATEL (Res. 57/2026, vigente desde el 01/12/2026 según la Res. 843/2026) define "comercializar" incluyendo **dar en comodato**. Si prestamos los pods a los clubes, el equipo final necesita **Homologación**, con certificado de una agencia reconocida y ensayo de laboratorio. El FCC/CE de los módulos probablemente no alcanza: lo que se registra es el equipo final.
  - Para **uso propio** existe la Autorización por modelo, con una Declaración de Conformidad.
  - Antes de la tanda de 100 hay que definir el modelo de entrega y presupuestar la homologación.
- **El precio de US$ 80 es en origen.** Quedan afuera:
  - la importación a Argentina, con impuestos y régimen de courier, a revisar con un despachante;
  - los chalecos, las bases, el gateway y la base GNSS propia;
  - las vueltas de prototipo y la homologación.
- **Validación propia obligatoria.** No hay estudios publicados de GNSS de doble banda de bajo costo en deportes. El plan de prototipos compara en la cancha del club contra un Catapult puesto a la vez, y contra fotocélulas en el sprint (`pod-f3.md`).
- **Riesgos de suministro:**
  - el F10N-00B-20 tiene stock incierto (Avnet pide un mínimo de 500 unidades y 19 semanas), pero ya no es el GNSS principal;
  - el LSM6DSV320X tiene stock bajo.

  Los dos tienen respaldo definido.
- **Firmware nuevo** (`firmware/`, en C): turnos LoRa sincronizados por el PPS (o por la baliza del gateway bajo techo), resumen por segundo, cifrado AES-CCM con contador, registro en NAND, descarga por la base y DFU.
- **App:** tiene que recibir el gateway y mostrar la pantalla en vivo. Las métricas y señales del vivo son funciones nuevas del dominio, con tests, y las usan la tablet y el worker.
- El ADR va asociado a B-901: `pnpm docs:check` exige un `B-xxx` en la línea del issue, y el epic #116 no tiene uno propio.
- Este ADR queda **Propuesto** hasta que los tests de banco y de cancha confirmen el GNSS y la antena. Con esos datos se escribe un ADR que lo acepta o lo reemplaza.
- El sistema alrededor del pod (alcance M19 y primera, flota, consentimiento `location`, protocolo, seguridad, base de tiempo, log y variantes del método) está en el [ADR 0106](0106-sistema-del-pod-flota-ubicacion-protocolo-seguridad-y-datos.md).

## Registro de decisiones

Decisiones posteriores sobre el hardware del pod, en orden. Lo de arriba queda como se decidió; estas entradas lo reemplazan donde dicen.

### 2026-11-09: placa v0 solo con partes en stock

**Regla del usuario:** cada parte tiene que poder comprarse **hoy**, con 150 unidades o más en una fuente que PCBWay compra (o que consignamos) y unas 2 semanas de entrega; nada que espere un plazo de fábrica de 12 semanas o más. Estudio en [`alternativas-en-stock.md`](../hardware/cotizacion/alternativas-en-stock.md) y [`alternativas-mcu-radio.md`](../hardware/cotizacion/alternativas-mcu-radio.md) (stock y precios leídos ese día). Decisiones:

1. **MCU + BLE: u-blox BMD-340-A-R-10** (nRF52840) en lugar del Raytac MDBT50Q-P1MV2. Por qué: el Raytac no tenía 150 confirmadas (DigiKey Marketplace 37; TME sin confirmar) y el BMD-340 tiene 10.055 en DigiKey, hoja completa con FCC 2AA9B10, IC 12208A-10, CE y MIC, los 48 GPIO y USB, y casi el mismo tamaño (15,0 × 10,2 mm). Mismo SoC: el firmware solo cambia comentarios de pads (las asignaciones P0.x/P1.x quedan). Modo LV (VCC y VCCH a VREG de 3,4 V); cristal de 32,768 kHz externo como antes. Footprint dibujado desde la figura 12 de su hoja con el keep-out de 4,4 mm de la antena.
2. **LoRa: Ai-Thinker Ra-01SH** (SX1262) en lugar del Ebyte E22-900M22S. Por qué: el E22 tenía una sola fuente con 517; el Ra-01SH tiene 2.239 en LCSC y cuesta 2,12 menos. Tiene **cristal común, sin TCXO**: el error de frecuencia se controla con una puerta de banco de 10 muestras antes de las 100 y, si falla, va el **NiceRF LoRa1262-915TCXO** (respaldo documentado, no está en la placa). La antena pasa a la **Molex 2111400100** (DigiKey 5.706), fuera de la placa.
3. **IMU: ST LSM6DSV32X** (±32 g de doble canal) en lugar de la LSM6DSV320X (sin stock), pin a pin en el mismo LGA-14L. Se pierde el canal de ±320 g: el **ADXL372** (±200 g) se monta en **2 de las 5 placas de la v0** (variante de armado `pod-v0-highg`, con su propia lista para PCBWay) para medir cuánto satura ±32 g en los contactos; con esos datos se decide si va en las 100 (+15 por pod). `contacts_n` y `scrums_n` se cuentan con un umbral debajo de 32 g.
4. **Patch GNSS: Taoglas GVLB258.A** (25 × 25 × 8,12 mm, 18 g) en lugar de la GVLB208.A (20 × 20, DigiKey 271). Por qué: 895 en DigiKey, más eficiencia en L1 (70 % contra 50 %) y 4,75 menos. Footprint nuevo (pin a 2,5 mm del centro, verificado contra el DXF de Taoglas el 02/12/2026); la zona de 30 × 30 mm ya estaba pensada para 25 × 25. La carcasa tiene que apretar la cerámica (`pod-mecanica-produccion.md`).
5. **Load switches: TI TPS22919DCKR** (SC-70-6) en `U105`, `U303` y `U502` en lugar de la TPS22916C (DSBGA de 0,4 mm, stock limitado), con el **pin QOD atado a VOUT** en los tres.
6. **Pendiente: LP5907MFX-3.2/NOPB como segunda fuente del LDO de 3,2 V del GNSS.** La decisión era bajar el 10 µF del VCC del LC29H (por ejemplo a 4,7 µF) para entrar en el COUT de 0,7–10 µF de la LP5907, salvo que la guía de Quectel pidiera 10 µF o más. Lo pide: el Hardware Design del LC29H (sección 3.2.1, figura 6) indica 10 µF + 100 nF + 33 pF en VCC. Así que **no se tocó**: el riel sigue con 10 µF y el TPS7A2032P (DigiKey 3.348) es la única parte aprobada. Queda para el usuario: consultar a Quectel si acepta 4,7 µF, o aprobar la LP5907 contando la capacidad efectiva con la tensión del 10 µF en 0603. Otra segunda fuente posible a evaluar: TLV75532PDBVR (pines y COUT **no verificados**).

**Costo de las partes por placa** con estos cambios (`bom_pcbway.py`, 09/11/2026): **74,05 / 65,13 / 53,98** a 5 / 10 / 100 placas, contra 84,08 / 73,44 / 61,30 antes. Esquemático, footprints, listas, placa (zonas `BLE_ANTENA` y `PATCH_FEED`) y firmware (`pod_v0`) actualizados en el mismo cambio.

### 2026-11-14: sin acelerómetro de alto rango en la v0

**Decisión del usuario:** "sacarlo por ahora; queda para una versión 2 si notamos que el acelerómetro que tenemos satura o si encontramos un acelerómetro de 200 g más económico que nos sirva, porque por ese precio no vale la pena". Reemplaza al punto 3 del 09/11/2026 en lo que dice del ADXL372:

1. **Sale el ADXL372** (`U403`), su capacitor (`C404`) y el 0 Ω de su interrupción a INT2 de la IMU (`R403`). Esas referencias quedan retiradas (`retired` de la hoja `sensors` en `diseno.py`) para que el resto no se renumere. **No hay más variante de armado `pod-v0-highg`**: las 5 placas de la v0 salen de la misma lista para PCBWay. P0.26 (su CS) queda **libre y sin conectar**; P1.03 (su INT1) queda solo como `NAND_EN` del load switch de la NAND, sin montar.
2. **Por qué:** con el pod en la espalda los contactos llegan atenuados y la LSM6DSV32X (±32 g de doble canal, con giróscopo) alcanza ([`pod-v0-ubicacion-y-carcasa.md`](../hardware/pod-v0-ubicacion-y-carcasa.md)); a unos US$ 15 por pod en las 100, el ADXL372 cuesta más que toda la IMU. `contacts_n` y `scrums_n` se siguen contando con un umbral debajo de 32 g.
3. **Condición para una v2:** que en la v0 se vea **saturación** en el canal de ±32 g de la LSM6DSV32X (picos de los contactos en el fondo de escala, paso 14 del arranque de la placa en `pod-v0.md`), o que aparezca un acelerómetro de **±200 g o más** bastante más barato que sirva (stock, driver en Zephyr, encapsulado). El ADXL372 queda en `partes_pod_v0.csv` como opción evaluada, y su footprint y símbolo en la librería del pod.
4. **Firmware:** sin el nodo `hg_accel`, sin su CS en el SPIM1 y sin el overlay `pod_v0_highg.overlay`; el CI ya no compila esa variante. El código `adxl372` del formato del log se conserva para no mover los códigos que ya existen.

**Costo de las partes por placa**: no cambia la base (el ADXL372 no estaba montado en ella): **74,05 / 65,13 / 53,98** a 5 / 10 / 100 placas. Se dejan de comprar las 10 ADXL372 de las placas de medición (unos US$ 177).

### 2026-11-14: patch, celda y contactos de la v0

Decisiones de la sesión de mecánica ([`pod-v0-ubicacion-y-carcasa.md`](../hardware/pod-v0-ubicacion-y-carcasa.md)). Reemplazan lo de arriba donde lo dicen:

1. **Patch GNSS: queda el Taoglas GVLB258.A** (25 × 25 mm), decisión del usuario después de compararlo con el GVLB208.A (20 × 20) para bajar peso:

   | | GVLB258.A (hoja rev. I) | GVLB208.A (hoja SPE-25-8-318-B) |
   |---|---|---|
   | Peso | 17,5 g netos | 16 g |
   | Pin | a 2,5 mm del centro | a 1,2 mm del centro |
   | Eficiencia L5 / L1 | 50,94 % / 70,44 % | 49,8 % / 50,2 % |
   | Ganancia pico L5 / L1 | 3,29 / 4,30 dBi | 0,4 / 1,5 dBi |
   | Precio y stock | El de referencia; DigiKey 895 | US$ 4,75 más; DigiKey 271, 16 semanas: no cumple la regla de stock |

   El GVLB208.A ahorra solo 1,5 g a cambio de unos 3 dB de ganancia pico en las dos bandas. Para bajar peso quedan abiertas otras palancas: paredes de 1,5 mm (unos 6 g, pendiente del usuario) y el **Kyocera AVX 1005620** (25 × 25 × 4,16 mm, 9,6 g, L1 centrada en 1584 ± 2 MHz; DigiKey 56, 12 semanas), del que se compran 5 para compararlo en el banco con QGNSS. Tiene la misma base pero el pin en otro lugar (1,8 mm del centro), así que necesitaría su propio agujero en la placa. Las antenas chip de L1 y L5 solo si se reabre la decisión del patch apilado. El peso estimado del pod es de unos 74–76 g contra la meta de 50 g (`pod-mecanica-produccion.md`).
2. **Batería: celda 503048** (reemplazada el 30/11/2026 por la celda de 30 × 40 mm, ver abajo) (5 × 30 × 48 mm, unos 720 mAh, con PCM y NTC) en lugar de la de 500–600 mAh: el mismo espesor de 5 mm y unas 16–20 h en Activo con el patch (estimación, `pod-v0.md`). Capacidad y medidas de una lista genérica de modelos, a confirmar con el proveedor (UN38.3, IEC 62133).
3. **Contactos de la base por un inserto**: cinco pines de oro duro sellados en la tapa inferior, bajo el patch, unidos a la placa por resortes internos (en orden físico D+, D−, GND, DETECT y VBUS, a 3,5 mm de paso, para que el par USB y VBUS salgan hacia lados opuestos en L4). El oro duro pasa al inserto y los pads de la placa quedan en ENIG. **Base con el pod parado** en una ranura, con contactos de lámina que rozan, la ranura como llave y sin imanes en el pod; el orden de contacto (GND primero, DETECT último) se mantiene con el largo de las láminas (B-907). Reemplaza a "pads planos dorados en el pod con resortes pogo en la base, imanes polarizados" de "Conexión externa".
4. **Placa de 50 × 70 mm** con esquinas de radio 5 mm, una muesca de radio 2,7 mm en cada esquina para el tornillo de cierre y tres tornillos M2 metalizados a GND; ya están en la placa de KiCad con las zonas de antena.

### 2026-11-15: antena LoRa en la placa y sin UWB en la v0

Decisiones del usuario del 15/11/2026, después del estudio de la antena LoRa ([`pod-v0-ubicacion-y-carcasa.md`](../hardware/pod-v0-ubicacion-y-carcasa.md), secciones 5 y 9; enlace y convivencia en [`pod-v0.md`](../hardware/pod-v0.md), "Antena LoRa en la placa"). Reemplazan lo de arriba donde lo dicen:

1. **Antena LoRa: antena chip cerámica KYOCERA AVX M620720** (ISM 868/915 MHz, 6,00 × 2,00 × 1,08 mm; hoja TDS-ANT-0048 rev. 4) **en la placa** (`AE301`), al borde de abajo, en lugar de la FPC Molex 2111400100 pegada en la carcasa (punto 2 del 09/11/2026). Por qué: la FPC quedaba a unos 0,5 mm del borde de la placa y de su tierra, contra los 5 mm o más que pide Molex, y moverla obligaba a alargar la carcasa 5 mm. La M620720 tiene 37.777 en DigiKey (US$ 1,33 a 100, plazo de fábrica de 20 semanas; 15/11/2026) y un 73 % de eficiencia media en la placa de demostración de AVX (40 × 100 mm, antena en el borde largo; nuestra placa es de 50 × 70 y va en el borde corto, así que el número no se traslada: se mide). Despeje de 16,0 × 10,95 mm sin metal en ninguna capa (zona `LORA_ANTENA`, de x = 26,7 a 42,7 y de y = 59,05 a 70; la antena girada 180° respecto del dibujo de la hoja, con la alimentación a la derecha y P1 sobre la tierra ancha de la izquierda), con la alimentación de 50 Ω en L1, P1 (3,1 pF, `C314`) al final del brazo del pin 3 y P2 (4,1 pF, `C313`) en la alimentación como punto de partida de la hoja. El footprint sale de la imagen de la p.5 de la hoja: **a verificar contra el CAD de AVX (resuelto el 04/12/2026, ver abajo)** (consulta 9 de `cotizacion/consultas.md`).
2. **El U.FL de LoRa (`J302`) queda como puerto de prueba sin montar**, detrás de un selector de 0 Ω (hacia la antena chip, montado; hacia el U.FL, sin montar), para el S11 con el NanoVNA, medidas conducidas y un A/B de RSSI contra la Molex 2111400100, que pasa al kit de banco. Se mantiene el pasabajos C–L–C sin montar y se suma una adaptación en pi (`C312` sin montar, `R328` como lugar del serie y `C313`).
3. **Potencia de TX de +14 dBm por defecto**, con +22 dBm de reserva. Con la antena chip, el peor caso realista (gateway al costado, sombra del cuerpo) cierra a +14 dBm con unos 10–20 dB de margen (estimación); bajar la potencia aleja el ruido de banda ancha del PA de la L5. El control de potencia por pod desde el RSSI de la baliza y el plan de canales sin el borde de 927,9–928 MHz (29 × 32 MHz = 928,0 MHz) quedan en el issue #325.
4. **Sale el DWM3000 (UWB) de la v0**, con su keep-out `UWB_ANTENA` (la zona queda en tierra). `U701`, `R701`, `R702`, `C701`, `C702` y `TP701` quedan retirados (`retired` de la hoja `uwb` en `diseno.py`). El banco de UWB (B-911) usa un **Qorvo DWM3000EVB** cableado a puntos de prueba de la placa (UWB_CS, UWB_IRQ, UWB_RST, UWB_WAKEUP, el bus SPIM1, VREG y GND): los pines del nRF52840 no cambian y el firmware los deja descriptos para el EVB. El footprint y el símbolo del DWM3000 quedan en la librería del pod, como el ADXL372.
5. **Ubicación** (revisada el mismo día): el Ra-01SH sube al lugar del DWM3000 (centro (40,2; 45,5), girado 180° con el pad 1 abajo a la derecha, hacia la alimentación), la cadena RF y el U.FL de prueba van debajo y a la derecha, la IMU pasa a (28,5; 36,5) y el tornillo de la placa `H305` a (24; 66), 1 mm a la izquierda, para que el despeje no lo toque. El Hall pasa a (46; 42), en la cara de abajo y fuera de la celda (cambia el lugar del imán del chaleco). La carcasa no lleva FPC ni se alarga; su poste de `H305` se corre con el tornillo.

**Costo de las partes por placa** (`bom_pcbway.py`, 15/11/2026): **77,01 / 67,27 / 55,61** a 5 / 10 / 100 placas, contra 74,05 / 65,13 / 53,98 antes (la antena chip y sus dos capacitores se sueldan; la Molex sale de cada pod y queda en el kit de banco; el ESD de USB pasa a la TPD2E2U06DRLR, sin pin de VBUS, y sale la tapa blindada: [`pod-v0-ubicacion-y-carcasa.md`](../hardware/pod-v0-ubicacion-y-carcasa.md), sección 9).

### 2026-11-22: L3 en GND solo debajo de la alimentación del patch y del par USB

Decisión del usuario del 22/11/2026 ("probemos con la opción 1"), después de dos corridas de Quilter que no cerraron la placa ([`pod-v0-ubicacion-y-carcasa.md`](../hardware/pod-v0-ubicacion-y-carcasa.md), sección 9, "Ruteo"):

1. **La zona `L3_GND` pasa de todo el tercio de arriba (y < 33) a dos franjas**: la de la **alimentación del patch** (x de 22 a 28, y de 16 a 33: el despeje del pin, la CPWG de L4 con su cerco de vías y la vía de RF) y la del **par USB** (`DOCK_D_*` desde los resortes, x de 17 a 22,5 e y de 6 a 18, y `USB_D_*` por x de 14,5 a 17 hasta y = 33). En las franjas, L3 sigue siendo GND macizo (la regla "L3_GND: L3 solo GND debajo de L4" no cambia); en el resto del tercio de arriba L3 queda con el plano de GND, que las señales pueden cortar.
2. **Por qué:** con L2 entero en GND, L3 en GND en el tercio de arriba y la zona del patch sin señales en L1, quedaban unas 2,3 capas útiles con un 73 % de ocupación. Las dos corridas de Quilter quedaron en 94–95 %, y la segunda llegó ahí solo pasando 71 pistas por L3 dentro de la zona (3 de ellas, como `GNSS_PPS` en y = 22,7, debajo de la alimentación del patch).
3. **Efecto en el GNSS (estimación, no medida):** el patch irradia hacia arriba y su plano es L1 + L2; L2 sigue entero, así que lo que pase por L3 no lo ve. Lo que depende de L3 es la alimentación del patch por L4, que lleva la señal antes del LNA (unos −130 dBm): por eso su franja no se negocia. El par USB (12 Mbit/s) y lo demás de L4 arriba (VBUS, el eFuse, señales lentas) se refieren a L2 donde L3 no es GND. Se espera una diferencia no medible en el C/N₀; se verifica en el banco con el C/N₀ del LC29H contra un receptor de referencia.
4. **Alternativa descartada por ahora: 6 capas.** Cierra sin concesiones, pero sube el costo por placa y cambia el apilado y las impedancias de la RF y del USB. Queda si con las franjas la placa tampoco cierra.

### 2026-11-23: 6 capas

Decisión del usuario del 23/11/2026 ("Si no hay manera en 4 layers y ya deberíamos hacerla en 6, hagamos el ruteo en 6 [...] dejemos todo lo más óptimo que podamos bajando riesgos de que funcione mal la placa"), después de una tercera corrida de Quilter y del router propio con las franjas del 22/11/2026 ([`pod-v0-ubicacion-y-carcasa.md`](../hardware/pod-v0-ubicacion-y-carcasa.md), sección 9, "Ruteo"). Da vuelta la alternativa 4 de arriba (6 capas, "descartada por ahora"):

1. **Por qué:** con las franjas, la placa tampoco cerró en 4 capas. Quilter, en su corrida 3 (con el cobre interno preservado), llegó al 92 % según su cuenta, con 36 redes incompletas; con nuestras reglas, rellenado, quedaban 66 conexiones sin rutear y 187 violaciones (127 de separación: no lee las clases GNSS_SENSITIVE, POWER_DOCK ni RF_50). El híbrido (sus pistas sobre la placa del repositorio, sin lo que viola las reglas, más `rutear.py resto` y `podar`) dejó 110 conexiones sin rutear con el DRC limpio, contra 147 en `main`: el cuello sigue alrededor del BMD-340 y del LC29H. Lo que cueste de más no cambia que haga falta.
2. **Apilado de 6 capas de 1,6 mm** (no verificado contra PCBWay): L1 señales y RF / prepreg 7628 de 0,2 mm, εr 4,4 / **L2 GND** en toda la placa / núcleo de 0,3 mm, εr 4,6 / L3 señales, con relleno de GND / prepreg de 0,46 mm / **L4 alimentación** (plano de VREG; señales lentas solo como último recurso) / núcleo de 0,3 mm / **L5 GND** en toda la placa / prepreg de 0,2 mm / L6 señales, la alimentación del patch, el par USB y VBUS. Cobre de 35 µm afuera y 17,5 µm adentro.
3. **Por qué este apilado, para bajar el riesgo:** L1 y L6 quedan a 0,2 mm de su plano de GND, así que la CPWG de RF_50 (0,33/0,20 mm, 52,3 Ω sin máscara) y el par USB (0,25/0,15 mm, 88,9 Ω) **no cambian de geometría** ni de reglas. Cada capa de señales tiene un plano de GND al lado (L3 a 0,3 mm de L2). La alimentación del patch (la señal antes del LNA) y el par USB, en L6, tienen debajo el plano macizo de L5 en todo su largo: salen las franjas `L3_GND` del 22/11/2026, su regla y las vías al costado del par, y entra la regla "L5 solo GND". L4 es un plano de VREG pegado a L5 (la capacitancia entre los dos ayuda al desacople) y cada pad de VREG baja a él con una vía. El despeje del pin del patch (Ø3,0 mm) y los keep-outs de las antenas (BLE, GNSS, LoRa) cubren las seis capas.
4. **Ruteo:** `rutear.py seis-capas` pasa la placa del 22/11/2026 a 6 capas (apilado, zonas y keep-outs en las seis capas; saca pistas, vías y planos) y el ruteo se rehace en 6 capas, con `criticas` otra vez (lo que iba por la cara de abajo, L4, ahora va por L6). Se cerró el 26/11/2026, con VREG por pistas y L4 de señales; el procedimiento está en la entrada de abajo y en [`hardware/README.md`](../../hardware/README.md), "Ruteo".
5. **Costo, peso y fabricación (estimación, no verificado):** la placa de 6 capas sale más cara por unidad que la de 4 (el rango, en [`cotizacion/costos.md`](../hardware/cotizacion/costos.md)). En cambio, JLCPCB no cobra las vías en el pad rellenas y tapadas desde 6 capas, y el pod las necesita en todas sus vías. El espesor sigue en 1,6 mm. Se suman unos 0,5 g de cobre por los dos planos internos de más. A PCBWay se le pide su apilado de 6 capas con impedancia controlada ([`cotizacion/pedido-pcbway.md`](../hardware/cotizacion/pedido-pcbway.md)).

### 2026-11-26: ruteo de 6 capas cerrado, VREG por pistas y L4 de señales

Decisión tomada al rutear (B-909), con el resultado medido con el DRC del CI:

1. **La placa quedó ruteada entera**: 0 conexiones sin rutear, 0 violaciones y 0 diferencias con el esquemático. Desde ahora el CI corre el DRC con `--fallar-sin-rutear`. El procedimiento está en [`hardware/README.md`](../../hardware/README.md), "Ruteo", y el detalle en [`pod-v0-ubicacion-y-carcasa.md`](../hardware/pod-v0-ubicacion-y-carcasa.md), sección 9.
2. **L4 deja de ser un plano de VREG.** Ahora lleva señales con relleno de GND, igual que L3, y VREG va por pistas de 0,25 mm (clase POWER). Reemplaza a los puntos 2 y 3 de la entrada del 23/11/2026 en lo que toca a L4 (plano de VREG y una vía de cada pad de VREG a él).
   - **Por qué:** las señales que tenían que cruzar L4 cortaban el plano en pedazos, y muchos pads de VREG quedaban sin llegar a él.
   - **La isla de VREG en L4 también se probó**, solo debajo de las cargas (`rutear.py isla`), y quedó peor que sin ella: a la misma vuelta del router, 84 redes compartían cobre, contra 61 sin la isla.
   - **Qué cambia:** L4 queda entre el relleno de GND de L3 y el plano macizo de L5, así que las señales de L4 también tienen un plano de GND al lado.
   - **Qué se pierde:** la capacitancia entre los planos de VREG y GND. El desacople queda en los capacitores de cada pad.
   - **Caída en las pistas de VREG (estimación, no medida):** unos 0,12 Ω en 30 mm de pista interna de 0,25 mm y 17,5 µm, unos 18 mV a 150 mA. Se verifica en el banco con el ripple y la caída de VREG en las cargas, con el LoRa transmitiendo.
3. **Cambios de ubicación para cerrar** (cada uno anotado en `hardware/tools/datos/ubicacion_pod_v0.csv` y en `MOVES` de `rutear.py`):
   - **Columna de resistencias de los LED a 1,2 mm de paso** (era 1,1 mm). Con 1,1 mm, entre los pads quedaban 0,46 mm y no pasaba ni una pista.
   - **Pull-down de CFG1 del buck-boost (`R105`) al oeste, vertical.** La columna de resistencias de configuración estaba en la cara de abajo, justo debajo del único lugar libre de L1 junto a los pines CFG del TPS63900, y no dejaba lugar para las vías de CFG2 y CFG3. Ahora esas vías van en la fila que dejó `R105`.
   - **Sin el conector de QGNSS (`J201`), sus puentes (`JP201`, `JP202`) ni los 0 Ω de los traductores (`R203` a `R205`)**, desde el 25/11/2026. Llenaban la esquina de arriba a la izquierda. QGNSS habla con el LC29H a través del nRF, que hace de puente USB-UART en el firmware.
4. **El sensado de la celda del MAX17048 (Kelvin desde el pad de `J101`) pasa por el borde de abajo, en y = 69,55**, a 0,325 mm del borde (el mínimo es 0,3 mm). Antes pasaba en y = 69,2, y el pin de GND de `J101` quedaba encerrado entre BAT y el sensado, sin lugar para su vía.


### 2026-11-28: sin vías en los pads

Pedido del usuario del 27/11/2026 ("arrancá el re-ruteo sin vías en pads como alternativa"), después de ver que el relleno de resina con tapa (POFV, "via in pad" en PCBWay) era lo que más pesaba en la placa: con la misma cotización en línea de PCBWay, 6 capas, ENIG e impedancia, la placa desnuda sale **US$ 596,69 con POFV y 234,25 sin él para 10, y 854,28 contra 317,89 para 100** ([`cotizacion/costos.md`](../hardware/cotizacion/costos.md), sección 2).

1. **Ninguna vía en un pad SMD**: el agujero de cada vía queda a 0,15 mm o más del cobre de todo pad SMD, de cualquier red. Las vías siguen tapadas con máscara en las dos caras, sin relleno. Reemplaza al punto 5 de la entrada del 23/11/2026 en lo que dice de las vías en el pad.
   - **Lo controlan las herramientas:** las vías que busca `rutear.py` (`Free.fits`, `VIA_PAD_GAP`) y las del router ya no caen así. Las que `criticas` pone en coordenadas fijas no pasan por ese control, y para todas `fabricacion.py` corta el paquete si encuentra una (`vias_in_pads`).
   - **Las vías térmicas del pad expuesto del TPS63900** (`U103`, cuatro PTH de 0,2 mm del footprint) no son vías de la placa: quedan abiertas, como en la referencia de TI, y se le pregunta a PCBWay si las quiere tapadas ([`pedido-pcbway.md`](../hardware/cotizacion/pedido-pcbway.md)).
2. **El escape del BMD-340 cambia**: cada pad que no es de las dos filas de arriba sale con una pista corta de 0,12 mm por L1 a una vía al lado. Las cuatro columnas de adentro del lado este van a columnas fijas de vías (`EAST_BLOCK` de `rutear.py`), y los demás pads a la vía más cercana que entra, con reintentos y una reparación local si una vía le quita el lugar a otra. El resto de los cambios:
   - VBUS y USB_D_N con otras vías;
   - VREG entre las vías, a y = 54,55;
   - XL2 al cristal solo por L1;
   - el escape de GNSS_SENSITIVE con 0,15 mm adentro del courtyard del módulo, como dice la regla del `.kicad_dru`.
3. **Ubicación** (cada cambio en la tabla de ubicación y en `MOVES`):
   - `C302` y `C301` (desacople del BMD-340) 0,75 y 0,4 mm al este, al otro lado de las columnas de vías;
   - `R214`, `R215` y `C403` 0,18, 0,12 y 0,1 mm al este, porque la vía del control 2 del LNA quedaba a 0,02 mm del pad de `R214`.
4. **Por script y bloqueado** (`pads_encerrados`, para que los pads de GND no queden en una isla):
   - `BAT_NTC` sale derecho al sur de la bola D1 del BQ25180, como en la placa anterior, y deja libre la salida del relleno de GND de D2 y de `C103`;
   - el pad de GND del eFuse (`U602`) y el de `R606` tienen su propia vía entre los dos, que antes tocaba el pad de `R606`.
5. **Resultado, medido con el DRC del CI**: 0 conexiones sin rutear, 0 violaciones, 0 diferencias con el esquemático y 0 vías en pads. La placa tiene 611 vías (621 la anterior) y 4,98 m de pistas (4,68 m). Quedan 108 de 2.911 segmentos fuera de 45° (91 de 2.948 en la anterior), todos en L1 y L6, sobre todo pistas por script. Cómo se ruteó: [`hardware/README.md`](../../hardware/README.md), "Ruteo".
6. **Qué se pierde y qué falta verificar:**
   - **Las pistas de escape de 0,12 mm** entre cada pad y su vía son 35. Miden de 0,55 a 2,55 mm, con una mediana de 0,75 mm. La más larga es la de LED_R; GNSS_TX, GNSS_RX y otras tres miden 2,4 mm hasta su columna de vías.
   - **Alimentación:** VREG del pad 65 y VBUS del pad 66 salen con 0,2 mm. Solo VREG del pad 17 sale con una de 0,12 mm, de 0,55 mm de largo: con los 15 mA que toma el módulo como máximo, la caída es despreciable.
   - **El mínimo de pista de 0,12 mm y el puente de máscara entre vía y pad** quedan para confirmar con PCBWay.
   - **El pedido W237290AS5P2** se hizo con los archivos de antes, con POFV. Cambiarlo por esta placa lo decide el usuario.

### 2026-11-28: LED de estado en la cara del tackle

Decisión del usuario del 28/11/2026, al pensar la base de carga (B-907): el LED se usa sobre todo con el pod en la base y en la mano; en la cancha no hace falta verlo ("una vez que está puesto, si lo querés ver tenés que sacarlo"). Reemplaza al "LED RGB de estado con guía de luz en el borde de la nuca" de "Decisión" en lo que toca al lugar.

1. **Por qué:** los pines del inserto están cerca de la nuca, así que el pod entra en la ranura de la base con la nuca para abajo, y la ranura tapa unos 15–18 mm desde esa punta. El LED de la esquina de la nuca, con su ranura en esa pared, quedaba dentro, sin verse mientras carga o descarga.
2. **Un solo LED, en la cara del tackle:** el `LED302`, que ya estaba en el esquemático sin montar, en (6; 28,5). Está en la franja izquierda, entre los transistores de los LED y el LC29H, fuera de la zona del patch, y en la base queda unos 15 mm sobre el borde de la ranura, mirando al frente. Va con sus resistencias (`R313` a `R315`). El `LED301` de la nuca y sus resistencias quedan sin montar, como respaldo si la ventana en la cara del tackle no funciona. Los dos LED comparten los transistores, así que el firmware no cambia.
3. **Carcasa:** sale la ranura de la pared de la nuca y entra una ventana de 3 mm en la tapa superior, con una guía de luz recta y la cara hundida 0,3 mm para que no reciba los golpes. Es una abertura menos en la pared y la guía es más simple.
4. **Descartado:**
   - **Mover los pines al extremo de abajo** (para que el pod entre con la nuca para arriba). No entran sin mover el conector de la batería, el cargador y un tornillo. Quedarían pines y láminas de metal junto al despeje de la antena LoRa, en la punta más fina y con más sudor. Además pedía otro ruteo completo.
   - **Un LED por lugar en la base:** sigue siendo posible, pero no hace falta para ver el estado de cada pod.

### 2026-11-30: celda de 30 × 40 mm, hueco de 6 mm y NTC en la placa

Decisión del usuario del 30/11/2026, después de la revisión previa a producir (Codex y Fable). Reemplaza a la celda 503048 de la sesión de mecánica (punto 2) y a la "LiPo de 500–600 mAh con NTC" de la sección "Batería".

1. **Por qué:** la 503048 llegaba hasta y = 62. Pisaba unos 3 mm del despeje de la antena LoRa (desde y = 59,05) y chocaba con la ficha de `J101` enchufada (de y = 60 a 63,8) en el modelo de la carcasa.
2. **Celda de 30 × 40 mm**, de x = 12 a 42 y de y = 14 a 54. Queda 5 mm antes del despeje de la LoRa y de la ficha de `J101`.
   - Preferida: **603040**, de 6 × 30 × 40 mm y unos 800 mAh.
   - También entran la 503040 (unos 600 mAh) y la 423040 (unos 480 mAh), con 1 mm más de espuma.
   - Capacidades de listas genéricas, **no verificadas** con un proveedor.
3. **Hueco de 6 mm:** el piso interno de la carcasa baja de z = −7 a −8 (1 mm de despeje, celda de 6,2 mm como máximo y 0,8 mm de espuma). El pod suma 1 mm: queda en unos 20–22 mm.
4. **NTC en la placa, en todos los pods:** `R101` pasa a ser un NTC de 10 kΩ B 3380 montado (Murata NCP15XH103F03RC) entre TS y GND. Queda en la cara de abajo, en (44; 52), al costado del hueco de la celda.
   - **Una sola regla: el NTC va siempre en la placa y el pin 3 de `J101` nunca se cablea.** La celda es de 2 cables (BAT y GND). Si un proveedor solo tiene celdas de 3 cables, el cable del NTC queda fuera de la ficha.
   - **Por qué no se mezcla** (hoja SLUSE99C, secciones 7.5 y 8.3.13; TS se polariza con 38 µA):
     - Con dos NTC en paralelo, el cargador lee unos 5 kΩ a 25 °C (0,19 V) y **carga igual**. El corte por calor baja a unos 38 °C reales y el de frío a unos −13 °C: se pierde la protección contra el frío.
     - Con TS abierto, el pin queda en unos 2,8 V. Con los valores típicos (V_TS_ENZ de 2,1 V) **el cargador desactiva el control de temperatura y carga sin ventana**. Solo marca `TS_OPEN_STAT`.
   - **Lo que lo cubre:**
     - El firmware lee `TS_OPEN_STAT` (STAT0) y, si está en 1, pone `CHARGE_DISABLE`.
     - Lleva el umbral de frío (`TS_COLD`) a la opción de 5 °C.
     - La prueba de fin de línea mide unos 10 kΩ entre TS y GND con la celda enchufada, y no 5 kΩ ni circuito abierto.
   - **Qué mide:** el NTC de la placa mide el aire del hueco, no la celda.
     - Del lado caliente, durante la carga lee algo más caliente que la celda y corta antes.
     - Del lado frío no: un pod que llega de una cancha fría a una base en interiores calienta antes la placa y el aire que la celda, y podría empezar a cargar con la celda todavía bajo el límite. Por eso el umbral de frío de 5 °C. Como opción, el firmware puede esperar un rato antes de cargar si la última temperatura de la IMU o del barómetro fue menor que unos 10 °C.
5. **Compra:**
   - Prototipos: celdas de 2 cables de stock local, con el conector cambiado a mano por el JST GH.
   - Serie: celda de un fabricante con UN38.3, IEC 62133 y MSDS, de 2 cables (o de 3 con el cable del NTC fuera de la ficha), comprada directo o a un importador local (pedido de cotización en [`cotizacion/consultas.md`](../hardware/cotizacion/consultas.md)).
6. **Descartado:**
   - **503045:** encaja justo, pero no se consigue en Argentina.
   - **503048 con `J101` movido:** pedía otro ruteo y la celda seguía pisando el despeje de la LoRa.
   - **Resistencia fija de 10 kΩ en TS en los pods que se usan:** el cargador quedaría sin ventana de temperatura. Queda solo para el banco sin celda, y ya no hace falta porque el NTC de la placa da 10 kΩ a 25 °C.

### 2026-12-02: footprint del patch contra el DXF de Taoglas y apoyos en la tapa

Con el DXF y el STEP del GVLB258.A (v1.0, bajados de la página de Taoglas; no se commitean porque su licencia no se conoce).

1. **El footprint coincide con el DXF:** pin a 2,5 mm del centro, agujero de Ø1,0, pads de Ø1,2 (Ø1,3 en la placa, por el anillo mínimo de PCBWay) y Ø2,2, despejes de Ø3,0 y Ø3,5. El cobre no cambia; solo los textos del footprint.
2. **Lo nuevo del STEP:** la base de 25 × 25 mide 4,0 mm de alto y el elemento de 18 × 18 (4,12 mm) está **corrido 1,5 mm hacia el pin**. El escalón mide 5 mm al norte, 2 mm al sur (lado del pin) y 3,5 mm a los costados. El pin mide 2,4 mm debajo de la cerámica, como dice la hoja.
3. **Apoyos en la tapa superior:** tres bloques que bajan del techo hasta 0,4 mm sobre el escalón (z = 6,0), a 1 mm del elemento de arriba. Uno al norte (x = 22 a 28, y = 5 a 8,5) y dos a los costados (x = 13 a 15 y 35 a 37, y = 18 a 24), corridos hacia el sur para que el centro de masa del patch quede dentro del triángulo; el escalón del sur es muy angosto para un apoyo. Frenan el patch, no lo aprietan.
4. **El juego es nominal:** el STEP no trae el adhesivo de la base (detalle A de la hoja, sin espesor) y la hoja no da la tolerancia del alto de la base. El juego real se mide con la primera impresión y partes reales; si queda grande, se suma una almohadilla blanda. El efecto sobre la sintonía se mide con el NanoVNA con la carcasa puesta.

### 2026-12-03: SWDCLK sin resistencia serie

La lista de ubicación pedía una resistencia de 22–33 Ω en SWDCLK del lado del BMD-340. No se suma. Nordic indica que el nRF52840 no necesita resistencias externas en SWD (pull-up interno en SWDIO, pull-down interno en SWDCLK). Además, una resistencia en el extremo receptor casi no amortigua el flanco, porque lo genera el programador del otro lado del cable; la pista mide 70 mm sobre planos de tierra. Si el banco muestra doble flanco en el reloj, se resuelve sin tocar la placa con una resistencia de 22–47 Ω en el adaptador del Tag-Connect, del lado del programador (bajar la velocidad no lo arregla). Si fallan las lecturas de SWDIO, se baja la velocidad de SWD. El cobre no cambia.

### 2026-12-04: antena LoRa contra el DXF de AVX

AVX publica el DXF y los Gerbers de su placa de evaluación M620720-01. El footprint de la M620720, dibujado el 15/11/2026 desde la imagen de la hoja, coincide a 0,1 mm o menos en pads, P1, P2 y despeje. Cambian dos cosas del cobre:

1. **Brazo del pin 3 de 0,8 mm** (era de 0,7), ensanchado hacia adentro para que el cobre siga a 0,3 mm del borde.
2. **Alimentación dentro del despeje como la de AVX**: 1,1 mm de ancho, alineada con el pin 1 y a 1,0 mm del GND del borde del despeje, con el pad de P2 al costado. Antes era la CPWG de 0,33 mm a 0,2 mm de ese GND, leída mal de la imagen. Fuera del despeje sigue la CPWG de 50 Ω; una regla del DRC deja el ancho de 1,1 mm solo dentro de `LORA_ANTENA`.

Los valores de P1, P2 y el pi siguen saliendo del S11 medido en nuestra placa. La consulta 9 a AVX ya no pide el CAD: queda la revisión de la ubicación en el borde corto. Los archivos de AVX no se commitean (licencia no clara).

### 2026-12-04: auditoría del esquemático antes de fabricar

Se revisaron, pin por pin, el esquemático y la red de pads de la placa contra las hojas vigentes de cada parte. Se hizo por subsistema y con una segunda opinión independiente de cada uno. No apareció ningún error que obligue a rehacer la placa: pines, footprints sin espejar, rieles y resistencias de configuración coinciden con las hojas (detalle en [`pod-v0.md`](../hardware/pod-v0.md), "Auditoría del esquemático antes de fabricar").

Lo que se decidió con la auditoría, sin tocar el cobre:
1. Cambios de valor:
   - `/INT` del BQ25180 con 10 kΩ.
   - 47 µF montado en VCC_LORA.
   - Atenuador de rescate de la Taoglas de unos 12,5 dB, 82/100/82 Ω (antes 6 dB).
2. La base entrega 4,75–4,85 V con arranque suave y reintento. El OVLO del eFuse solo vuelve a habilitar abajo de unos 4,97 V, y con una fuente de 5 V un pico al enchufar deja el pod sin cargar. Ningún divisor lo arregla sin pasar los 5,8 V del VBUS del nRF.
3. Notas de armado para PCBWay:
   - orientación de la M620720 (marca y pin 1, consulta 9 a AVX);
   - rotación del LED RGB;
   - polaridad de D601.
4. Obligaciones nuevas del firmware: watchdog de I2C y pulsación larga del BQ25180, pass-through prohibido, arranque completo del GNSS en cada reset, RXEN y DIO2 del Ra-01SH, pines del LoRa desconectados antes de cortar su riel, I2C de la IMU apagado y erratas 195 y 198 del SPIM3.

Se descartaron:
- **Control de V_BCKP desde el nRF** con un FET nuevo: el reset por hardware del BQ25180 ya corta V_BCKP.
- **Mover el Hall fuera del pin NFC:** la fuga es de 10 µA como máximo y se mide en el banco.
- **Rehacer el footprint del cristal** con el patrón de Micro Crystal: el genérico suelda, y se revisa en el primer armado.

Ninguno justificaba volver a rutear una placa terminada.

### 2026-12-04: TVS bidireccional en VBUS

`D601` pasa de la SMF12A unidireccional a la **SMF12CA bidireccional** (Littelfuse, mismo SOD-123FL y mismos pads; LCSC C1851360). Con VBUS invertido en los pads, la unidireccional conducía en directa y se llevaba la corriente de la base. La bidireccional no conduce hasta los 13,3 V de ruptura, y detrás el TPS259470A bloquea hasta −15 V en la entrada (SLVSFC9C, sección 7.3.1). Cuesta unos US$ 0,05 más por placa.

La protección de la celda invertida (un PMOS AO3401A en serie con BAT) queda afuera de este cambio: alrededor de J101 no hay lugar sin volver a rutear señales de las capas externas e internas.

### 2026-12-04: PMOS contra la celda invertida

Se agrega el **AO3401A** (`Q102`) en serie con la celda: drenador al pad 1 de `J101`, fuente a BAT y gate a GND. Si la ficha de la celda viene cruzada, el BQ25180, el MAX17048 y el LDO de V_BCKP (−0,3 V de máximo) ya no se queman. Cuesta unos US$ 0,06 por placa y unos 30 mV a 350 mA.

Alrededor de `J101` no había lugar sin mover señales. El PMOS va en la cara de abajo, sobre la bajada de BAT hacia el medidor. El pad 1 del conector ahora sale solo por el borde hasta el drenador, y la fuente alimenta la vía del cargador y la rama del medidor.

Para hacerle lugar se movieron el fiducial `FID306` y una vía de HALL_INT, y se sacaron las dos vías de GND de `R106` y `R107` (quedan en el relleno de L6). El DRC con paridad da 0/0/0 y la carcasa no choca. Esto reemplaza la nota de la entrada anterior, que lo dejaba afuera.

Límites, que no se venden de más:
- Con la celda invertida y el pod en la base, ningún integrado ve tensión negativa, pero la precarga del BQ25180 circula por la celda.
- El pin del NTC (`BAT_NTC`) no queda protegido.

El chequeo de polaridad por lote sigue siendo obligatorio (detalle en [`pod-v0.md`](../hardware/pod-v0.md)). En la revisión, el PMOS pasó a (19,05; 67,5), girado 270°. Así, la vía de BAT del cargador no queda dentro del pad de la fuente (el paquete de fabricación no admite vías a menos de 0,15 mm de un pad SMD), y el PMOS no pisa el poste del tornillo de abajo. El cargador toma BAT por una vía nueva al este de la fuente.
