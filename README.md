# MIAX · Delta Hedging Challenge (SPX 2024–2025)

Repositorio limpio y autocontenido con las tres propuestas candidatas para la **Parte 2 (`mi_delta_hedge`)** de la práctica de Derivados Financieros (cartera de 20 opciones SPX —*risk reversal* trimestral y anual— durante 2024–2025).

Los tres notebooks están ya ejecutados de principio a fin, con las celdas protegidas del motor oficial intactas byte a byte y listos para entregar directamente según la opción que elijamos.

---

## Comparativa rápida (datos oficiales 2024–2025 y validación real)

| Modelo | Notebook listo para entrega | Práctica 24–25 ($M$) | Error anual ($) | Costes ($) | Disparos intradía | 6 composiciones reales (vs `v5`) | Externos reales (`SPX 23` / `SPXW 22` / `SPY 23`) | Superficies reales (`17/18/20/21`) |
|---|---|---:|---:|---:|---:|---|---|---|
| `baseline` (profesor) | — | 0,0000 | 404.363 | 37.638 | 0 | — | 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| **`v5` blindada** | [`propuesta_v5_blindada.ipynb`](propuesta_v5_blindada.ipynb) | **0,9538** | 365.796 | 24.561 | 0 | referencia | 2,629 / 0,041 / 1,784 | 2,092 / 1,648 / 2,288 / 4,548 |
| **Propuesta A** (*short-gamma* intradía) | [`propuesta_A_intradia_short_gamma.ipynb`](propuesta_A_intradia_short_gamma.ipynb) | **1,0295** | 362.735 | 24.562 | 3 | **6/6 gana o empata** | **2,629 / 0,041 / 1,784** (idéntica) | **2,092 / 1,732 / 2,507 / 4,548** |
| **Propuesta B** ($k(T) \propto 1/\sqrt{T}$ al cierre) | [`propuesta_B_k_plazo_sqrtT.ipynb`](propuesta_B_k_plazo_sqrtT.ipynb) | **0,9872** | 364.444 | 25.542 | 0 | **5/6 gana** | 2,476 / 0,000 / 1,657 | **2,093 / 1,834 / 2,395** / 4,520 |

> Todos los modelos son 100 % causales, exactamente invariantes a la escala de cartera (`×0,3` y `×3`, diferencia `< 1e-13`), reinician caché correctamente (`prefijo 123 → 55`, diferencia `0,0`) y pasan las pruebas de humo con `FALLOS_BLINDAJE == 0`.

---

## Estructura del repositorio

```text
.
├── datos/                                     # Datos oficiales de la práctica (SPX horario, opciones EOD, cartera, T-Bill 3M)
├── propuesta_v5_blindada.ipynb                # Opción base: solo cierre, IV propia + k=0,20 + banda max(h_WW, h_RV)
├── propuesta_A_intradia_short_gamma.ipynb     # Opción A: v5 + cortacircuitos intradía asimétrico de short gamma (M = 1,0295)
├── propuesta_B_k_plazo_sqrtT.ipynb            # Opción B: v5 al cierre + pendiente por plazo k(T) ~ 1/sqrt(T) (M = 0,9872)
├── scripts/
│   ├── v5_blindada.py                         # Código autónomo de mi_delta_hedge (v5)
│   ├── propuesta_a_blindada.py                # Código autónomo de mi_delta_hedge (Propuesta A)
│   └── propuesta_b_blindada.py                # Código autónomo de mi_delta_hedge (Propuesta B)
├── resultados/                                # CSVs de los 5 controles de validación sobre datos reales
└── docs/
    ├── INFORME.md                             # Informe comparativo completo (5 controles reales + notas de defensa 5 min)
    ├── chuleta_defensa_delta_hedging.md       # Chuleta detallada de defensa
    └── guia_visual_delta_hedging.html         # Guía visual interactiva (abrir en el navegador)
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

Abre cualquiera de los tres notebooks en la raíz (`propuesta_A_intradia_short_gamma.ipynb`, `propuesta_B_k_plazo_sqrtT.ipynb` o `propuesta_v5_blindada.ipynb`) y pulsa **Run All** — los datos en `./datos/` están configurados para funcionar sin tocar ninguna ruta.

Para revisar los detalles de la comparativa y preparar la presentación de 5 minutos, empieza por [`docs/INFORME.md`](docs/INFORME.md) y abre [`docs/guia_visual_delta_hedging.html`](docs/guia_visual_delta_hedging.html) en el navegador.
