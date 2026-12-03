# Carcasa de prueba del pod v0

Carcasa de dos tapas y una guía de luz para la placa de 50 × 70 mm. Tiene forma de cuña: gruesa en la nuca, donde va el patch GNSS, y más fina hacia abajo. Sirve para mostrar el producto y probar el encastre y la mecánica. No es estanca: el cierre con tornillos no lleva junta todavía.

## Archivos

- `generar_carcasa.py`: genera los STL. Sin opciones saca la variante para nylon sinterizado (MJF o SLS) o resina; con `--fdm`, la de impresora de filamento. Los parámetros están al principio. Necesita numpy y scikit-image.
- `verificar_carcasa.py`: revisa que las tapas no se pisen y que nada choque con los componentes, mide la pared mínima y dibuja los cortes y las vistas. Su tabla `comp` guarda la ubicación propuesta de cada componente.
- `visor/`: `armar_visor.py` arma `visor.html`, un visor 3D sin dependencias que muestra la carcasa en nylon.
- `pod-v0-carcasa-vistas.png`, `pod-v0-carcasa-cortes.png` y `pod-v0-guia-de-luz.png`: vistas y cortes con los componentes superpuestos.
- Los STL y `visor.html` no se guardan en el repositorio: se regeneran con los scripts.

```sh
python3 generar_carcasa.py            # nylon sinterizado o resina
python3 generar_carcasa.py --fdm      # impresora de filamento
python3 generar_carcasa.py --fdm --volcar /tmp/campos.npz
POD_FDM=1 python3 verificar_carcasa.py /tmp/campos.npz /tmp/salida
python3 visor/armar_visor.py
```

La explicación de cada decisión está en [`docs/hardware/pod-v0-ubicacion-y-carcasa.md`](../../../docs/hardware/pod-v0-ubicacion-y-carcasa.md).

Cada variante trae tres piezas:

- Tapa inferior: cara contra el cuerpo. Lleva los tres postes de la placa, los cuatro tetones de cierre, el bloque de contactos y las guías de la celda.
- Tapa superior: lado del tackle. Lleva las guías del patch, la cámara del barómetro, la ventana del LED (Ø3 mm, sobre el `LED302`), las marcas en V y el rebaje del logo.
- Guía de luz: una columna recta con un collar, en material transparente, del LED a la ventana.

## Medidas

- Exterior: 55 × 75 mm. Espesor de 22,1 mm en la nuca y 17,6 mm en el extremo de abajo (1 mm más desde el 30/11/2026, por el hueco de 6 mm de la celda).
- Esquinas de radio 7,5 mm y bordes redondeados.
- Pared mínima de 1,8 mm.
- Hueco de la celda de 30 × 40 mm y 6 mm (de x = 12 a 42 y de y = 14 a 54): entra la 603040, o una 503040 o 423040 con 1 mm más de espuma.
- Las dos tapas suman unos 24,0 cm³: unos 25 g en PA12, unos 31 g en PETG y unos 26 g en ASA (estimado con relleno al 100 %).

## Imprimir en una impresora de filamento (FlashForge Adventurer 5M Pro)

- Material de las tapas: ASA para un acabado mate y resistente al calor, o PETG si se busca lo más fácil. PLA solo para una primera prueba de encastre.
- No usar filamentos con fibra de carbono (PLA-CF, PETG-CF): la fibra conduce y afecta a las antenas.
- El nylon no figura en la lista oficial de la impresora. Por temperatura (280 °C de boquilla) admite nylon sin carga que imprima a 270 °C o menos, con el filamento seco y adhesivo en la cama; va por cuenta de quien imprime. El nylon sinterizado queda para un servicio de impresión.
- Tapa inferior: tal como viene, con la cara del cuerpo sobre la cama. No necesita soportes: el borde de apoyo va en chaflán.
- Tapa superior: tal como viene, con la boca hacia abajo, para que la cara visible salga limpia. Necesita soportes solo por dentro; conviene usar soportes de árbol.
- Capa de 0,12 a 0,16 mm en la tapa superior, para que la pendiente no quede escalonada. 4 perímetros y relleno del 40 % o más.
- Guía de luz: PETG transparente, relleno al 100 %, capa de 0,12 mm, con borde de adherencia. Viene parada con la cara de la ventana sobre la cama, para que salga lisa; el collar queda en voladizo a 1,5 mm de la cama y necesita un soporte chico debajo (no hay orientación sin soportes).

## Diferencias de la variante de filamento

- Más juego en la unión entre tapas (0,25 mm) y en la guía de luz (0,2 mm).
- Sin cordón de encastre a presión: con filamento no sale fiable y los cuatro tornillos ya cierran.
- Agujeros más grandes, porque impresos quedan más chicos: 2,5 mm (paso), 1,8 mm (piloto), 1,7 mm (pines) y 1,8 mm (ventilación).
- Borde de la cara del cuerpo en chaflán a 45°, en lugar de redondeado.

## Cambios que le pide a la placa

- Esquinas del contorno con radio 5 mm.
- Una muesca cóncava de radio 2,7 mm en cada esquina, centrada a 2,6 mm de cada borde, para el tetón del tornillo de cierre.
- Tornillos de la placa de arriba corridos a (6; 8) y (44; 8). El de abajo pasó de (25; 66) a (24; 66) el 15/11/2026, por el despeje de la antena LoRa: su poste se corrió con él.
- Antena LoRa en la placa desde el 15/11/2026 (antena chip KYOCERA AVX M620720 en el borde de abajo, con su despeje de x = 26,7 a 42,7 y de y = 59,05 a 70, girada 180° respecto de la hoja): la carcasa no lleva FPC ni se alarga.
- Ra-01SH subido al lugar del DWM3000, que salió de la placa: queda de x = 31 a 49,4 (con los pads) y de y = 37 a 54, girado 180°. El U.FL de LoRa queda como puerto de prueba sin montar en (46,8; 62,3), abajo a la derecha. La IMU pasa a (28,5; 36,5).
- Sensor Hall en (46; 42), en la cara de abajo y fuera de la celda: el imán del chaleco cambia de lugar.
- LED de estado en la cara del tackle desde el 28/11/2026: el `LED302` en (6; 28,5), bajo la ventana de la tapa superior. Sale la ranura de la pared de la nuca.

## Sistema de coordenadas de los STL

Los campos se calculan en el sistema de la placa, que es de mano izquierda (el de KiCad: visto desde el patch, x a la derecha e y hacia abajo). Al escribir los STL y el visor se espeja y, así la pieza es la del pod real. Hasta el 28/11/2026 los STL salían espejados (el poste del tornillo de abajo en x = 26, las guías de la celda corridas 4 mm y la cámara del barómetro del otro lado); no se había impreso ninguno.

## Armado

1. Colocar con calor los 3 insertos de bronce en los postes de la tapa inferior.
2. Pegar los 5 pines de contacto en el bloque de la tapa inferior, con la punta al ras de la cara de arriba del bloque.
3. Pegar la guía de luz en la tapa superior, metiéndola desde adentro hasta que el collar apoye en la tapa (la cara queda 0,3 mm hundida en la ventana).
4. Pegar la membrana en el rebaje de la ventilación y la espuma en el borde de la cámara del barómetro.
5. Apoyar la celda con su espuma en la tapa inferior y enchufarla a la placa. La espuma es de 0,8 mm con la 603040 y de 1,8 mm con una celda de 5 mm (503040) o de 4,2 mm (423040, unos 2,6 mm).
6. Atornillar la placa a los postes con los 3 tornillos M2 × 5.
7. Cerrar con los 4 tornillos M2 × 12 desde la cara del cuerpo. Roscan 4 mm en la tapa superior.

## Herrajes

- 3 tornillos M2 × 5 y 3 insertos de bronce M2 para agujero de 3,2 mm, para la placa.
- 4 tornillos M2 × 12 autorroscantes para plástico, de cabeza botón, para el cierre.
- 5 pines de contacto con vástago de 1,5 mm y cabeza de 2,5 mm, a 3,5 mm de paso: la cabeza de 0,6 mm (la profundidad de su alojamiento) y un vástago de 6,4 mm debajo de la cabeza, del asiento (z = −8,9) a la cara de arriba del bloque (z = −2,5). Era de 5,4 mm hasta el hueco de 6 mm de la celda (30/11/2026). Punta plana o con un chaflán chico.
- 5 pogo pins en la placa (Same Sky CPG-03-SMT-TR, `J601` a `J605`): 2,5 mm de alto de trabajo, la mitad de su carrera (25–65 gf). La punta de cada pin tiene que quedar al ras de la cara de arriba del bloque, a 2,5 mm de la placa, con **+0,3 / −0,2 mm**: a 2,2 mm el pogo llega al tope y empuja la soldadura, y a 3,3 mm ya no hace fuerza. El émbolo tiene la punta redondeada y apoya en el vástago de Ø1,5: con la punta plana admite más de 0,5 mm de corrimiento.
- Membrana adhesiva de ePTFE de 4 mm para la ventilación del barómetro.
- Si los tornillos de acero desafinan las antenas, se pueden cambiar por tornillos M2 de nylon.

## Sin verificar

- No está impresa ni probada.
- Las posiciones salen de la propuesta del 14/11/2026, con los cambios de la antena LoRa del 15/11/2026 (`docs/hardware/pod-v0-ubicacion-y-carcasa.md`), no del KiCad.
- Los herrajes son medidas genéricas: hay que ajustarlas a las partes reales.
- Los tres apoyos del patch (desde el 02/12/2026, con el STEP de Taoglas: base de 4,0 mm y elemento de 18 × 18 corrido 1,5 mm hacia el pin) bajan del techo hasta 0,4 mm sobre el escalón de la base. Ese juego es **nominal**: el STEP no trae el adhesivo de la base (detalle A de la hoja, sin espesor) y la hoja no da la tolerancia del alto de la base, así que el juego real se mide con la primera impresión y partes reales. Nunca tienen que apretar la cerámica ni cargar el pin; si el juego queda grande, se suma una almohadilla blanda. Se prueba también con el NanoVNA.
- El techo sobre el patch (z = 10,5) no cuenta la gota de soldadura de la alimentación que la hoja dibuja arriba del pin (0,5 mm como máximo): con el patch en su alto máximo (8,12 + 0,4) y la gota entera llegaría a 10,62. Con el valor nominal sobra; se revisa con las partes reales.
- Los juegos de la variante de filamento son un punto de partida: se ajustan con la primera impresión.
- Cuánta luz llega a la ventana depende del material transparente; hay que probarlo con el LED real.
- Los tornillos de las esquinas de abajo quedan cerca de la antena BLE y de la antena LoRa (el de la derecha, a unos 3,7 mm del despeje, del lado de la alimentación): hay que medir con tornillos de acero y de nylon.
