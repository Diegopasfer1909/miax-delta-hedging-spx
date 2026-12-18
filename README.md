# MIAX · Delta Hedging Challenge (SPX 2024–2025)

Repositorio limpio y autocontenido con las propuestas candidatas para la **Parte 2 (`mi_delta_hedge`)** de la práctica de Derivados Financieros (cartera de 20 opciones SPX —*risk reversal* trimestral y anual— durante 2024–2025).

## ⭐ Notebook definitivo

**[`practica_delta_hedging_A_combo_L3b2.ipynb`](practica_delta_hedging_A_combo_L3b2.ipynb)** reúne en un solo notebook, ya ejecutado de principio a fin (17 celdas, 0 errores), las tres estrategias blindadas, con un selector en una sola línea:

```python
OPCION_ACTIVA = 'combo'   # 'combo' (M = 1,0435, por defecto) | 'A' (M = 1,0295) | 'L3b2' (M = 1,0533)
```

- Las celdas protegidas del motor oficial (datos y evaluación) son idénticas byte a byte a las del enunciado.
- Las tres opciones cumplen `FALLOS_BLINDAJE == 0`, son 100 % causales e **invariantes a la escala de la cartera** (`×0,3` y `×3`, diferencia `< 1e-13`) con reinicio exacto de la caché.
- Constantes del motor: `COSTE_BPS = 2,5 pb`, `Q_DIV = 0,012` (1,2 %), `MULT = 100`.
- Se deja `'combo'` por defecto porque es la única con mejora visible fuera de abril de 2025 y con victorias en el 98,4 % de las particiones fuera de muestra (ver [`docs/AUDITORIA_SOBREAJUSTE.md`](docs/AUDITORIA_SOBREAJUSTE.md)).

Los notebooks anteriores (`propuesta_v5_blindada`, `propuesta_A_intradia_short_gamma`, `propuesta_B_k_plazo_sqrtT`) se conservan como referencia histórica.

---

## Comparativa (datos oficiales 2024–2025 y validación real)

| Modelo | Notebook | Práctica 24–25 ($M$) | Error anual ($) | Costes ($) | Disparos intradía | 6 composiciones reales (vs `v5`) | Externos reales (`SPX 23` / `SPXW 22` / `SPY 23`) | Superficies reales (`17/18/20/21`) |
|---|---|---:|---:|---:|---:|---|---|---|
| `baseline` (profesor) | — | 0,0000 | 404.363 | 37.638 | 0 | — | 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| **`v5` blindada** | [`propuesta_v5_blindada.ipynb`](propuesta_v5_blindada.ipynb) | 0,9538 | 365.796 | 24.561 | 0 | referencia | 2,629 / 0,041 / 1,784 | 2,092 / 1,648 / 2,288 / 4,548 |
| **Opción A** (*short-gamma* intradía) | `OPCION_ACTIVA = 'A'` ([notebook definitivo](practica_delta_hedging_A_combo_L3b2.ipynb)) | 1,0295 | 362.735 | 24.562 | 3 | 6/6 gana o empata | 2,629 / 0,041 / 1,784 (idéntica a `v5`) | 2,092 / 1,732 / 2,507 / 4,548 |
| **Combinada** (`Combo_L2c150_L3d`) | `OPCION_ACTIVA = 'combo'` (**por defecto**) | **1,0435** | 362.167 | 24.517 | 4 | 5/6 gana, cede en `solo_calls` | **2,649 / 0,041 / 1,801** | 2,093 / 1,721 / 2,459 / 4,550 |
| **`L3b2`** (`L3b2_prog_030`) | `OPCION_ACTIVA = 'L3b2'` | **1,0533** | 361.770 | 24.562 | 3 | 6/6 gana o empata | 2,629 / 0,041 / 1,784 (idéntica a `v5`) | 2,092 / 1,748 / 2,437 / 4,548 |
| Propuesta B (*histórica, descartada*) | [`propuesta_B_k_plazo_sqrtT.ipynb`](propuesta_B_k_plazo_sqrtT.ipynb) | 0,9872 | 364.444 | 25.542 | 0 | 5/6 gana | 2,476 / 0,000 / 1,657 (cede) | 2,093 / 1,834 / 2,395 / 4,520 |

> Propuesta B se descarta por empeorar los externos 2022–23 (`SPX 2023`, `SPXW 2022` y `SPY 2023`) al elevar $k$ por encima de 0,20 en los trimestrales. Todas las cifras de A, Combinada y `L3b2` están certificadas en [`resultados/investigacion_m/sprint3_finalistas_resumen.csv`](resultados/investigacion_m/sprint3_finalistas_resumen.csv) (`FALLOS_BLINDAJE == 0`; las invarianzas, en `sprint3_invarianzas_blindaje.csv`).

---

## Auditoría anti-sobreajuste (resumen)

La mejora sobre `v5` se concentra en abril de 2025 (sin abril, A y `L3b2` equivalen a `v5`), así que se sometió a seis pruebas ([detalle y límites](docs/AUDITORIA_SOBREAJUSTE.md)):

| Prueba | Resultado |
|---|---|
| CSCV / PBO | El selector (elegir el máximo dentro de muestra) tiene PBO del 78–89 %; la Combinada fijada de antemano gana al 98,4 % de las particiones fuera de muestra |
| LODO de abril y bordes | El 9 abr A y Combinada quedan fuera de la banda (ratio 2,425) y `L3b2` también (1,542); `L3f_z30_step100` queda dentro (0,939) |
| Ruido en la IV (±0,10 y ±0,25 pt) | 20/20 victorias; $\sigma(\Delta M) \le 0{,}0127$ frente a 0,0629 de `L3f` |
| Retraso de 1 h | Las tres siguen sobre `v5` en la práctica; **en 2018 caen por debajo** (límite reconocido) |
| Mesetas y externos | `SPX 2023`, `SPY 2023` y `SPXW 2022` no empeoran en el punto elegido |
| Placebos | Disparos aleatorios (M media 0,949), $k(T)$ invertido y filtro $\Gamma<0$ confirman el mecanismo |

**Descartada: `L3f_z30_step100`** ($M = 1{,}1702$). Cerca del 70 % de su salto depende de quedar dentro de banda el 9 de abril, baja a 1,4771 en `Surf 2018` y multiplica por 5–10 la dispersión con ruido en la IV.

---

## Estructura del repositorio

```text
.
├── datos/                                       # Datos oficiales de la práctica (SPX horario, opciones EOD, cartera, T-Bill 3M)
├── practica_delta_hedging_A_combo_L3b2.ipynb    # ⭐ Notebook definitivo: selector 'combo' | 'A' | 'L3b2' (por defecto 'combo', M = 1,0435)
├── propuesta_v5_blindada.ipynb                  # Referencia histórica: solo cierre, IV propia + k=0,20 + banda max(h_WW, h_RV)
├── propuesta_A_intradia_short_gamma.ipynb       # Referencia histórica: v5 + cortacircuitos intradía de short gamma (M = 1,0295)
├── propuesta_B_k_plazo_sqrtT.ipynb              # Referencia histórica (descartada): k(T) ~ 1/sqrt(T) (M = 0,9872)
├── scripts/
│   ├── v5_blindada.py                           # Código autónomo de mi_delta_hedge (v5)
│   ├── propuesta_a_blindada.py                  # Código autónomo (Propuesta A)
│   ├── propuesta_b_blindada.py                  # Código autónomo (Propuesta B, histórica)
│   ├── cand_combo_l2c150_l3d_blindada.py        # Código autónomo (Combinada, M = 1,0435)
│   ├── cand_l3b2_blindada.py                    # Código autónomo (L3b2, M = 1,0533)
│   └── cand_l3d_blindada.py                     # Código autónomo (L3d, M = 1,0416; componente intradía de la Combinada)
├── resultados/
│   ├── control1..5_*.csv                        # 5 controles de validación sobre datos reales (fase A/B)
│   └── investigacion_m/                         # Certificación de Sprint 3 (sprint3_*.csv) y auditoría anti-sobreajuste (sobreajuste_*.csv)
└── docs/
    ├── INFORME.md                               # Informe de la fase A/B (5 controles reales + notas de defensa)
    ├── INFORME_INVESTIGACION_M.md               # Certificación de Sprint 3: Combinada, L3b2 y autopsia de L3f
    ├── AUDITORIA_SOBREAJUSTE.md                 # Las seis pruebas anti-sobreajuste, con límites de cada opción
    ├── chuleta_defensa_delta_hedging.md         # Chuleta detallada de defensa
    └── guia_visual_delta_hedging.html           # Guía visual interactiva (abrir en el navegador)
```

---

## Cómo ejecutarlo en local

```bash
git clone https://github.com/Diegopasfer1909/miax-delta-hedging-spx.git
cd miax-delta-hedging-spx
python -m venv .venv
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate
pip install -r requirements.txt
jupyter notebook
```

Abre [`practica_delta_hedging_A_combo_L3b2.ipynb`](practica_delta_hedging_A_combo_L3b2.ipynb) y pulsa **Run All**. Los datos en `./datos/` están configurados para funcionar sin tocar ninguna ruta. Para evaluar otra opción, cambia `OPCION_ACTIVA` (`'combo'`, `'A'` o `'L3b2'`) en la celda de la estrategia y vuelve a ejecutar; la celda de evaluación oficial imprime el `M` correspondiente (`1,0435`, `1,0295` o `1,0533`). Los notebooks anteriores funcionan igual.

Los ficheros de `scripts/` contienen la función `mi_delta_hedge` autónoma de cada estrategia para pegarla directamente en la celda de la Parte 2.

Para revisar los detalles y preparar la presentación de 5 minutos, empieza por [`docs/AUDITORIA_SOBREAJUSTE.md`](docs/AUDITORIA_SOBREAJUSTE.md) y [`docs/INFORME_INVESTIGACION_M.md`](docs/INFORME_INVESTIGACION_M.md), y abre [`docs/guia_visual_delta_hedging.html`](docs/guia_visual_delta_hedging.html) en el navegador.
