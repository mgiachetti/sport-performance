"""Netlist of the pod v0, one entry per hierarchical sheet.

Design of record: docs/hardware/pod-v0.md (block diagram, parts, nRF52840 pin assignment, power
tree, RF chain, rescue footprints). Every part carries Verificado = "no" until someone checks it
against its datasheet. Net names are global: a net used in more than one sheet gets global labels,
the rails in ``simbolos.POWER_NETS`` get power symbols, everything else gets local labels.
"""

from __future__ import annotations

import catalogo
import simbolos
from modelo import (C0402, C0603, C0805, C1206, D0402, JUMPER_CLOSED, R0805, SC70_6, SOD123F, SOD323, SOT23, SOT23_5, SOT23_6,
                    TP_PAD, UFL, C, D, ESD, FLAG, L, NC, NMOS, R, R0, TP, Group, Sheet, part)

POD = "pod:"
M2_HOLE = "MountingHole:MountingHole_2.2mm_M2_Pad_Via"  # board screws: plated, ring of vias, to GND

# ---------------------------------------------------------------------------
power = Sheet("power", "Pod v0: power",
              "Alimentación: BQ25180, MAX17048, buck-boost VREG 3,4 V, LDO 3,2 V del GNSS, LDO de V_BCKP", 100, [
    Group("Batería", [
        part("Conn_Bateria", "LiPo 30 × 40 mm (603040)", {"1": "CELL_BAT", "2": "GND", "3": "BAT_NTC", "MP": "GND"},
             "Connector_JST:JST_GH_SM03B-GHS-TB_1x03-1MP_P1.25mm_Horizontal", mpn="SM03B-GHS-TB(LF)(SN)", lcsc="C514175",
             manufacturer="JST",
             note="JST GH de 3 vías con traba (BAT, GND, NTC). La celda trae GHR-03V-S con SSHL-002T-P0.2; polaridad por escrito del proveedor"),
        FLAG("BAT"), FLAG("CELL_BAT"), TP("BAT"), TP("GND"),
    ], ["Celda con PCM y NTC de 10 kΩ; nunca un JST de hobby sin revisar la polaridad. El PMOS de la celda invertida "
        "(grupo del final de la hoja) protege el cargador, el medidor y el LDO de V_BCKP si la ficha viene cruzada"]),
    Group("Cargador BQ25180", [
        part("BQ25180YBGR", "BQ25180", {"A2": "VBUS", "C2": "BAT", "B2": "SYS", "D2": "GND", "D1": "BAT_NTC",
                                        "A1": "CHG_INT", "B1": "I2C_SCL", "C1": "I2C_SDA"},
             POD + "Texas_YBG0008_DSBGA-8_1.6x1.04mm_P0.4mm", mpn="BQ25180YBGR", lcsc="C3682423", manufacturer="Texas Instruments",
             note="I2C 0x6A; carga de 300–350 mA escrita por el firmware; cobre y vías térmicas debajo"),
        C("1u", "VBUS"), C("10u", "SYS", footprint=C0603),
        C("4.7u", "BAT", note="BAT del cargador: 4,7 µF 10 V, unos 2 µF a 4,2 V contra el 1 µF mínimo (tabla 9-2)"),
        R("NTC 10k", "BAT_NTC", "GND", mpn="NCP15XH103F03RC", lcsc="C77131", manufacturer="Murata",
          note="NTC de la celda en la placa, en todos los pods: 10 kΩ B 3380, en la cara de abajo al costado del hueco "
               "de la celda. La celda es de 2 cables y el pin 3 de J101 nunca se cablea (ADR 0105, 30/11/2026)"),
        NMOS("MR_G", "BAT_NTC", dnp=True,
             note="Reset manual en TS/MR, sin montar: un diodo no sirve (V_TSMR de unos 90 mV); fuga baja frente al NTC"),
        R("100k", "MR_G", "GND", dnp=True, note="Pull-down del gate del reset manual"),
        part("SW_Push", "Reset manual", {"1": "BAT", "2": "MR_G"}, "Button_Switch_SMD:SW_SPST_TL3342", dnp=True,
             mpn="TL3342F450QG", lcsc="C2886897", manufacturer="E-Switch",
             note="Pulsador propio desde BAT: anda también en modo envío (sin SYS ni VREG)"),
        TP("SYS"),
    ]),
    Group("Medidor MAX17048", [
        part("MAX17048G+T10", "MAX17048", {"1": "GND", "2": "BAT", "3": "BAT", "4": "GND", "5": "FG_ALRT", "6": "GND",
                                           "7": "I2C_SCL", "8": "I2C_SDA", "9": "GND"},
             POD + "TDFN-8_L2.0-W2.0-P0.50-BL-EP1.2", mpn="MAX17048G+T10", lcsc="C2682616", manufacturer="Analog Devices",
             note="VDD y CELL en la celda; I2C 0x36 (19-6171 rev. 7, verificada el 04/12/2026)"),
        C("1u", "BAT"),
    ]),
    Group("Buck-boost VREG 3,4 V (TPS63900)", [
        part("TPS63900", "TPS63900", {"10": "SYS", "1": "SYS", "2": "BB_SEL", "9": "BB_LX1", "7": "BB_LX2",
                                      "6": "VREG_BB", "3": "BB_CFG1", "4": "BB_CFG2", "5": "BB_CFG3", "8": "GND", "11": "GND"},
             POD + "Texas_DSK0010A_WSON-10-1EP_2.5x2.5mm_P0.5mm_EP1.2x2mm_ThermalVias", mpn="TPS63900DSKR",
             lcsc="C1518762", manufacturer="Texas Instruments",
             note="Footprint dibujado desde el DSK0010A de TI (SLVSET3D p.38-39), con las 4 vías del pad expuesto"),
        L("2.2u", "BB_LX1", "BB_LX2", "Inductor_SMD:L_Murata_DFE201610P", mpn="DFE201612E-2R2M=P2", lcsc="C337893",
          manufacturer="Murata", note="2,2 µH según la hoja; DFE201612E: 2,4 A de saturación, 116 mΩ, 1,2 mm de alto. "
                                      "DFE201610E-2R2M=P2 (1,0 mm, 140 mΩ) en el mismo land pattern"),
        C("10u", "SYS", footprint=C0603),
        C("22u 10V", "VREG_BB", footprint=C0805,
          note="0805 de 10 V: unos 13 µF a 3,4 V contra los 10 µF efectivos mínimos de salida (sección 6.3)"),
        R0("BB_SEL", "SYS", note="SEL alto: V_O(2) = 3,4 V (CFG1 + CFG2)"),
        R0("BB_SEL", "GND", dnp=True, note="SEL bajo: V_O(1) de CFG3 (3,3 V), para probar otro punto"),
        R("0", "BB_CFG1", "GND", note="R_CFG1 = 0 Ω y R_CFG2 = 8,25 kΩ: 3,4 V sin límite de corriente de entrada (tabla 7-2)"),
        R("8.25k 1%", "BB_CFG2", "GND"),
        R("16.2k 1%", "BB_CFG3", "GND", note="R_CFG3 = 16,2 kΩ: V_O(1) = 3,3 V (tabla 7-3; 3,4 V no existe con SEL bajo)"),
        R0("VREG_BB", "VREG", note="Medición de corriente de VREG"),
        FLAG("VREG"), TP("VREG"),
    ], ["3,4 V solo existe como V_O(2) (SEL alto): la tabla de SEL bajo salta de 3,3 a 3,6 V"]),
    Group("LDO del GNSS 3,2 V", [
        part("TPS7A20_DBV", "TPS7A20 3,2 V", {"1": "VREG", "3": "GNSS_LDO_EN", "4": NC, "5": "VGNSS_LDO", "2": "GND"},
             SOT23_5, mpn="TPS7A2032PDBVR", lcsc="C2877862", manufacturer="Texas Instruments",
             note="Descarga activa de 150 Ω y pull-down de 500 kΩ en EN (hoja de TI). Número de parte en LCSC y DigiKey; LCSC sin stock: se compra en DigiKey"),
        C("1u", "VREG"), C("1u", "VGNSS_LDO"),
        R0("GNSS_EN", "GNSS_LDO_EN", note="EN desde GNSS_EN (P1.13)"),
        R0("VREG", "GNSS_LDO_EN", dnp=True, note="EN atado a VREG"),
        R("100k", "GNSS_EN", "GND", note="Pull-down: GNSS apagado con el nRF en reset o en la DFU"),
        part("TPS22919", "TPS22919", {"1": "VGNSS_LDO", "3": "GNSS_EN", "4": NC, "5": "VGNSS_SW", "6": "VGNSS_SW", "2": "GND"},
             SC70_6, dnp=True, mpn="TPS22919DCKR", lcsc="C2149796", manufacturer="Texas Instruments",
             note="Load switch del GNSS sin montar (el EN del LDO hace el corte). QOD (pin 5) atado a VOUT: descarga de 24 Ω"),
        R0("VGNSS_LDO", "VGNSS_SW", note="Puente del load switch del GNSS"),
        R0("VGNSS_SW", "VCC_GNSS", note="Medición de corriente del GNSS"),
        R0("VREG", "VCC_GNSS", dnp=True,
           note="GNSS directo de VREG. Ojo: pone el LNA BGA525N6 en 3,4 V, sobre su máximo de operación de 3,3 V (3,6 V absoluto)"),
        FLAG("VCC_GNSS"), TP("VCC_GNSS"),
    ]),
    Group("LDO de V_BCKP 3,0 V", [
        part("TPS7A02_DBV", "TPS7A02 3,0 V", {"1": "BAT", "3": "BCKP_EN", "4": NC, "5": "V_BCKP_LDO", "2": "GND"},
             SOT23_5, mpn="TPS7A0230PDBVR", lcsc="C3747031", manufacturer="Texas Instruments",
             note="EN con pull-down interno: va directo a SYS, sin divisor"),
        C("1u", "BAT"), C("1u", "V_BCKP_LDO"),
        R0("SYS", "BCKP_EN", note="EN directo de SYS: se corta en modo envío"),
        R0("BAT", "BCKP_EN", dnp=True, note="EN atado a BAT"),
        R0("V_BCKP_LDO", "V_BCKP", note="Medición de corriente de V_BCKP"),
        R0("VREG", "V_BCKP", dnp=True, note="V_BCKP desde VREG"),
        FLAG("V_BCKP"), TP("V_BCKP"),
        FLAG("GND"),
    ]),
    Group("Protección contra la celda invertida", [
        part("Q_PMOS_GSD", "AO3401A", {"1": "GND", "2": "BAT", "3": "CELL_BAT"}, SOT23,
             mpn="AO3401A", lcsc="C15127", manufacturer="Alpha & Omega Semiconductor",
             note="Protección contra la celda invertida (04/12/2026): drenador al conector, fuente a BAT, gate a GND. Con la "
                  "polaridad correcta conduce en los dos sentidos (carga y descarga): Vgs = −VBAT, RDS(on) ≤ 85 mΩ a −2,5 V "
                  "(hoja de AOS), unos 30 mV a 350 mA. Invertida, Vgs ≥ 0 y el diodo del cuerpo en inversa: no pasa corriente"),
    ], ["Al final de la hoja para que su referencia sea nueva (Q102) y no renumere las demás"]),
])

# ---------------------------------------------------------------------------
gnss_rf = Sheet("gnss_rf", "Pod v0: gnss_rf",
                "GNSS: LC29H, traductores de 2,8 V, reset y cadena RF de la antena", 200, [
    Group("Quectel LC29H", [
        part("LC29H", "LC29H(AA)", {"23": "VCC_GNSS", "22": "V_BCKP", "7": "VDD_EXT", "9": "GNSS_VDD_RF", "11": "GNSS_RF_IN",
                                    "14": "GNSS_ANT_ON", "10": "GND", "12": "GND", "13": "GND", "24": "GND",
                                    "1": "GNSS_WAKEUP", "8": "GNSS_RESET_N", "3": "GNSS_PPS_28", "20": "GNSS_TXD", "21": "GNSS_RXD",
                                    "18": "GNSS_SDA", "19": "GNSS_SCL", "2": NC, "4": NC,
                                    "5": NC, "6": NC, "15": NC, "16": NC, "17": NC},
             POD + "Quectel_LC29H_LCC-24_12.2x16.0mm_P1.1mm", mpn="LC29HAAMD", lcsc="C22403415", manufacturer="Quectel",
             note="Mismo lugar para la LC29H(EA) (C28453488). Footprint oficial de Quectel (Footprint&Part V1.4). FWD y WHEELTICK reservados en AA y EA"),
        # Hardware Design V1.4, figures 6 and 7: 10 uF + 100 nF + 33 pF at VCC and 4.7 uF + 100 nF + 33 pF at
        # V_BCKP, the smallest closest to the pin.
        C("10u", "VCC_GNSS", footprint=C0603), C("100n", "VCC_GNSS"),
        C("33p", "VCC_GNSS", note="Pegado al pin 23 (Hardware Design V1.4, figura 6)"),
        C("4.7u", "V_BCKP", footprint=C0603), C("100n", "V_BCKP"),
        C("33p", "V_BCKP", note="Pegado al pin 22 (Hardware Design V1.4, figura 7)"), C("100n", "VDD_EXT"),
        # The TVS of figures 6 and 7, not mounted: VCC_GNSS and V_BCKP are outputs of LDOs on the board, never
        # exposed; the place stays for the bench. VRWM 3.3-5 V (above the 3.25 V of VCC); the lower the clamp, the
        # closer to the 4.3 V absolute maximum.
        ESD("PESD3V3S1UL", "VCC_GNSS", dnp=True, mpn="PESD3V3S1UL,315", lcsc="C70371", manufacturer="Nexperia",
            note="TVS de la figura 6 de Quectel, sin montar: VCC_GNSS sale de un LDO de la placa y no está expuesto. VRWM 3,3 V"),
        ESD("PESD3V3S1UL", "V_BCKP", dnp=True, mpn="PESD3V3S1UL,315", lcsc="C70371", manufacturer="Nexperia",
            note="TVS de la figura 7 de Quectel, sin montar y no montarlo: su fuga (hasta 0,7 µA) pesa contra el backup de unos 25 µA. V_BCKP sale de un LDO de la placa"),
        R("10k", "GNSS_WAKEUP", "VCC_GNSS", dnp=True, note="Pull-up de respaldo del WAKEUP al VCC del GNSS"),
        TP("GNSS_WAKEUP"), TP("GNSS_SDA", note="Solo punto de prueba (reservado en la EA)"),
        TP("GNSS_SCL", note="Solo punto de prueba (reservado en la EA)"), TP("GNSS_ANT_ON"), TP("VDD_EXT"),
    ], ["WAKEUP (3,0–3,6 V) directo del nRF; I2C y ANT_ON del módulo solo a pads",
        "Pines 5, 6, 15 y 16 de 1,8 V (máx. 1,98 V): sin conectar, nunca a los traductores de 2,8 V"]),
    Group("Reset del GNSS", [
        NMOS("GNSS_RST", "GNSS_RESET_N", note="Drenador abierto como pide Quectel: RESET_N ≤ 0,1 V al menos 100 ms"),
        R("100k", "GNSS_RST", "GND"),
    ]),
    Group("Traductores 3,4 V ↔ 2,8 V", [
        part("SN74LVC1T45", "SN74LVC1T45", {"1": "VREG", "3": "GNSS_TX", "5": "VREG", "6": "VDD_EXT", "4": "GNSS_RXD", "2": "GND"},
             SOT23_6, mpn="SN74LVC1T45DBVR", lcsc="C7843", manufacturer="Texas Instruments", note="nRF → RXD del GNSS (DIR alto: A a B)"),
        part("SN74LVC1T45", "SN74LVC1T45", {"1": "VREG", "3": "GNSS_RX", "5": "GND", "6": "VDD_EXT", "4": "GNSS_TXD", "2": "GND"},
             SOT23_6, mpn="SN74LVC1T45DBVR", lcsc="C7843", manufacturer="Texas Instruments", note="TXD del GNSS → nRF (DIR bajo: B a A)"),
        part("SN74LVC1T45", "SN74LVC1T45", {"1": "VREG", "3": "GNSS_PPS", "5": "GND", "6": "VDD_EXT", "4": "GNSS_PPS_28", "2": "GND"},
             SOT23_6, mpn="SN74LVC1T45DBVR", lcsc="C7843", manufacturer="Texas Instruments", note="1PPS → nRF (DIR bajo: B a A)"),
        C("100n", "VREG", note="VCCA del traductor de TX"), C("100n", "VDD_EXT", note="VCCB del traductor de TX"),
        C("100n", "VREG", note="VCCA del traductor de RX"), C("100n", "VDD_EXT", note="VCCB del traductor de RX"),
        C("100n", "VREG", note="VCCA del traductor de PPS"), C("100n", "VDD_EXT", note="VCCB del traductor de PPS"),
    ], ["Con el GNSS apagado, el lado A de RX y PPS queda en alta impedancia: pull-up interna del nRF"]),
    Group("Antena: patch pasivo (principal) y U.FL de rescate", [
        part("Antenna", "Patch L1/L5", {"1": "GNSS_ANT_PATCH"}, POD + "Taoglas_GVLB258.A_25x25mm",
             mpn="GVLB258.A", manufacturer="Taoglas",
             note="Principal (decisión del usuario, 09/11/2026): patch pasivo apilado L1 + L5 de 25 × 25 × 8,12 mm, 18 g, un pin "
                  "a 2,5 mm del centro (verificado contra el DXF de Taoglas, 02/12/2026). Pide 70 × 70 mm de tierra. La carcasa lo frena con tres apoyos. Nunca ve DC"),
        R0("GNSS_ANT_PATCH", "GNSS_ANT", note="Selector de antena: patch (montado). Se saca al usar la Taoglas"),
        part("Conn_Coax", "U.FL Taoglas", {"1": "GNSS_ANT_UFL", "2": "GND"}, UFL, mpn="U.FL-R-SMT-1(10)", lcsc="C88373", manufacturer="Hirose",
             note="Rescate y referencia de banco: Taoglas AGVLB.25B.07.0060A (activa) por cable de 60 mm"),
        C("100p", "GNSS_ANT_UFL", "GNSS_ANT", dnp=True,
          note="Selector de antena: U.FL, con bloqueo de DC (nunca un 0 Ω): el bias de la Taoglas no llega al patch ni al SAW"),
        ESD("PGB1010402", "GNSS_ANT", D0402, mpn="PGB1010402KR", lcsc="C10676", manufacturer="Littelfuse",
            note="ESD de RF de polímero en 0402: 0,04 pF, 12 V de trabajo. Con el capacitor serie y la L paralelo del SAW arma la protección de la sección 13 de su hoja"),
        ESD("PGB1010402", "GNSS_ANT_UFL", D0402, dnp=True, mpn="PGB1010402KR", lcsc="C10676", manufacturer="Littelfuse",
            note="ESD en el nodo del conector para la Taoglas de rescate (Quectel, figura 15): lleva el bias; 12 V de trabajo, sobre los 3,3 V pedidos. "
                 "Alternativa de banco de silicio: Nexperia PESD5V0F1BL (0,4 pF, SOD-882)"),
        L("68n", "GNSS_ANT_UFL", "GNSS_BIAS_L", dnp=True, note="Bias-T solo del lado del U.FL (antena activa): L ≥ 68 nH"),
        R("33", "GNSS_BIAS_L", "GNSS_BIAS", R0805, dnp=True, note="R de protección de 22–33 Ω en 0805 (o PTC)"),
        C("100p", "GNSS_BIAS", dnp=True), C("100n", "GNSS_BIAS", dnp=True),
        R0("GNSS_VDD_RF", "GNSS_BIAS", dnp=True, note="Alimentación de la antena activa desde VDD_RF: solo con la Taoglas"),
        part("Q_PMOS_GSD", "AO3401A", {"1": "GNSS_ANT_SW_G", "2": "GNSS_VDD_RF", "3": "GNSS_BIAS"}, SOT23, dnp=True,
             mpn="AO3401A", lcsc="C15127", manufacturer="Alpha & Omega Semiconductor",
             note="Control por ANT_ON, sin montar: PMOS de nivel lógico, Vgs(th) de −0,5 a −1,3 V"),
        R("100k", "GNSS_ANT_SW_G", "GNSS_VDD_RF", dnp=True),
        NMOS("GNSS_ANT_ON", "GNSS_ANT_SW_G", dnp=True),
        R("100k", "GNSS_ANT_ON", "GND", dnp=True),
    ], ["Patch pasivo por defecto: SAW, LNA y SAW montados, atenuador en 0 Ω, bias-T sin montar",
        "Rescate con la Taoglas: sacar el 0 Ω del patch, montar el capacitor del U.FL y el bias-T, puentear el LNA (dos LNA saturan el módulo) "
        "y montar el atenuador de unos 12,5 dB (82/100/82 Ω): la Taoglas da 28–30 dB y el RF_IN pide menos de 17 dB"]),
    Group("Cadena RF hasta RF_IN", [
        C("100p", "GNSS_ANT", "GNSS_RF_A", note="Bloqueo de DC: el SAW no admite DC (hoja, sección 7) y su L paralelo la pondría a tierra"),
        L("5.1n", "GNSS_RF_A", "GND", note="Adaptación del SAW 1, L paralelo a tierra en la entrada (Lp1, hoja sección 5). Murata LQW15AN5N1C00D (±0,2 nH)"),
        part("B39162B8389P810", "SAW L1+L5", {"1": "GNSS_RF_A", "4": "GNSS_RF_B", "2": "GND", "3": "GND", "5": "GND"},
             POD + "Qualcomm_B39162B8389P810_1.4x1.1mm", mpn="B39162B8389P810", lcsc="C5556161",
             manufacturer="Qualcomm RF360", note="SAW de doble banda antes del LNA: 1,0/1,6 dB en L5 y 1,8/2,5 dB en L1 (típ./máx., hoja v2.1 sección 6). Pads 1 entrada, 4 salida, 2/3/5 GND; sin DC en los puertos (sección 7)"),
        L("5.1n", "GNSS_RF_B", "GND", note="Adaptación del SAW 1, L paralelo a tierra en la salida (Lp4). Se saca si se puentea el SAW"),
        R0("GNSS_RF_A", "GNSS_RF_B", dnp=True, note="Puente del primer SAW (sacar también sus dos L de 5,1 nH)"),
        C("1n", "GNSS_RF_B", "GNSS_RF_LNA", note="C1 de la hoja del BGA525N6 (tabla 11): bloqueo de DC de la entrada; AI no admite DC"),
        L("11n", "GNSS_RF_LNA", "GNSS_LNA_IN",
          note="Adaptación de entrada del LNA, serie (tabla 12): 11 nH modo estándar (LQW15AN11NG00D); 12 nH bajo consumo (LQW15AN12NG00D); 10 nH alta ganancia (LQW15AN10NG00D)"),
        part("BGA525N6", "BGA525N6", {"5": "GNSS_LNA_IN", "2": "VCC_GNSS", "6": "GNSS_LNA_CTRL1", "4": "GNSS_LNA_CTRL2",
                                      "3": "GNSS_LNA_OUT", "1": "GND"},
             POD + "Infineon_PG-TSNP-6-10_1.1x0.7mm_P0.4mm", mpn="BGA525N6E6327XTSA1", lcsc="C18337445", manufacturer="Infineon",
             note="Montado con el patch pasivo. Modo por CTRL1/CTRL2 (tabla 10): estándar H/L por defecto (17 dB en L1, 2,3 mA). "
                  "VCC de 1,1–3,3 V (3,6 V máx. absoluto). Con la Taoglas se puentea"),
        C("68p", "VCC_GNSS", note="C2 de la hoja del BGA525N6 (tabla 11): desacople de VCC, pegado al pin 2"),
        C("100n", "VCC_GNSS", dnp=True, note="Desacople extra del LNA, si el banco lo pide"),
        R0("GNSS_LNA_CTRL1", "VCC_GNSS", note="CTRL1 alto: modo estándar (por defecto) o bajo consumo"),
        R0("GNSS_LNA_CTRL1", "GND", dnp=True, note="CTRL1 bajo: alta ganancia (L de entrada de 10 nH). Nunca junto con el 0 Ω a VCC"),
        R0("GNSS_LNA_CTRL2", "GND", note="CTRL2 bajo: modo estándar (por defecto)"),
        R0("GNSS_LNA_CTRL2", "VCC_GNSS", dnp=True,
           note="CTRL2 alto: bajo consumo (con CTRL1 alto, L de 12 nH) o alta ganancia (con CTRL1 bajo). Nunca junto con el 0 Ω a GND"),
        R0("GNSS_LNA_OUT", "GNSS_RF_C", note="Serie de salida: AO trae su bloqueo de DC adentro (diagrama de bloques de la hoja)"),
        R0("GNSS_RF_B", "GNSS_RF_C", dnp=True, note="Puente del LNA (con la Taoglas): sacar el 0 Ω de salida y la L de entrada"),
        L("5.1n", "GNSS_RF_C", "GND", note="Adaptación del SAW 2, L paralelo a tierra en la entrada (Lp1)"),
        part("B39162B8389P810", "SAW L1+L5", {"1": "GNSS_RF_C", "4": "GNSS_RF_D", "2": "GND", "3": "GND", "5": "GND"},
             POD + "Qualcomm_B39162B8389P810_1.4x1.1mm", mpn="B39162B8389P810", lcsc="C5556161",
             manufacturer="Qualcomm RF360", note="SAW de doble banda después del LNA"),
        L("5.1n", "GNSS_RF_D", "GND", note="Adaptación del SAW 2, L paralelo a tierra en la salida (Lp4). Se saca si se puentea el SAW"),
        R0("GNSS_RF_C", "GNSS_RF_D", dnp=True, note="Puente del segundo SAW (sacar también sus dos L de 5,1 nH)"),
        R("82", "GNSS_RF_D", "GND", dnp=True, note="Atenuador pi, paralelo: sin montar con el patch; 82 Ω para unos 12,5 dB con la Taoglas (con 100 Ω en serie: 50,4 Ω de entrada; auditoría del 04/12/2026)"),
        R("0", "GNSS_RF_D", "GNSS_RF_E", note="Atenuador pi, serie: 0 Ω con el patch; 100 Ω para unos 12,5 dB con la Taoglas (28,3–30,3 dB de ganancia; RF_IN pide < 17 dB)"),
        R("82", "GNSS_RF_E", "GND", dnp=True, note="Atenuador pi, paralelo: sin montar con el patch; 82 Ω para unos 12,5 dB con la Taoglas"),
        C("DNP", "GNSS_RF_E", dnp=True, note="Red pi de ajuste, paralelo de entrada"),
        R0("GNSS_RF_E", "GNSS_RF_IN", note="Red pi de ajuste, serie"),
        C("DNP", "GNSS_RF_IN", dnp=True, note="Red pi de ajuste, paralelo de salida"),
    ], ["Ganancia total al RF_IN < 17 dB: con el LNA estándar, unos 13 dB en L1 y 16 dB en L5 (típicos); en alta ganancia, atenuador de 2–3 dB; la Taoglas da 28,3–30,3 dB",
        "DC solo del lado del U.FL: el capacitor selector y el de 100 pF antes del SAW la bloquean"]),
], retired=("SH201", "R203", "R204", "R205", "J201", "JP201", "JP202"))
# SH201: the WE-SHC shield can, out of the v0 (15/11/2026, pod-v0-ubicacion-y-carcasa.md, section 9). R203-R205 (0 Ω
# around the translators), J201 (QGNSS connector) and JP201/JP202 (its jumpers): out on 25/11/2026, they filled the
# top-left corner and left the 6-layer board unroutable there; QGNSS reaches the module through the nRF instead.

# ---------------------------------------------------------------------------
# Signal of each nRF52840 port pin (docs/hardware/pod-v0.md, "Pines del nRF52840"): the same assignment as with
# the Raytac module, so the firmware's pinctrl does not change. The pad of each port pin on the BMD-340 comes
# from its pin table (simbolos.BMD340_P0 / BMD340_P1, UBX-19033353 R13 table 2).
# P0.26 is a spare GPIO (it was the CS of the ADXL372, out of the v0 since 14/11/2026) and P1.03 only reaches the
# unmounted NAND load switch (NAND_EN): both stay free for the bench and for a v2.
NRF_GPIO = {
    "P0.00": "XL1", "P0.01": "XL2", "P0.02": "LORA_BUSY", "P0.03": "GNSS_RST", "P0.04": "BUZZER", "P0.05": "LED_G",
    "P0.06": "GNSS_TX", "P0.07": "I2C_SCL", "P0.08": "GNSS_RX", "P0.09": "GNSS_WAKEUP", "P0.10": "HALL_INT",
    "P0.11": "LED_R", "P0.12": "I2C_SDA", "P0.13": "SENS_MOSI", "P0.14": "SENS_SCK", "P0.15": "SENS_MISO",
    "P0.16": "LORA_NSS", "P0.17": "NAND_CS", "P0.18": "NRESET", "P0.19": "NAND_SCK_MCU", "P0.20": "NAND_MOSI",
    "P0.21": "NAND_MISO", "P0.22": "DBG_TX", "P0.23": "DBG_RX", "P0.24": "LORA_SCK", "P0.25": "LORA_MOSI",
    "P0.26": NC, "P0.27": "UWB_CS", "P0.28": "VBAT_ADC", "P0.29": "LORA_DIO1", "P0.30": "LORA_RXEN",
    "P0.31": "LORA_NRST",
    "P1.00": "LORA_MISO", "P1.01": "LORA_EN", "P1.02": "UWB_IRQ", "P1.03": "NAND_EN", "P1.04": "IMU_INT1",
    "P1.05": "UWB_WAKEUP", "P1.06": "IMU_INT2", "P1.07": "UWB_RST", "P1.08": "LED_B", "P1.09": "IMU_CS",
    "P1.10": "GNSS_PPS", "P1.11": "CHG_INT", "P1.12": "BARO_INT", "P1.13": "GNSS_EN", "P1.14": "FG_ALRT",
    "P1.15": "BTN",
}
NRF_PINS = {pad: NRF_GPIO[f"P0.{i:02d}"] for i, pad in enumerate(simbolos.BMD340_P0)}
NRF_PINS.update({pad: NRF_GPIO[f"P1.{i:02d}"] for i, pad in enumerate(simbolos.BMD340_P1)})
NRF_PINS.update({pad: "GND" for pad in simbolos.BMD340_GND})
# LV (normal) mode, table 8 of the sheet: VCC and VCCH on the same 1.7-3.6 V source (VREG, 3.4 V).
NRF_PINS.update({"17": "VREG", "65": "VREG", "66": "VBUS", "67": "USB_D_N", "68": "USB_D_P", "43": "SWDCLK", "44": "SWDIO"})

# Ai-Thinker Ra-01SH, specification V1.1, section 4. DIO3 has no use (crystal, no TCXO).
RA01SH_PINS = {
    "1": "LORA_ANT", "2": "GND", "3": "VCC_LORA", "4": "LORA_NRST", "5": "LORA_TXEN", "6": "LORA_DIO1",
    "7": "LORA_DIO2", "8": NC, "9": "GND", "10": "LORA_BUSY", "11": "LORA_RXEN", "12": "LORA_SCK",
    "13": "LORA_MISO", "14": "LORA_MOSI", "15": "LORA_NSS", "16": "GND",
}

mcu_radio = Sheet("mcu_radio", "Pod v0: mcu_radio",
                  "nRF52840 (u-blox BMD-340), LoRa Ra-01SH, LED de estado, depuración y fabricación", 300, [
    Group("nRF52840 en el BMD-340", [
        part("BMD-340", "BMD-340", NRF_PINS, POD + "u-blox_BMD-340_15.0x10.2mm", mpn="BMD-340-A-R", manufacturer="u-blox",
             note="Revisión de producción BMD-340-A-R-10 (nRF52840 rev. 2). Modo LV: VCC (17) y VCCH (65) a VREG. "
                  "Keep-out de la antena PCB según la figura 12 de UBX-19033353; al borde, antena hacia afuera"),
        C("4.7u", "VREG", footprint=C0603), C("100n", "VREG"), C("4.7u", "VBUS", footprint=C0603),
        part("Crystal", "32,768 kHz", {"1": "XL1", "2": "XL2"}, "Crystal:Crystal_SMD_2012-2Pin_2.0x1.2mm",
             mpn="CM8V-T1A-32.768KHZ-12.5PF-20PPM-TA-QC", lcsc="C5341285", manufacturer="Micro Crystal",
             note="CL 12,5 pF, ESR ≤ 70 kΩ, ±20 ppm, 2,0 × 1,2 mm (pide CL ≤ 12,5 pF, ESR ≤ 100 kΩ, C0 ≤ 2 pF; la hoja de Micro Crystal da C0 = 1,2 pF). Alternativa: Abracon ABS06-32.768KHZ-T (90 kΩ). Se saca para usar el RC calibrado"),
        C("18p", "XL1", note="C = 2·CL − Cpin − Cpcb = 25 − 4 − 1 ≈ 20 pF (Cpin de la tabla 11 del BMD-340); con 18 pF, CL ≈ 11–11,5 pF y adelanta unos +12 a +19 ppm (C1 = 4,7 fF y C0 = 1,2 pF de la hoja del CM8V: unos 12,5 ppm/pF), lo corrige el PPS; se ajusta midiendo la frecuencia"),
        C("18p", "XL2", note="Igual que el de XL1: 20 pF nominales, con 18 pF adelanta unos ppm; se ajusta midiendo la frecuencia"),
    ], ["Asignación de pines: docs/hardware/pod-v0.md, \"Pines del nRF52840\" (los mismos P0.x/P1.x que con el Raytac)",
        "Vecinos de XL1/XL2 (pads 13/14) en el módulo: pad 12 (P0.31, LORA_NRST) y pad 15 (P0.02, LORA_BUSY), sin PWM"]),
    Group("Pull-ups, botón y lectura de SYS", [
        R("4.7k", "I2C_SDA", "VREG"), R("4.7k", "I2C_SCL", "VREG"),
        R("10k", "CHG_INT", "VREG", note="/INT del BQ25180, drenador abierto (pulso de 128 µs): 1–20 kΩ según la tabla 6-1 de SLUSE99C"),
        R("100k", "FG_ALRT", "VREG", note="ALRT del MAX17048, drenador abierto"),
        R("100k", "BARO_INT", "VREG", note="INT del barómetro configurada de drenador abierto"),
        part("SW_Push", "Botón", {"1": "BTN", "2": "GND"}, "Button_Switch_SMD:SW_SPST_TL3342",
             mpn="TL3342F450QG", lcsc="C2886897", manufacturer="E-Switch",
             note="Botón de banco a GND (pull-up interna del nRF); verificar la numeración del footprint"),
        R("390k", "SYS", "VBAT_ADC", dnp=True, note="Divisor desde SYS al AIN4, ≤ 400 kΩ por rama (rescate del MAX17048)"),
        R("390k", "VBAT_ADC", "GND", dnp=True),
    ]),
    Group("Depuración y pads de prueba", [
        part("TC2030-NL", "TC2030-NL", {"1": "VREG", "2": "SWDIO", "3": "NRESET", "4": "SWDCLK", "5": "GND", "6": NC},
             "Connector:Tag-Connect_TC2030-IDC-NL_2x03_P1.27mm_Vertical",
             note="Tag-Connect con sus agujeros de alineación; nRESET con PSELRESET en la UICR"),
        TP("SWDIO"), TP("SWDCLK"), TP("NRESET"), TP("DBG_TX"), TP("DBG_RX"),
        TP("GNSS_PPS"), TP("IMU_INT1"), TP("LORA_DIO1"), TP("LORA_BUSY"), TP("GND"),
    ], ["Pads de prueba en una sola cara y en grilla para el jig"]),
    Group("LED RGB de estado", [
        part("XL-1615RGBC-RF", "XL-1615RGBC-RF", {"2": "LED_A", "1": "LED_KR", "4": "LED_KG", "3": "LED_KB"},
             POD + "LED-ARRAY-SMD_4P-L1.6-W1.5-BR_XL-1615RGBC-RF", dnp=True, mpn="XL-1615RGBC-RF", lcsc="C965840",
             manufacturer="XINGLIGHT",
             note="Sin montar desde el 28/11/2026: en la esquina de la nuca, que en la base queda dentro de la ranura (respaldo)"),
        part("XL-1615RGBC-RF", "XL-1615RGBC-RF", {"2": "LED_A", "1": "LED2_KR", "4": "LED2_KG", "3": "LED2_KB"},
             POD + "LED-ARRAY-SMD_4P-L1.6-W1.5-BR_XL-1615RGBC-RF", mpn="XL-1615RGBC-RF", lcsc="C965840",
             manufacturer="XINGLIGHT",
             note="El LED de estado (28/11/2026): bajo la ventana de la cara del tackle, a la vista con el pod en la base"),
        R0("SYS", "LED_A", note="Ánodo desde SYS"), R0("VREG", "LED_A", dnp=True, note="Ánodo desde VREG"),
        R("1k", "LED_KR", "LED_DR", dnp=True, note="Resistencias del LED de la nuca, sin montar con él"),
        R("470", "LED_KG", "LED_DG", dnp=True), R("470", "LED_KB", "LED_DB", dnp=True),
        R("1k", "LED2_KR", "LED_DR", note="Brillo: se ajusta en el banco (1–2 mA en rojo, unos 2 mA en verde y azul a 3,7 V)"),
        R("470", "LED2_KG", "LED_DG", note="Verde y azul a 470 Ω: su caída de 2,6–3,4 V los apagaba con 1 kΩ y la celda baja"),
        R("470", "LED2_KB", "LED_DB"),
        NMOS("LED_R", "LED_DR"), NMOS("LED_G", "LED_DG"), NMOS("LED_B", "LED_DB"),
        R("100k", "LED_R", "GND", note="Pull-down del gate: apagado en reset, arranque y DFU"),
        R("100k", "LED_G", "GND"), R("100k", "LED_B", "GND"),
    ]),
    Group("Buzzer (sin montar)", [
        part("Buzzer", "Buzzer SMD", {"1": "SYS", "2": "BUZ_D"}, "Buzzer_Beeper:MagneticBuzzer_CUI_CMT-8504-100-SMT", dnp=True,
             mpn="CMT-8504-100-SMT-TR", lcsc="C3811795", manufacturer="CUI Devices",
             note="Para \"buscar mi pod\" con sonido; sin stock en LCSC (DigiKey)"),
        D("1N4148WS", "BUZ_D", "SYS", SOD323, dnp=True, mpn="1N4148WS", lcsc="C2128", manufacturer="Jiangsu Changjing",
          note="Rueda libre del buzzer magnético"),
        NMOS("BUZZER", "BUZ_D", dnp=True),
        R("100k", "BUZZER", "GND", note="Pull-down del gate, montada"),
    ]),
    Group("LoRa Ra-01SH", [
        part("RA-01SH", "Ra-01SH", RA01SH_PINS, POD + "WIRELM-SMD_RA-01SH", mpn="Ra-01SH", lcsc="C2764087",
             manufacturer="Ai-Thinker",
             note="SX1262 con cristal común (sin TCXO: DIO3 sin conectar). VDD 2,7–3,6 V. Según el esquema de la hoja (sección 5) "
                  "el conmutador de RF lo maneja DIO2 adentro (TXEN unido a DIO2 por un 0 Ω interno); RXEN se maneja igual. "
                  "Puerta de banco de frecuencia (10 muestras) antes de las 100; respaldo: NiceRF LoRa1262-915TCXO"),
        R0("LORA_DIO2", "LORA_TXEN", note="TXEN desde DIO2 (ya unidos dentro del módulo); se saca para medir"),
        TP("LORA_TXEN"),
        R("100k", "LORA_NSS", "VCC_LORA", note="Pull-up al riel del LoRa, nunca a VREG"),
        C("10u", "VCC_LORA", footprint=C0603), C("100n", "VCC_LORA"),
        C("47u", "VCC_LORA", footprint=C1206, note="Capacitor grande para los picos de TX (montado desde la auditoría del 04/12/2026: el escalón de TX baja VREG y el LDO del GNSS queda cerca de su caída; Ai-Thinker pide un capacitor de carga con fuente conmutada)"),
        TP("VCC_LORA"),
    ]),
    Group("Load switch del LoRa", [
        part("TPS22919", "TPS22919", {"1": "VREG_LORA", "3": "LORA_EN", "4": NC, "5": "VCC_LORA", "6": "VCC_LORA", "2": "GND"},
             SC70_6, mpn="TPS22919DCKR", lcsc="C2149796", manufacturer="Texas Instruments",
             note="Encendido lento (1,75 ms a 3,6 V); QOD (pin 5) atado a VOUT: descarga de 24 Ω al apagar. "
                  "Corta los 1,6 mA de standby del Ra-01SH en System OFF"),
        R0("VREG", "VREG_LORA", note="Medición de corriente del LoRa"),
        R0("VREG_LORA", "VCC_LORA", dnp=True, note="Puente del load switch (Ra-01SH siempre alimentado)"),
        R("100k", "LORA_EN", "GND", note="Pull-down: el Ra-01SH arranca apagado"),
        C("1u", "VREG_LORA"),
        FLAG("VREG_LORA"), FLAG("VCC_LORA"),
    ]),
    Group("Antena LoRa: chip en la placa y puerto de prueba", [
        C("DNP", "LORA_ANT", dnp=True, note="Pasabajos o trampa sin montar, paralelo de entrada"),
        R0("LORA_ANT", "LORA_RF", note="Puente del pasabajos (lugar de su L serie)"),
        C("DNP", "LORA_RF", dnp=True, note="Pasabajos, paralelo de salida"),
        part("Conn_Coax", "U.FL LoRa", {"1": "LORA_UFL", "2": "GND"}, UFL, dnp=True, mpn="U.FL-R-SMT-1(10)", lcsc="C88373",
             manufacturer="Hirose",
             note="Puerto de prueba sin montar: S11 con el NanoVNA, medidas conducidas y A/B contra la FPC Molex 2111400100 en el banco"),
        R0("LORA_RF", "LORA_ANT_CHIP", note="Selector: hacia la antena chip, montado"),
        R0("LORA_RF", "LORA_UFL", dnp=True, note="Selector: hacia el U.FL de prueba (sacar el de la antena chip)"),
        C("DNP", "LORA_ANT_CHIP", dnp=True, note="Adaptación en pi: paralelo del lado del Ra-01SH, C0G de alto Q"),
        R0("LORA_ANT_CHIP", "LORA_FEED", note="Adaptación en pi: lugar del elemento serie (L o C de alto Q), 0 Ω de arranque"),
        C("4.1p", "LORA_FEED", note="Adaptación en pi: paralelo junto al pin 1 (P2 de la placa de demostración de AVX, "
          "902–928 MHz); el valor final sale del S11 en el banco"),
        C("3.1p", "LORA_ANT_TUNE", note="Sintonía de la antena: del brazo del pin 3 a GND (P1 de la placa de demostración de AVX); "
          "valor de arranque, se ajusta con el S11"),
        part("M620720", "M620720", {"1": "LORA_FEED", "2": NC, "3": "LORA_ANT_TUNE"}, POD + "KyoceraAVX_M620720_6.0x2.0mm",
             mpn="M620720", manufacturer="KYOCERA AVX",
             note="Antena chip cerámica ISM 868/915 MHz de 6,0 × 2,0 × 1,08 mm (TDS-ANT-0048 rev. 4), al borde de abajo con su "
                  "despeje en todas las capas (zona LORA_ANTENA). Desde el 15/11/2026 reemplaza a la FPC Molex 2111400100"),
    ], ["Ra-01SH → pasabajos → selector (0 Ω) → adaptación en pi → antena chip; el U.FL de prueba por el otro 0 Ω",
        "Pin 2 de la antena (Dummy) sin conectar; pin 3 a GND por el capacitor de sintonía, al final del brazo de cobre"]),
    Group("Fabricación (solo footprint)", [
        part("Fiducial", "Fiducial", {}, "Fiducial:Fiducial_1mm_Mask2mm"),
        part("Fiducial", "Fiducial", {}, "Fiducial:Fiducial_1mm_Mask2mm"),
        part("Fiducial", "Fiducial", {}, "Fiducial:Fiducial_1mm_Mask2mm"),
        part("Fiducial", "Fiducial abajo", {}, "Fiducial:Fiducial_1mm_Mask2mm", note="Fiducial de la cara de abajo (77 piezas)"),
        part("Fiducial", "Fiducial abajo", {}, "Fiducial:Fiducial_1mm_Mask2mm", note="Fiducial de la cara de abajo (77 piezas)"),
        part("Fiducial", "Fiducial abajo", {}, "Fiducial:Fiducial_1mm_Mask2mm", note="Fiducial de la cara de abajo (77 piezas)"),
        part("MountingHole", "Herramienta", {}, "MountingHole:MountingHole_2.1mm", note="Agujero de herramienta del jig (diámetro a confirmar)"),
        part("MountingHole", "Herramienta", {}, "MountingHole:MountingHole_2.1mm", note="Agujero de herramienta del jig (diámetro a confirmar)"),
    ], ["Área libre para la etiqueta con número de serie y QR: se reserva en la placa"]),
    Group("Fijación de la placa", [
        part("MountingHole_Pad", "M2 a GND", {"1": "GND"}, M2_HOLE, note=f"Tornillo de la placa en {xy}: poste de la tapa inferior"
             " (pod-v0-ubicacion-y-carcasa.md, sección 4)") for xy in ("(6; 8)", "(44; 8)", "(24; 66)")
    ], ["Tres tornillos M2 en triángulo, metalizados a GND; ubicados en la placa (contorno con muescas en las esquinas)"]),
])

# ---------------------------------------------------------------------------
sensors = Sheet("sensors", "Pod v0: sensors",
                "IMU LSM6DSV32X (+ ICM-42688-P sin montar), barómetro BMP581 (+ DPS368 sin montar), Hall DRV5032FA", 400, [
    Group("IMU LSM6DSV32X", [
        part("LSM6DSV32XTR", "LSM6DSV32X", {"14": "SENS_MOSI", "13": "SENS_SCK", "12": "IMU_CS", "11": NC, "10": NC,
                                            "9": "IMU_INT2", "8": "VREG", "7": "GND", "6": "GND", "5": "VREG", "4": "IMU_INT1",
                                            "3": "GND", "2": "GND", "1": "SENS_MISO"},
             POD + "LGA-14_L3.0-W2.5-P0.50-TL", mpn="LSM6DSV32XTR", lcsc="C22461202", manufacturer="STMicroelectronics",
             note="±32 g de doble canal (DS13511 Rev 2). SPI de 4 hilos en el SPIM1; SDx/SCx (I2C maestro) a GND y OCS_Aux/SDO_Aux "
                  "sin conectar (tabla 2). Pin a pin con la LSM6DSV320X/80X/16X (mismo LGA-14L)"),
        C("100n", "VREG"), C("100n", "VREG"),
    ], ["Cerca del centro del pod"]),
    Group("ICM-42688-P (sin montar)", [
        part("ICM-42688-P", "ICM-42688-P", {"8": "VREG", "5": "VREG", "6": "GND", "4": "ICM_INT1", "9": NC, "12": "ICM_CS",
                                            "13": "SENS_SCK", "14": "SENS_MOSI", "1": "SENS_MISO",
                                            "7": "GND", "2": NC, "3": NC, "10": NC, "11": NC},
             "Package_LGA:LGA-14_3x2.5mm_P0.5mm_LayoutBorder3x4y", dnp=True, mpn="ICM-42688-P", lcsc="C1850418", manufacturer="TDK InvenSense",
             note="Pines según la tabla 9 de DS-000347 rev. 1.2 (pin 7 RESV a GND); el LGA-14 genérico de KiCad coincide con el paquete (p.54-55)"),
        R0("IMU_CS", "ICM_CS", dnp=True, note="CS compartido con el LSM6DSV32X"),
        R0("ICM_INT1", "IMU_INT1", dnp=True, note="INT1 compartida con el LSM6DSV32X"),
        C("100n", "VREG", dnp=True),
    ]),
    Group("Barómetro BMP581", [
        part("BMP581", "BMP581", {"1": "VREG", "10": "VREG", "3": "GND", "8": "GND", "9": "GND", "2": "I2C_SCL", "4": "I2C_SDA",
                                  "5": "BARO_SDO", "6": "BARO_CSB", "7": "BARO_INT_B"},
             POD + "LGA-10_L2.0-W2.0-P0.50-TL_BMP581", mpn="BMP581", lcsc="C5362283", manufacturer="Bosch",
             note="Junto a la ventilación con membrana de ePTFE, lejos del buck-boost y del cargador"),
        R0("BARO_SDO", "VREG", note="SDO a VDDIO: dirección 0x47"),
        R0("BARO_SDO", "GND", dnp=True, note="SDO a GND: dirección 0x46"),
        R0("BARO_CSB", "VREG", note="CSB a VDDIO: I2C (en bajo al encender queda en SPI o I3C)"),
        R0("BARO_INT_B", "BARO_INT", note="INT del BMP581 a BARO_INT (P1.12)"),
        C("100n", "VREG"), C("100n", "VREG"),
    ]),
    Group("DPS368 (sin montar)", [
        part("DPS368XTSA1", "DPS368", {"1": "GND", "7": "GND", "2": "VREG", "3": "I2C_SDA", "4": "I2C_SCL", "5": "DPS_SDO",
                                       "6": "VREG", "8": "VREG"},
             POD + "LGA-8_L2.5-W2.0-P0.65-TR_DPS368", dnp=True, mpn="DPS368XTSA1", lcsc="C3232508", manufacturer="Infineon",
             note="CSB a VDDIO (I2C); SDO es la interrupción en I2C y fija la dirección (0x77 en alto)"),
        R0("DPS_SDO", "BARO_INT", dnp=True, note="Interrupción del DPS368 a BARO_INT"),
        C("100n", "VREG", dnp=True),
    ]),
    Group("Hall del chaleco DRV5032FA", [
        part("DRV5032FBDBZR", "DRV5032FA", {"1": "VREG", "2": "HALL_OUT", "3": "GND"},
             POD + "SOT-23_L2.9-W1.3-P1.90-LS2.4-BR", mpn="DRV5032FADBZR", lcsc="C140921", manufacturer="Texas Instruments",
             note="Omnipolar, push-pull, 20 Hz, 1,6 µA; en la cara que apoya contra el bolsillo, lejos de los pads y sus imanes. "
                  "La FB (5 Hz, 0,69 µA) sin stock el 09/11/2026: alternativa aprobada cuando vuelva (misma hoja, pines y símbolo)"),
        R("47k", "HALL_OUT", "HALL_INT", note="Serie de 10–100 kΩ (valor no verificado): protege el pad NFC antes de escribir NFCPINS"),
        C("100n", "VREG"),
    ]),
], retired=("U403", "C404", "R403"))  # ADXL372, its capacitor and its 0 Ω to IMU_INT2: out of the v0 (14/11/2026)

# ---------------------------------------------------------------------------
storage = Sheet("storage", "Pod v0: storage", "NAND W25N02KV en el SPIM3, con load switch sin montar", 500, [
    Group("NAND W25N02KV", [
        part("W25N02KVZEIR", "W25N02KVZEIR", {"1": "NAND_CS", "2": "NAND_MISO", "3": "NAND_WP", "4": "GND", "5": "NAND_MOSI",
                                              "6": "NAND_SCK", "7": "NAND_HOLD", "8": "VCC_NAND", "9": "GND"},
             POD + "WSON-8_L8.0-W6.0-P1.27-TL-EP-1", mpn="W25N02KVZEIR", lcsc="C3010298", manufacturer="Winbond",
             note="2 Gbit, unas 8 sesiones de 3 h; W25N04KVZEIR (C6750381, 4 Gbit) en el mismo lugar para una variante "
                  "de más capacidad (mismos pines según las hojas de Winbond)"),
        R("22", "NAND_SCK_MCU", "NAND_SCK", note="Serie de 22–33 Ω en el reloj de 32 MHz, a ajustar"),
        R("10k", "NAND_WP", "VCC_NAND", note="Pull-up al riel de la NAND, nunca a VREG"),
        R("10k", "NAND_HOLD", "VCC_NAND"),
        R("100k", "NAND_CS", "VCC_NAND"),
        C("100n", "VCC_NAND"), C("1u", "VCC_NAND"),
        TP("VCC_NAND"),
    ]),
    Group("Load switch de la NAND (sin montar)", [
        part("TPS22919", "TPS22919", {"1": "VREG", "3": "NAND_SW_ON", "4": NC, "5": "VCC_NAND", "6": "VCC_NAND", "2": "GND"},
             SC70_6, dnp=True, mpn="TPS22919DCKR", lcsc="C2149796", manufacturer="Texas Instruments",
             note="Solo si el reposo de la NAND pesa en el banco. QOD (pin 5) atado a VOUT"),
        R0("VREG", "VCC_NAND", note="Puente del load switch, montado"),
        R0("NAND_SW_ON", "VREG", note="EN al riel de entrada, montado"),
        R0("NAND_SW_ON", "NAND_EN", dnp=True, note="EN desde NAND_EN en P1.03"),
        R("100k", "NAND_EN", "GND", dnp=True, note="Pull-down de NAND_EN: montarlo junto con el load switch"),
        FLAG("VCC_NAND"),
    ]),
])

# ---------------------------------------------------------------------------
uwb = Sheet("uwb", "Pod v0: uwb", "Puntos de prueba para un DWM3000EVB de banco (B-911); el DWM3000 salió de la placa", 700, [
    Group("Puntos de prueba para el DWM3000EVB (banco)", [
        TP("UWB_CS"), TP("UWB_IRQ"), TP("UWB_RST"), TP("UWB_WAKEUP"),
        TP("SENS_SCK"), TP("SENS_MOSI"), TP("SENS_MISO"), TP("VREG"), TP("GND"),
    ], ["El DWM3000 salió de la v0 el 15/11/2026 (ADR 0105): el banco de UWB (B-911) cablea un Qorvo DWM3000EVB a estos "
        "puntos, en el bus de sensores (SPIM1) con la IMU",
        "Cables cortos y el SPI más lento mientras el EVB esté colgado (a ajustar en el banco); niveles de E/S del EVB a verificar con su hoja (VREG es 3,4 V)"]),
], retired=("U701", "R701", "R702", "C701", "C702", "TP701"))  # DWM3000 and its parts: out of the v0 (15/11/2026)

# ---------------------------------------------------------------------------
usb_dock = Sheet("usb_dock", "Pod v0: usb_dock", "Pads de la base (VBUS, D+, D−, GND, DETECT), switch de entrada con OVP y ESD", 600, [
    Group("Pads de la base", [
        *[part("Pogo", f"Resorte {label}", {"1": net}, POD + "SameSky_CPG-03-SMT-TR_Pogo_D2.1mm", mpn="CPG-03-SMT-TR",
               manufacturer="Same Sky",
               note=(f"Resorte del inserto de contactos (cara de abajo), {label}: pogo pin de 2,5 mm de alto de trabajo que "
                     "apoya en el pin de oro duro de la tapa; D+, D-, GND, DETECT y VBUS de izquierda a derecha, a 3,5 mm de "
                     "paso (pod-v0-ubicacion-y-carcasa.md, sección 6). Elegido el 29/11/2026"))
          for label, net in (("D+", "DOCK_D_P"), ("D-", "DOCK_D_N"), ("GND", "GND"), ("DETECT", "DOCK_DET"), ("VBUS", "VBUS_PAD"))],
        R("10k", "DOCK_DET", "GND", note="DETECT a GND: la base habilita VBUS solo con un pod asentado (valor a definir)"),
        ESD("SMF12CA", "VBUS_PAD", SOD123F, mpn="SMF12CA", lcsc="C1851360", manufacturer="Littelfuse",
            note="TVS bidireccional de 12 V de stand-off (13,3 V de ruptura mínima, engrape de 19,9 V a 10,1 A, 200 W con 10/1000 µs): con VBUS "
                 "invertido no conduce y el eFuse bloquea hasta −15 V (SLVSFC9C 7.3.1). Antes SMF12A unidireccional, que conducía en "
                 "directa con la polaridad invertida (04/12/2026)"),
        ESD("PESD5V0S1BL", "DOCK_DET", mpn="PESD5V0S1BL,315", lcsc="C84374", manufacturer="Nexperia",
            note="ESD bidireccional de 5 V de DETECT (SOD-882)"),
        part("TPD2E2U06", "TPD2E2U06", {"3": "DOCK_D_P", "5": "DOCK_D_N", "4": "GND", "1": NC, "2": NC},
             "Package_TO_SOT_SMD:Texas_R-PDSO-N5_DRL-5", mpn="TPD2E2U06DRLR", lcsc="C1972959", manufacturer="Texas Instruments",
             note="ESD de 2 líneas sin pin de VBUS para D+/D− (1,5 pF típicos, 1,9 pF máx., 5,5 V; IEC 61000-4-2 ±25 kV por "
                  "contacto y ±30 kV por aire, SLLSEG9C): D+ toca IO1 (pad 3) y D− IO2 (pad 5), cada una por su lado de afuera, "
                  "así no queda nada entre las dos líneas que necesite salida. NC 1 y 2 sin conectar. VBUS la protegen el TVS y el switch de entrada"),
        FLAG("VBUS_PAD"),
    ], ["Objetivo IEC 61000-4-2: ±8 kV por contacto y ±15 kV por aire en los pads. El ESD de D+/D− (TPD2E2U06) da ±25 kV "
        "por contacto y ±30 kV por aire (SLLSEG9C); los de VBUS (SMF12CA) y DETECT (PESD5V0S1BL), a confirmar con su hoja. "
        "Lo verifica la precompatibilidad de ESD (prueba 8 de pod-v0.md)"]),
    Group("Switch de entrada de VBUS (TPS259470A)", [
        part("TPS259470", "TPS259470A", {"5": "VBUS_PAD", "1": "VIN_EN", "2": "VIN_OVLO", "8": "GND", "6": "VBUS",
                                         "9": "EF_ILM", "7": "EF_DVDT", "10": NC, "3": NC, "4": NC},
             POD + "Texas_RPW0010A_VQFN-HR-10_2x2mm_P0.45mm", mpn="TPS259470ARPWR", lcsc="C3662799",
             manufacturer="Texas Instruments",
             note="OVLO ajustable con reintento automático. AUXOFF, FLT e ITIMER sin conectar (ITIMER abierto: respuesta más rápida)"),
        R("374k 1%", "VBUS_PAD", "VIN_EN", note="UVLO de 1,20 V × (1 + 374/162) ≈ 4,0 V; TI pide ≥ 350 kΩ arriba"),
        R("162k 1%", "VIN_EN", "GND"),
        R("374k 1%", "VBUS_PAD", "VIN_OVLO", note="Divisor del OVLO (ver la de abajo)"),
        R("105k 1%", "VIN_OVLO", "GND", note="OVLO de 1,20 V × (1 + 374/105) ≈ 5,47 V: 5,31–5,67 V en el peor caso, "
            "bajo los 5,8 V máximos del VBUS del nRF"),
        R("3.32k 1%", "EF_ILM", "GND", note="Límite de 0,85–1,15 A"),
        C("DNP", "EF_DVDT", dnp=True, note="Rampa de salida más lenta (abierto: la más rápida)"),
        C("1u 25V", "VBUS_PAD", footprint=C0603),
        R0("VBUS_PAD", "VBUS", dnp=True, note="Puente del switch de entrada"),
        TP("VBUS"),
    ]),
    Group("USB D+/D−", [
        R0("DOCK_D_P", "USB_D_P", note="D+ al nRF"),
        R0("DOCK_D_N", "USB_D_N", note="D− al nRF"),
    ]),
])

SHEETS = [power, gnss_rf, mcu_radio, sensors, storage, usb_dock, uwb]

catalogo.completar(SHEETS)
