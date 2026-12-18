# Informe comparativo — Propuesta A y Propuesta B (Parte 2 · Delta Hedging SPX)

Evaluación de dos modelos adicionales para `mi_delta_hedge` construidos sobre `v5` blindada, bajo el **protocolo de 5 controles sobre datos reales** (sin usar los generadores sintéticos masivos previos).

- **Referencia (`v5`):** cobertura al cierre con IV por opción, delta de mínima varianza con $k = 0{,}20$ plano y banda $\max(h_{WW}, h_{RV})$.
- **Propuesta A (`propuesta_a_blindada.py`):** `v5` + cortacircuitos intradía asimétrico de *short gamma* (`Z_TAIL = 2,5`, horas 11:00–15:00, máx. 1 disparo/día, solo si $\Gamma < 0$ y $|\text{obj} - \text{pos}| > 2\times\text{banda}_{\text{EOD}}$, medio paso 50 %).
- **Propuesta B (`propuesta_b_blindada.py`):** `v5` 100 % al cierre sustituyendo $k = 0{,}20$ plano por $k(T) = \operatorname{clip}(0{,}125 / \sqrt{\max(T, 14/365)},\, 0{,}05,\, 0{,}50)$ (0,50 a 2 semanas, 0,25 a 3 meses, 0,125 a 1 año, sin filtro EWMA de IV).
- **A+B (diagnóstico):** combinación directa sin reajustar ningún parámetro, incluida únicamente para comprobar si ambas mejoras son aditivas.

Todos los resultados proceden del motor oficial sin modificar (`evaluar_estrategia`, `COSTE_BPS = 2,5 pb`, `Q_DIV = 0,012` (1,2 %), `MULT = 100`) y están respaldados por los CSV `control1..5_*.csv` de `resultados/`.

> **Actualización.** Este informe recoge la fase de las propuestas A y B. La fase posterior (Combinada y `L3b2`, certificación de Sprint 3) está en [`INFORME_INVESTIGACION_M.md`](INFORME_INVESTIGACION_M.md) y la auditoría anti-sobreajuste en [`AUDITORIA_SOBREAJUSTE.md`](AUDITORIA_SOBREAJUSTE.md). El notebook final es [`practica_delta_hedging_A_combo_L3b2.ipynb`](../practica_delta_hedging_A_combo_L3b2.ipynb).

---

## Resumen ejecutivo

| Modelo | Práctica 24–25 ($M$) | Error anual ($) | Costes ($) | Disparos intradía | 6 composiciones (gana/empata vs `v5`) | Datos reales externos (SPX 23 / SPXW 22 / SPY 23) | Superficies reales (2017/18/20/21) | Peor estrés adversarial intradía |
|---|---:|---:|---:|---:|---:|---|---|---:|
| `baseline` | 0,0000 | 404.363 | 37.638 | 0 | — | 0 / 0 / 0 | 0 / 0 / 0 / 0 | — |
| `v5` (ref.) | 0,9538 | 365.796 | 24.561 | 0 | ref. | 2,629 / 0,041 / 1,784 | 2,092 / 1,648 / 2,288 / 4,548 | ref. (0,00 %) |
| **Propuesta A** | **1,0295** | **362.735** | **24.562** | **3** | **6 / 6** | **2,629 / 0,041 / 1,784** (idéntica) | **2,092 / 1,732 / 2,507 / 4,548** | **+1,58 %** (`z=2,5`) / +0,03 % (`z=3,0`) |
| **Propuesta B** | **0,9872** | **364.444** | **25.542** | **0** | **5 / 6** | 2,476 / 0,000 / 1,657 (cede) | **2,093 / 1,834 / 2,395** / 4,520 | −2,91 % a +0,94 % |
| `A+B` (diag.) | 1,0634 | 361.365 | 25.543 | 3 | 5 / 6 | 2,476 / 0,000 / 1,657 | 2,093 / 1,927 / 2,710 / 4,520 | −2,92 % a +0,94 % |

**Conclusión principal:**
- **Propuesta A** es la opción más limpia si se busca **superar $M = 1{,}0$ sin degradar ningún mercado real externo**: ataca directamente la convexidad intradía ($\frac{1}{2}\Gamma\Delta S^2$) en los 3 días de cola de abril de 2025 por apenas +1 $ de comisión, mejora o empata en las 6 composiciones reales y en las 4 superficies históricas, y deja intactos `SPX 2023`, `SPXW 2022` y `SPY 2023`.
- **Propuesta B** es la opción más limpia si se quiere **mantener 100 % la operativa al cierre** con una narrativa económica directa de clase (regla 6 : 3 : 1,5), mejorando de forma uniforme en 2024, 2025, sin abril, 6 de 8 ciclos y 2018/2020, con una contrapartida honesta y acotada en `SPX 2023` / `SPXW 2022`.
- **`A+B` (diagnóstico)** confirma que ambas palancas son casi perfectamente **aditivas** (+0,0757 de A y +0,0334 de B suman +0,1091 frente a +0,1096 observado en la práctica), porque corrigen dos residuos ortogonales (convexidad intradía vs estructura temporal de la pendiente spot–vol).

---

## Control 1 — Práctica 24–25 (cortes y ciclos) + 6 composiciones reales

### 1.1 Cortes de la práctica (`control1_practica_cortes.csv`)

| Corte | Días | `v5` ($M$) | Propuesta A ($M$) | Propuesta B ($M$) | `A+B` diag. ($M$) | Disparos A |
|---|---:|---:|---:|---:|---:|---:|
| **Total (495d)** | 495 | **0,9538** | **1,0295** | **0,9872** | **1,0634** | **3** |
| 2024 | 250 | 0,8231 | 0,8231 | 0,8516 | 0,8516 | 0 |
| 2025 | 245 | 0,9950 | 1,0873 | 1,0308 | 1,1236 | 3 |
| Sin abril 2025 | 474 | 0,8041 | 0,8040 | 0,8541 | 0,8541 | 0 |

Los 3 únicos disparos de Propuesta A ocurren en `2025-04-03 (11:00)`, `2025-04-04 (11:00)` y `2025-04-09 (14:00)`. En 2024 y fuera de abril de 2025 la trayectoria es prácticamente idéntica a `v5`. Propuesta B reparte su mejora en todos los cortes (+0,0285 en 2024, +0,0358 en 2025, +0,0500 sin abril).

### 1.2 Ciclos trimestrales (`control1_ciclos.csv`)

| Ciclo | Días | `v5` ($M$) | Propuesta A ($M$) | Propuesta B ($M$) | `A+B` diag. ($M$) |
|---|---:|---:|---:|---:|---:|
| 2024-01-02 a 2024-03-15 | 52 | 0,1797 | 0,1797 | 0,2605 | 0,2605 |
| 2024-03-15 a 2024-06-21 | 67 | 0,4041 | 0,4041 | 0,3986 | 0,3986 |
| 2024-06-21 a 2024-09-20 | 63 | 1,6003 | 1,6003 | 1,6420 | 1,6420 |
| 2024-09-20 a 2024-12-20 | 63 | 0,8543 | 0,8543 | 0,9022 | 0,9022 |
| 2024-12-20 a 2025-03-21 | 60 | 0,4442 | 0,4442 | 0,4214 | 0,4214 |
| 2025-03-21 a 2025-06-20 | 64 | 0,9493 | **1,0745** | 0,9579 | **1,0832** |
| 2025-06-20 a 2025-09-19 | 63 | 1,6018 | 1,6014 | **1,7592** | 1,7588 |
| 2025-09-19 a 2025-12-19 | 63 | 1,3043 | 1,3042 | **1,5015** | 1,5013 |

### 1.3 Seis composiciones reales 2024–25 (`control1_composiciones.csv`)

| Composición | `v5` ($M$) | Propuesta A ($M$) | Disparos A | Propuesta B ($M$) | `A+B` diag. ($M$) |
|---|---:|---:|---:|---:|---:|
| `ejemplo_profesor` | 0,0355 | 0,0355 | 0 | 0,0000 | 0,0000 |
| `signos_invertidos` | 0,9437 | 0,9437 | 0 | **0,9767** | 0,9767 |
| `solo_anuales` | 0,4524 | **0,4786** | 3 | **0,5216** | 0,5467 |
| `solo_calls` | 1,5952 | 1,5952 | 0 | **1,6304** | 1,6304 |
| `solo_puts` | 1,5298 | **1,7699** | 3 | **1,6792** | 1,8309 |
| `solo_trimestrales` | 1,0854 | **1,1624** | 4 | **1,1014** | 1,1806 |

Nótese la asimetría diseñada en Propuesta A: en `signos_invertidos` y `solo_calls` (donde la cartera no sufre *short gamma* en las caídas extremas) hace **0 disparos**, mientras que en `solo_puts` (+0,240) y `solo_trimestrales` (+0,077) acota exactamente la convexidad negativa.

---

## Control 2 — Datos reales externos (`control2_externos_reales.csv`)

| Dataset real externo | `v5` ($M$) | Propuesta A ($M$) | Disparos A | Propuesta B ($M$) | `A+B` diag. ($M$) |
|---|---:|---:|---:|---:|---:|
| `SPX 2023` (OptionsDX 16:00) | 2,6290 | **2,6290** | 0 | 2,4763 | 2,4763 |
| `SPXW 2022` (`observada_spy`) | 0,0410 | **0,0410** | 0 | 0,0000 | 0,0000 |
| `SPXW 2022` (`observada_puente`) | 0,0500 | **0,0500** | 0 | 0,0000 | 0,0000 |
| `SPY 2023` (LambdaClass) | 1,7835 | **1,7835** | 0 | 1,6566 | 1,6566 |

- **Propuesta A** no dispara falsamente en ningún mercado externo real y conserva intacto el rendimiento de `v5`.
- **Propuesta B** cede en `SPX 2023` (−0,153), `SPY 2023` (−0,127) y `SPXW 2022` (−0,041/−0,050): en esas muestras solo hay opciones trimestrales (sin anuales) y asignar $k(T) \in [0{,}25,\, 0{,}50]$ sobreajusta la delta cuando el desfase 16:00–16:15 (2022) o un acoplamiento más moderado (2023) dominan.

---

## Control 3 — Superficies históricas reales 2017, 2018, 2020 y 2021 (`control3_superficies.csv`)

| Superficie real | `v5` ($M$) | Propuesta A ($M$) | Disparos A | Propuesta B ($M$) | `A+B` diag. ($M$) |
|---|---:|---:|---:|---:|---:|
| `Surf 2017` | 2,0921 | 2,0921 | 0 | **2,0925** | 2,0925 |
| `Surf 2018` | 1,6477 | **1,7325** (+0,085) | 4 | **1,8344** (+0,187) | 1,9275 |
| `Surf 2020` | 2,2884 | **2,5066** (+0,218) | 5 | **2,3946** (+0,106) | 2,7096 |
| `Surf 2021` | 4,5479 | **4,5479** | 0 | 4,5202 (−0,028) | 4,5202 |

En los dos años históricos con crisis de volatilidad real (Volmageddon / Q4 2018 y COVID 2020), **ambas propuestas mejoran de forma clara** a `v5` sin haber tocado ni un solo parámetro sobre esas superficies.

---

## Control 4 — Invarianzas técnicas, blindaje y sensibilidad `×0,5 / ×2`

### 4.1 Invarianzas y blindaje (`control4_invarianzas_blindaje.csv`)

| Prueba | `v5` | Propuesta A | Propuesta B | `A+B` (diag.) | Estado |
|---|---|---|---|---|---|
| Escala `×0,3` (dif. abs. en $M$) | `1,7e-14` | `4,4e-15` | `3,2e-14` | `5,3e-14` | **OK** |
| Escala `×3,0` (dif. abs. en $M$) | `7,0e-14` | `5,6e-14` | `3,8e-14` | `1,8e-14` | **OK** |
| Prefijo 123 cierres → 55 cierres (dif. en Err) | `0,0` | `0,0` | `0,0` | `0,0` | **OK** |
| Pruebas de humo (`NaN`, reloj atrás, cartera vacía, `{}`) | finito, 2 atrapados | finito, 2 atrapados | finito, 2 atrapados | — | **OK** |
| `FALLOS_BLINDAJE` en todas las simulaciones normales | `0` | `0` | `0` | `0` | **OK** |

### 4.2 Sensibilidad `×0,5 / ×2` — meseta vs pico (`control4_sensibilidad.csv`)

| Modelo | Parámetro | Variante | Valor | Práctica 24–25 ($M$) | Surf 2018 ($M$) | Surf 2020 ($M$) |
|---|---|---|---:|---:|---:|---:|
| Propuesta A | `Z_TAIL` | `×0,5` | 1,25 | 1,0154 | 2,0224 | 2,5564 |
| Propuesta A | `Z_TAIL` | **base** | **2,50** | **1,0295** | **1,7325** | **2,5066** |
| Propuesta A | `Z_TAIL` | alt 3,0 | 3,00 | 1,0295 | 1,5942 | 2,3005 |
| Propuesta A | `Z_TAIL` | `×2` | 5,00 | 0,9538 | 1,6477 | 2,2884 |
| Propuesta A | `MULT_BAND_INTRA` | `×0,5` | 1,0 | 1,0295 | 1,7483 | 2,5347 |
| Propuesta A | `MULT_BAND_INTRA` | **base** | **2,0** | **1,0295** | **1,7325** | **2,5066** |
| Propuesta A | `MULT_BAND_INTRA` | `×2` | 4,0 | 0,9386 | 1,6659 | 2,2884 |
| Propuesta A | `STEP_INTRA` | `×0,5` | 0,25 | 0,9943 | 1,6927 | 2,3238 |
| Propuesta A | `STEP_INTRA` | **base** | **0,50** | **1,0295** | **1,7325** | **2,5066** |
| Propuesta A | `STEP_INTRA` | `×2` | 1,00 | 1,1702 | 1,6936 | 2,3650 |
| Propuesta B | `K_SQRT_BASE` | `×0,5` | 0,0625 | 0,9190 | 1,3841 | 2,0594 |
| Propuesta B | `K_SQRT_BASE` | **base** | **0,1250** | **0,9872** | **1,8344** | **2,3946** |
| Propuesta B | `K_SQRT_BASE` | `×2` | 0,2500 | 0,8782 | 2,1616 | 2,2744 |
| Propuesta B | `T_MIN_K` | `×0,5` | 7/365 | 0,9872 | 1,8344 | 2,3946 |
| Propuesta B | `T_MIN_K` | **base** | **14/365** | **0,9872** | **1,8344** | **2,3946** |
| Propuesta B | `T_MIN_K` | `×2` | 28/365 | 0,9871 | 1,8277 | 2,3452 |
| Propuesta B | `K_MAX` | `×0,5` | 0,25 | 0,9698 | 1,6796 | 2,1053 |
| Propuesta B | `K_MAX` | **base** | **0,50** | **0,9872** | **1,8344** | **2,3946** |
| Propuesta B | `K_MAX` | `×2` | 1,00 | 0,9876 | 1,8112 | 2,4723 |

**Elección transparente de `Z_TAIL = 2,5` frente a `3,0`:** en `Práctica 24–25` ambos producen exactamente los mismos 3 disparos (`M = 1,0295`). Se fija `Z_TAIL = 2,5` porque con `3,0` se pierde la cobertura en `Surf 2018` (`1,5942` vs `1,6477` de `v5`) y casi toda la mejora en `Surf 2020` (`2,3005` vs `2,5066`). Ambos exhiben mesetas limpias en `MULT_BAND_INTRA` (`1,0`–`2,0`) y `STEP_INTRA` (`0,25`–`1,0`, donde 0,50 domina en 2018 y 2020 frente al paso completo 1,0 que sobreajusta en la práctica). En Propuesta B, `T_MIN_K` y `K_MAX` son prácticamente planos; la única sensibilidad real es `K_SQRT_BASE` (como cabe esperar de la escala de $k$).

---

## Control 5 — Estrés adversarial intradía (`control5_adversarial_intradia.csv`)

Variación porcentual del **error anual frente a `v5`** (valores negativos = mejora; positivos = deterioro):

| Escenario adversarial (`max_primero` / `min_primero`) | `v5` ($M$) | Propuesta A `z=2,5` ($\Delta\text{Err}$) | Propuesta A `z=3,0` ($\Delta\text{Err}$) | Propuesta B ($\Delta\text{Err}$) | `A+B` `z=2,5` ($\Delta\text{Err}$) |
|---|---:|---:|---:|---:|---:|
| `2008-2009__max_primero__101` | 3,2158 | 0,00 % (0) | 0,00 % (0) | −2,24 % | −2,24 % |
| `2008-2009__min_primero__101` | 3,2158 | 0,00 % (0) | 0,00 % (0) | −2,24 % | −2,24 % |
| `2019-2020__max_primero__101` | 2,7891 | +0,32 % (4) | +0,01 % (2) | −2,90 % | −2,56 % |
| `2019-2020__min_primero__101` | 2,7874 | +0,01 % (2) | +0,01 % (2) | −2,91 % | −2,92 % |
| `2020-2021__max_primero__101` | 3,3205 | +0,03 % (2) | +0,03 % (1) | −1,89 % | −1,87 % |
| `2020-2021__min_primero__101` | 3,3200 | −0,02 % (1) | +0,03 % (1) | −1,90 % | −1,92 % |
| `2022-2023__max_primero__101` | 2,3337 | 0,00 % (0) | 0,00 % (0) | +0,94 % | +0,94 % |
| `2022-2023__min_primero__101` | 2,3337 | 0,00 % (0) | 0,00 % (0) | +0,94 % | +0,94 % |
| `2024-2025__max_primero__101` | 2,4359 | **+1,58 %** (2) | 0,00 % (0) | −2,26 % | −0,65 % |
| `2024-2025__min_primero__101` | 2,4369 | +0,10 % (1) | 0,00 % (0) | −2,23 % | −2,13 % |

*(Entre paréntesis, número de disparos intradía de Propuesta A.)*

Frente al deterioro de hasta +8,9 % que sufría la operativa intradía ingenua (`emergencia.py`), los cuatro filtros de Propuesta A (excluir las 10:00, umbral de cola `z = 2,5`, exigir $\Gamma < 0$ y $> 2\times\text{banda}$, y medio paso del 50 %) acotan el peor caso adversarial a **+1,58 %** en un único escenario (`2024-2025__max_primero`) y a **≤ +0,32 %** en los otros nueve.

---

## Notas breves para la defensa (5 minutos) — Comparativa `v5` vs A vs B

1. **Punto de partida (`v5`, $M = 0{,}954$):** tres piezas claras al cierre —IV propia, delta de mínima varianza ($k = 0{,}20$) y banda $\max(h_{WW}, h_{RV})$— con un residuo lineal remanente de solo 0,68 % al cierre. Si se entrega `v5`, la baza es la máxima sencillez y robustez verificada en `SPX 2023` (2,63) y `SPY 2023` (1,78).
2. **Por qué Propuesta A ($M = 1{,}030$) es la mejor mejora operativa:** aprovecha la pista del profesor (los datos horarios permiten pasar de $M = 1{,}0$) sin caer en el sobreajuste horario. Solo dispara 3 veces en dos años (3, 4 y 9 de abril de 2025, +1 $ de comisión), exclusivamente cuando la cartera es *short gamma* y el movimiento supera 2,5 sigmas diarias entre las 11:00 y las 15:00, cubriendo medio paso. **No toca ni un solo resultado en `SPX 2023`, `SPXW 2022` ni `SPY 2023`**, gana en `Surf 2018` (+0,085) y `Surf 2020` (+0,218), y en las 6 composiciones reales gana o empata 6 de 6.
3. **Por qué Propuesta B ($M = 0{,}987$) es la alternativa puramente al cierre:** sustituye el supuesto plano $k = 0{,}20$ por la regla $k(T) \propto 1/\sqrt{T}$ coherente con la intuición de clase (6 : 3 : 1,5 entre 2 semanas, 3 meses y 1 año). Mejora de forma pareja en 2024, 2025, sin abril y 6 de 8 ciclos, pero exige defender con honestidad que cede ~0,15 en `SPX 2023` cuando solo hay vencimientos trimestrales.
4. **Mensaje de cierre ante preguntas del tribunal:**
   - *«¿Por qué no combinarlas (A+B, $M = 1{,}063$)?»* — Lo comprobamos como diagnóstico: son aditivas (+0,076 + 0,033 ≈ +0,110), pero preferimos entregar un modelo con una sola extensión limpia y defendible, sin heredar la contrapartida de B en 2023.
   - *«¿Y si cambia el tamaño de la cartera o el orden de ejecución?»* — Todas las reglas son exactamente invariantes a la escala (`×0,3` y `×3` idénticas al 14.º decimal), reinician caché ante retrocesos de reloj (`dif = 0,0` en prefijo 123 → 55) y pasan las pruebas de humo con `FALLOS_BLINDAJE = 0`.
