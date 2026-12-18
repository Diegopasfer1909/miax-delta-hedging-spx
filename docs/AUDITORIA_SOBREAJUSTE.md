# Auditoría anti-sobreajuste · Opción A, Combinada y `L3b2`

Resumen de las pruebas que se hicieron para comprobar que la mejora de $M$ sobre `v5` no es un artefacto de haber elegido, entre muchas variantes, la que mejor sale en la práctica 2024–2025. Todas las cifras proceden de los ocho CSV `sobreajuste_*.csv` de [`resultados/investigacion_m/`](../resultados/investigacion_m/); la certificación de Sprint 3 está en [`INFORME_INVESTIGACION_M.md`](INFORME_INVESTIGACION_M.md).

Motor oficial sin modificar: `COSTE_BPS = 2,5 pb`, `Q_DIV = 0,012` (1,2 %), `MULT = 100`. Las tres estrategias son causales y pasan las pruebas de humo con `FALLOS_BLINDAJE == 0`.

> **Qué es y qué no es esta auditoría.** Con un solo recorrido de 495 días y una crisis (abril de 2025) que concentra buena parte de la mejora, ninguna prueba equivale a una validación independiente. Los mercados externos y las superficies ya se habían mirado al elegir entre finalistas. Las pruebas sirven para **descartar mecanismos frágiles** (como `L3f_z30_step100`), no para garantizar el rendimiento fuera de muestra.

---

## 1. Escalera teórica de $M$

| Paso | $M$ | Qué se añade |
|---|---:|---|
| `Baseline` | 0,0000 | Delta de cierre con IV plana del 18 % |
| IV por opción | 0,5620 | Se invierte Black–Scholes para cada prima (recoge el *smile*) |
| $\Delta_{\rm MV}$ | 0,6857 | Delta de mínima varianza: $\Delta - k\cdot 100\cdot\text{vega}/S$ con $k = 0{,}20$ |
| WW | 0,9039 | Banda de no-rebalanceo de Whalley–Wilmott, $h_{WW}=(1{,}5\,c\,S\,\Gamma^2/\lambda)^{1/3}$ |
| `v5` | 0,9538 | Banda $\max(h_{WW}, h_{RV})$ para no rotar cuando las gammas se compensan |
| Opción A | 1,0295 | `v5` + cortacircuitos intradía de *short gamma* (3 disparos en la práctica) |
| Combinada (`Combo_L2c150_L3d`) | 1,0435 | $k(T)$ por plazo al cierre + segundo medio paso intradía con banda |
| `L3b2` (`L3b2_prog_030`) | 1,0533 | Un disparo, con paso progresivo según la gravedad de la cola |

Las cifras de IV por opción, $\Delta_{\rm MV}$ y WW proceden de la chuleta de defensa y del notebook unificado; de `v5` en adelante salen de `sprint3_finalistas_resumen.csv` y de `sobreajuste_cscv_estrategias.csv` (columna `M_total`).

---

## 2. Las seis pruebas

El rival de referencia es `L3f_z30_step100` ($M = 1{,}1702$ en la práctica), la variante que más sube $M$ y que se descarta tras la auditoría.

### 2.1 CSCV / PBO (`sobreajuste_cscv_resumen.csv`, `sobreajuste_cscv_estrategias.csv`)

Se parte la serie en $S$ bloques y se mide con qué frecuencia el ganador dentro de muestra queda en la mitad inferior fuera de muestra (PBO). Se usan dos universos de estrategias (21 y 11 candidatas) y dos particiones ($S = 8$ con 70 particiones y $S = 10$ con 252).

| Universo | $S$ | PBO | Ganador dentro de muestra |
|---|---:|---:|---|
| completo (21) | 8 | 0,886 | `L3f_z30_step100` |
| defendible (11) | 8 | 0,786 | `L4a_asim_gpos_115` |
| completo (21) | 10 | 0,782 | `L3f_z30_step100` |
| defendible (11) | 10 | 0,865 | `L3b2_prog_030` |

**Lectura.** El PBO del **selector** (elegir el máximo dentro de muestra) está entre el **78 % y el 89 %**: elegir por $M$ de la práctica es un mal procedimiento. Pero eso no dice nada de una regla **fijada de antemano**. Fijando cada regla y midiendo la fracción de particiones fuera de muestra en las que supera estrictamente a `v5`:

| Estrategia | Victorias OOS vs `v5` ($S = 10$) | Victorias OOS ($S = 8$) | Rango percentil OOS medio ($S = 10$) |
|---|---:|---:|---:|
| Opción A | 50,0 % | 50,0 % | 0,443 |
| **Combinada** | **98,4 %** | **100 %** | **0,679** |
| `L3b2` | 50,8 % | 50,0 % | 0,530 |
| `L3f_z30_step100` | 52,4 % | 50,0 % | 0,589 |

La Combinada gana en 248 de 252 particiones y es la única que lidera de forma consistente. A y `L3b2` ganan solo en torno a la mitad de las particiones: fuera del episodio de abril no mejoran a `v5` (sin abril sus $M$ coinciden con los de `v5` hasta el cuarto decimal, §2.2). Las particiones se solapan, así que no equivalen a 252 crisis independientes.

### 2.2 LODO de abril y ratios de borde (`sobreajuste_lodo_abril.csv`, `sobreajuste_bordes_abril.csv`)

**Dejar un día fuera.** Se retira el P&L y el coste de una fecha de abril de 2025 y se recalcula $M$ (desviación muestral sobre los días restantes).

| Corte | `v5` | A | Combinada | `L3b2` | `L3f` |
|---|---:|---:|---:|---:|---:|
| Total | 0,9538 | 1,0295 | 1,0435 | 1,0533 | 1,1702 |
| Sin abril | 0,8041 | 0,8040 | 0,8119 | 0,8040 | 0,8040 |
| Sin el 4 abr | 0,9284 | 0,9258 | 0,9349 | 0,9193 | 1,0010 |
| Sin el 10 abr | 0,9025 | 0,9819 | 0,9994 | 1,0069 | 1,0483 |

- Sin abril entero, **A y `L3b2` quedan en `v5`** (diferencias de $-6\cdot10^{-5}$ y $-9\cdot10^{-5}$) y `L3f` también ($-1{,}3\cdot10^{-4}$). Solo la Combinada mantiene una mejora visible (+0,0078).
- Quitando de uno en uno los siete días del 2 al 10 de abril, la Combinada mejora a `v5` en **7 de 7** cortes; A y `L3b2` en 6 de 7 (los dos empeoran quitando el 4 abr, en $-0{,}0025$ y $-0{,}0091$).

**Ratio de borde (desvío al cierre / semianchura de banda; por encima de 1 se rebalancea).**

| Fecha | `v5` | A | Combinada | `L3b2` | `L3f_z30_step100` |
|---|---:|---:|---:|---:|---:|
| 3 abr | 2,714 | 1,869 | 1,870 | 1,390 | 1,025 |
| 4 abr | 3,453 | 2,205 | 1,112 | 1,672 | 0,947 |
| **9 abr** | 3,899 | **2,425** | **2,425** | **1,542** | **0,939** |

El 9 de abril A, la Combinada y `L3b2` quedan **claramente fuera de la banda** (2,425 / 2,425 / 1,542) y rebalancean. `L3f_z30_step100` queda **dentro** (0,939), no opera y arrastra a la jornada siguiente una posición distinta (−2.204 frente a −2.077 unidades). El 10 de abril aporta ≈ 70 % del salto de `L3f` (+0,0771 de 0,1108, `sprint3_aportes.csv`): es el **espejismo** de una decisión de «no operar» que cae por una fracción de banda, no una señal robusta. Esto descarta ese mecanismo concreto para las otras tres, sin garantizar robustez universal.

### 2.3 Ruido en la IV (`sobreajuste_ruido_iv.csv`)

Se perturba la IV implícita de cada prima con ruido gaussiano de desviación 0,10 y 0,25 puntos de volatilidad (`sigma_ruido` = 0,001 y 0,0025), 20 semillas por nivel, y se compara $\Delta M$ frente a `v5` **con el mismo ruido**.

| Ruido | Estrategia | Victorias vs `v5` | $\overline{\Delta M}$ | $\sigma(\Delta M)$ | $\Delta M$ mínimo |
|---:|---|---:|---:|---:|---:|
| 0,10 pt | A | 20/20 | 0,0749 | 0,0046 | 0,0622 |
| 0,10 pt | Combinada | 20/20 | 0,0887 | 0,0052 | 0,0747 |
| 0,10 pt | `L3b2` | 20/20 | 0,0988 | 0,0064 | 0,0826 |
| 0,10 pt | `L3f` | 20/20 | 0,1941 | 0,0471 | 0,0853 |
| 0,25 pt | A | 20/20 | 0,0712 | 0,0083 | 0,0567 |
| 0,25 pt | Combinada | 20/20 | 0,0839 | 0,0096 | 0,0661 |
| 0,25 pt | `L3b2` | 20/20 | 0,0941 | **0,0127** | 0,0710 |
| 0,25 pt | `L3f` | 20/20 | 0,1411 | **0,0629** | 0,0666 |

Las tres elegidas ganan en 20 de 20 semillas con $\sigma(\Delta M) \le 0{,}0127$. `L3f` también gana siempre, pero su dispersión es entre 5 y 10 veces mayor: una mejora que depende de la semilla es la huella de una regla que vive de un solo día.

### 2.4 Retraso de una hora (`sobreajuste_jitter_hora.csv`)

Se retrasa una hora la ejecución intradía (orden firme, revalorada en la barra siguiente).

| Conjunto | `v5` | A | Combinada | `L3b2` | `L3f` |
|---|---:|---:|---:|---:|---:|
| Práctica 24–25 | 0,9538 | 1,0160 | 1,0062 | 1,0429 | 1,0658 |
| Surf 2018 | 1,6477 | 1,5942 | 1,5603 | 1,5961 | 1,5257 |
| Surf 2020 | 2,2884 | 2,2505 | 2,1992 | **2,3141** | 2,2913 |

En la práctica las tres siguen por encima de `v5`. **En cascadas rápidas (2018) las tres caen por debajo de `v5`**, y en 2020 solo `L3b2` resiste. Es un límite real: la ventaja intradía depende de actuar en la hora de la señal.

### 2.5 Mesetas y externos vírgenes (`sobreajuste_mesetas.csv`)

Se barren los parámetros alrededor del valor elegido (`Z_TAIL`, `STEP_INTRA`, `MULT_BAND_INTRA` en A; `C_K`, `K_CAP` en la Combinada; `Z_TAIL`, `SLOPE_STEP` en `L3b2`) y se mide $M$ en nueve conjuntos.

| Estrategia | Puntos de rejilla | $M$ práctica (mín–máx) | Práctica ≥ `v5` | Sin abril ≥ `v5` |
|---|---:|---|---:|---:|
| A | 11 | 0,9720 – 1,0421 | 100 % | 0 % |
| Combinada | 8 | 1,0323 – 1,0437 | 100 % | 62 % |
| `L3b2` | 18 | 0,9793 – 1,0600 | 100 % | 0 % |

**Externos vírgenes** (`SPX 2023`, `SPY 2023`, `SPXW 2022`):

- A y `L3b2` (solo se barrieron `SPX 2023` y `SPY 2023`) dan en **toda la rejilla** exactamente el valor de `v5` (2,6290 y 1,7835): no operan intradía fuera de la crisis y no dañan.
- La Combinada **sube** en el punto elegido (2,6494 y 1,8008) y no cae por debajo de `v5` en el 75 % (`SPX 2023`) y el 88 % (`SPY 2023`, `SPXW 2022`) de la rejilla; el peor punto baja a 2,5447 y 1,7582 (`SPXW 2022` spy: 0,0102 frente a 0,0410).

**Aviso sobre las mesetas.** Con `Z_TAIL = 2,25` (umbral más bajo) A y `L3b2` pierden casi toda la mejora en la práctica (A: 0,972–0,993; `L3b2`: 0,979–0,993) y sin abril caen muy por debajo de `v5` (hasta 0,676). En `solo_puts` con `Z_TAIL = 2,5`, elevar `SLOPE_STEP` de 0,30 a 0,40 baja `L3b2` de 1,8179 a 1,4832. La sensibilidad impide extrapolar el mejor resultado de la práctica. Estos externos ya se habían usado al elegir finalistas: son «vírgenes» solo respecto al ajuste de parámetros.

### 2.6 Placebos causales (`sobreajuste_placebos.csv`)

1. **Disparos aleatorios.** Tres disparos intradía en días aleatorios de la práctica (hora entre 11 y 15, fuera de abril de 2025), sin condición de señal, 30 semillas: $M$ media **0,9491** (desv. 0,0085; máx. 0,9592; solo 9 de 30 superan a `v5` = 0,9538). La mejora de A (1,0295) no sale de «disparar» por disparar.
2. **$k(T)$ invertido** (Combinada con la pendiente por plazo al revés):

| Conjunto | Combinada | $k(T)$ invertido |
|---|---:|---:|
| Práctica 24–25 total | 1,0435 | 1,0160 |
| Práctica sin abril | 0,8119 | 0,7766 |
| Práctica 2024 | 0,8314 | 0,7939 |
| `solo_anuales` | 0,5151 | 0,4740 |
| `SPX 2023` | 2,6494 | 2,6283 |
| `SPY 2023` | 1,8008 | 1,7859 |

   Invertir la dirección empeora todos los cortes: el efecto va en el sentido económico esperado.

3. **Filtro $\Gamma < 0$.** Quitar el filtro no cambia nada en la práctica ni en `Surf 2018/2020` (la cartera es *short gamma*, el filtro nunca actúa). En carteras con gamma positiva (`solo_calls`, `signos_invertidos`) quitarlo **sube** $M$ (p. ej. `signos_invertidos`: 0,9437 → 1,0181 en A, 1,0321 en la Combinada, 1,0412 en `L3b2`), (interpretación: cubrir también las subidas recorta ganancias y reduce varianza). Se conserva el filtro porque el objetivo es limitar pérdidas convexas. En la práctica no es la fuente del resultado: la mejora no depende de él.

---

## 3. Descarte de `L3f_z30_step100`

$M = 1{,}1702$ en la práctica, la más alta. Se descarta porque:

- Cerca del 70 % de su salto depende de quedar dentro de banda el 9 de abril (ratio 0,939) y de lo que ocurre el 10.
- Sin abril no mejora a `v5` (0,8040 frente a 0,8041); el LODO la hace caer un 36,6 % frente a su total.
- En `Surf 2018` baja a 1,4771 (`v5`: 1,6477).
- Con ruido de IV su $\sigma(\Delta M)$ es 0,0471 y 0,0629, de 5 a 10 veces la de las elegidas.
- Con el selector (§2.1) es la elegida dentro de muestra en 126 de las 252 particiones $S = 10$ del universo completo (35 de 70 con $S = 8$), pero fijada de antemano solo supera a `v5` fuera de muestra en el 52,4 % de ellas: el patrón de un ganador sobreajustado.

---

## 4. Límites de cada opción y por qué `OPCION_ACTIVA = 'combo'`

| | Opción A | **Combinada** | `L3b2` |
|---|---|---|---|
| $M$ práctica | 1,0295 | 1,0435 | 1,0533 |
| $M$ sin abril | 0,8040 (= `v5`) | **0,8119** | 0,8040 (= `v5`) |
| Victorias OOS (CSCV $S=10$) | 50,0 % | **98,4 %** | 50,8 % |
| Externos (SPX 23 / SPY 23) | = `v5` | **mejora** (2,649 / 1,801) | = `v5` |
| Peor escenario adversarial (error vs `v5`) | +1,58 % | +1,95 % | +1,78 % |
| 2018 / 2020 | 1,7325 / **2,5066** | 1,7212 / 2,4588 | 1,7484 / 2,4375 |

**Límites transparentes**

- **Opción A.** Toda su mejora vive en abril de 2025 (tres disparos); sin abril equivale a `v5`. Es la más simple y no empeora ningún externo, pero no aporta evidencia independiente.
- **Combinada.** Cede en `solo_calls` (1,5763 frente a 1,5952) y en las dos superficies de crisis frente a A (2018 y 2020). Su peor escenario adversarial queda a 0,045 puntos porcentuales del límite del 2 %. Tiene más parámetros (`C_K`, `K_CAP`, segundo disparo) y es la que más ventaja pierde con un retraso de una hora (§2.4). Con `C_K = 0,125` el peor adversarial sube a 2,4769 %.
- **`L3b2`.** Es la de mejor $M$ oficial (la que minimiza el error en la práctica) y supera o iguala a `v5` en las seis composiciones, pero **su ventaja depende más de una jornada**: sin abril es igual que `v5` y sin el 4 de abril queda por debajo (0,9193 frente a 0,9284). Pierde 0,0691 en 2020 frente a A y es sensible a `SLOPE_STEP` (con 0,15, $M$ = 1,0421 < 1,05; ver también §2.5).

**Decisión por defecto.** El notebook deja `OPCION_ACTIVA = 'combo'` porque es la única de las tres con (i) mejora visible fuera de abril, (ii) victorias en casi todas las particiones fuera de muestra y (iii) mejora en los dos externos con datos de 2023. Cuesta 0,0098 de $M$ frente a `L3b2` en la práctica oficial (1,0435 frente a 1,0533), a cambio de depender menos de una sola jornada. Quien priorice $M$ oficial y acepte esa dependencia puede cambiar a `'L3b2'`; la opción más simple es `'A'`. Las tres incluyen el blindaje (`FALLOS_BLINDAJE == 0`, invarianza exacta ante `×0,3` y `×3` de la cartera con diferencia `< 1e-13`, reinicio exacto de caché).

---

## 5. Archivos

| Archivo | Contenido |
|---|---|
| `sobreajuste_cscv_resumen.csv`, `sobreajuste_cscv_estrategias.csv` | CSCV / PBO por universo y por estrategia |
| `sobreajuste_lodo_abril.csv` | $M$ al retirar cada día de abril de 2025 |
| `sobreajuste_bordes_abril.csv` | Desvío, banda y ratio al cierre del 2 al 11 de abril |
| `sobreajuste_ruido_iv.csv` | Ruido en la IV (20 semillas por nivel) |
| `sobreajuste_jitter_hora.csv` | Retraso de una hora de la ejecución intradía |
| `sobreajuste_mesetas.csv` | Rejilla de parámetros en nueve conjuntos |
| `sobreajuste_placebos.csv` | Disparos aleatorios, $k(T)$ invertido, sin filtro $\Gamma<0$ |
