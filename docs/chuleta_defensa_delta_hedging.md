# Chuleta para defender la práctica de delta hedging

Preguntas probables del profesor, con los datos y los argumentos para responder. La estrategia es la **versión 5** del [notebook](propuesta_delta_hedging.ipynb) (M = 0,9538). El historial completo de pruebas está en [avances_delta_hedging.md](avances_delta_hedging.md).

> [!NOTE]
> **Origen y verificación de las cifras.** Las preguntas 1–3 y 8 resumen las secciones 3, 9–13 del documento de avances. Las preguntas 4–7 salen de los análisis de mercados de Codex ([Derivados - Validacion/mercados](../Derivados%20-%20Validacion/mercados/INFORME.md), sección 14 de avances). El 13 de diciembre se volvieron a calcular con el motor oficial los P&L diarios del 2, 3, 4, 8 y 9 de abril de 2025, y coinciden. Los «puntos de M que aporta cada día» dependen del método de atribución: se dan aquí según la atribución de Codex frente al baseline. Si te preguntan, cita mejor el P&L en dólares, que es directo y reproducible.

---

## 1. «Resúmeme tu algoritmo y cuánto aporta cada pieza»

- **Objetivo:** reducir la variabilidad diaria del P&L y las comisiones (no maximizar el beneficio). La cartera es un *risk reversal* desequilibrado: corta en puts y larga en calls, con Δ > 0, Θ > 0, Γ < 0 y vega < 0.
- **Cuatro ideas acumulativas, operando solo al cierre de las 16:00:**
  1. **IV real de cada opción** en vez de σ = 18 % fija: M = 0,5620.
  2. **Delta de mínima varianza**, Δ_MV = Δ − 0,20 · 100 · vega / S: recoge que al caer el SPX sube la IV. M = 0,6857.
  3. **Banda de no-rebalanceo de Whalley-Wilmott**, h_WW = (3/2 · c · S · Γ² / λ)^(1/3): recorta las comisiones un 37 % (de 41.231 $ a 26.036 $) sin empeorar el riesgo diario. M = 0,9039, con 126 operaciones.
  4. **Suelo de la banda con volatilidad realizada horaria**, h_RV = c / (2 · λ · S · H · σ²_RV), con H = 5 días y α = 0,10: evita que la banda caiga a cero cuando las gammas de puts y calls se cancelan (|Γ| < 0,3 el 26 % de los días). Baja a 94 operaciones y lleva la nota a **M = 0,9538** (error de 365.796 $ frente a 404.363 $ del baseline).
- **Validación contra el sobreajuste:** frente a la versión sin suelo (v4), gana en **44 de 60 escenarios nuevos** (p = 0,005). Mejora en 2024, en 2025 y sin abril de 2025. Es estable al dividir sus parámetros por 2 o duplicarlos: M entre 0,91 y 0,96.

## 2. «¿Por qué no usaste vanna y volga en la banda si daban M = 0,9572?»

- **Qué se probó:** sustituir Γ en h_WW por Γ_ef = Γ + 2 · vanna · b + volga · b², con b = −k/S.
- **Por qué se descartó:**
  - Volga apenas aportaba **13,83 $ al año**: solo cambiaba 4 decisiones en 496 cierres.
  - **Se hundía en 2024:** M caía de 0,8185 a 0,6476. Su mejora era un espejismo de 2025.
  - Era muy frágil a k: perdía entre 2.100 y 4.000 $ frente a v4 con k = 0,10 o 0,40.
  - Fallaba en escenarios nuevos (31 de 60; 6 de 15 en el lote H) y perdía en las 3 ventanas históricas de 2017–2022.
- **En cambio,** el suelo de volatilidad realizada (v5) resuelve un fallo estructural real (Γ ≈ 0), mejora en todos los periodos y gana en las 3 ventanas históricas.

## 3. «¿Qué otras ideas probaste y descartaste?»

- **Rebalanceo intradía u horario:** sin banda duplica las comisiones. Con banda o con un test coste-beneficio, solo mejoraba por dos días de abril de 2025 y empeoraba 2024 y la muestra sin abril.
- **Operar hasta el borde de la banda en vez de hasta el objetivo:** ahorra comisiones pero sube mucho la variabilidad diaria (M baja a 0,7657).
- **Mezclar IV con volatilidad realizada en las griegas:** desalinea las griegas del precio real (M = 0,7290). La volatilidad realizada sirve para decidir *cuándo* operar (la banda), no para calcular las griegas.
- **Rellenar precios que faltan con la opción compañera:** al ocultar 1.514 primas reales conocidas, el error medio empeoraba de 3,79 a 4,83 puntos, y fallaba en escenarios nuevos (28 de 60).
- **Rellenar los huecos con la mediana de la IV de los últimos días:** predice peor que la última IV (solo acierta más en el 30–34 % de los casos) y pierde 17–18 de 30 escenarios.
- **Quitar la banda en las 2–3 semanas previas a un vencimiento:** sube las comisiones entre un 20 y un 40 %. Pierde frente a v5 en los datos reales (M de 0,84 a 0,91) y en los escenarios (p de 0,001 a 0,08 en contra).
- **IV filtrada + k(T) por plazo (tipo Heston) y filtro de Kalman del objetivo:** fallaban en las ventanas históricas (0 de 3) o en escenarios nuevos. El Kalman empató 10 de 20 (p = 0,96): un ejemplo de «maldición del ganador», con riesgo de cola izquierda.

## 4. «¿Cómo tratas los fines de semana y el hueco del lunes a las 10:00?»

- **El paso del fin de semana:** el motor ya aplica 3 días naturales a la caja (r), a los dividendos (q) y al plazo (T). Se probó a escalar la banda los viernes y se descartó:
  - la varianza de un fin de semana no es el triple de la de un día de mercado;
  - H = 5 ya promedia una semana;
  - estrechar la banda los viernes añadía comisiones sin beneficio fuera de la muestra.
- **Por qué no cubrir a las 10:00 del lunes tras un hueco:**
  - El hueco del viernes al lunes **ya es un coste hundido** antes de poder operar.
  - A las 10:00 no hay precios reales de opciones (solo los del viernes), y el P&L se evalúa a las 16:00.
  - Operar a las 10:00 solo gana si la tendencia continúa toda la sesión. Si el mercado rebota durante el día se paga la comisión dos veces (**efecto sierra**), y por eso las reglas intradía empeoraban 2024.
- Si el salto del fin de semana es real, al cierre del lunes las IV y las griegas actualizadas disparan el rebalanceo automáticamente.

## 5. «¿Se pueden predecir las sesiones de alta volatilidad mirando las griegas del día anterior?»

- **No para choques nuevos:** se separaron los 27 choques «frescos» (tras 3 días tranquilos). Ni las griegas ni la IV del día anterior muestran diferencias significativas frente a los días normales (p entre 0,27 y 0,95).
- **El espejismo de la agrupación de la volatilidad:** la correlación aparente de Γ o vega con la volatilidad del día siguiente aparece porque ya estás dentro de una tormenta. En una regresión de log(RV_t), log(RV_{t−1}) ya explica el 20 %. Añadir Γ_{t−1} (p = 0,86) o Θ_{t−1} (p = 0,31) no aporta nada.
- **Lo que sí funciona:** aprovechar esa **persistencia** de la volatilidad en el suelo de la banda, h_RV ∝ 1/σ²_RV, que se estrecha sola en cuanto el mercado se agita.

## 6. «¿Qué días te empeoran más la M y por qué no los frenaste?»

- **P&L diario de v5 frente al baseline** (verificado con el motor oficial):

  | Día | SPX | v5 | Baseline |
  |---|---:|---:|---:|
  | 2 abr 2025 | +0,6 % | −217.181 $ | −212.376 $ |
  | 3 abr 2025 | −4,75 % | +122.703 $ | +94.523 $ |
  | 4 abr 2025 | −5,96 % | −134.270 $ | −152.615 $ |
  | 9 abr 2025 | +9,6 % | −29.672 $ | −170.255 $ |

- **Los que más restan:** el 2 y el 3 de abril. Según la atribución de Codex frente al baseline, restan unos 0,21 y 0,14 puntos de M (0,35 entre los dos).
- **La otra cara:** el 9 de abril (+9,6 % en el SPX), v5 pierde 30.000 $ y el baseline 170.000 $. Ese día suma unos 0,45 puntos de M frente al baseline.
- **Por qué penaliza ganar demasiado (3 de abril):** M mide estabilidad, no rentabilidad, y un pico positivo grande infla la desviación típica. Ese pico vino del rebote tras el desfase del 2 de abril (el baseline ya ganó 94.500 $), más un corto algo mayor por la corrección k = 0,20.
- **Por qué no se recortan esos picos:**
  - bajar k a 0,10 desprotege las caídas normales y deja M en 0,876;
  - operar durante el día sin precios de opciones expone a la gamma negativa;
  - apostar al rebote tras un desfase sería sobreajuste.

## 7. «Tras una caída fuerte, ¿conviene cubrir ese día o esperar el rebote? ¿Y sobrecubrir antes si hay señales de estrés?»

- **Cubrir el mismo día o esperar el rebote:**
  - Tras caídas de −2 % o más, el rebote del día siguiente es casi cara o cruz: ocurre el 58,3 % de las veces, con un retorno medio de −0,01 %.
  - Esperar el rebote es especulación direccional, y el riesgo es asimétrico: haber rebalanceado el **3 de abril** ahorró **120.756 $** en la caída del 4 de abril.
  - En las caídas intermedias, la banda ya actúa de filtro: no operar el **8 de abril** ahorró **54.607 $** en el rebote del 9 de abril.
- **Sobrecubrir antes ante señales de estrés** (volatilidad realizada por encima de la implícita, o curva de IV invertida):
  - Esas señales sí se encendieron desde el 28 de marzo, y en una mesa real serían útiles para comprar opciones de protección. Pero **avisan de volatilidad, no de dirección**.
  - Simular una sobrecobertura del +10 % con esas señales **hunde M de 0,9538 a unos 0,34–0,40**:
    - empeora el 2 de abril (el SPX subió un 0,6 %);
    - infla aún más el pico positivo del 3 de abril (unos +174.000 $);
    - multiplica por cinco la pérdida en el rebote del 9 de abril (−154.000 $ frente a −30.000 $).

## 8. «¿Qué límites tiene tu solución?» (para cerrar la defensa)

- En unos **5 de cada 60 escenarios**, cualquier algoritmo saca M = 0: ocurre cuando el 18 % fijo del baseline coincide con la volatilidad real del periodo.
- El parámetro más delicado es **k = 0,20**: con 0,10, M baja a 0,876, y con 0,40, a 0,857.
- Diferencias de M menores de **~0,04** en un único conjunto de datos son ruido: perturbar la IV solo 0,1 puntos mueve M entre 0,88 y 0,93.
- El grueso del error que queda se concentra en pocos días extremos (10 días explican el 55 % de la varianza). Ahí pesan la gamma y la vega en los saltos y, probablemente, el desfase entre el cierre de las opciones y el del SPX. Nada de eso se puede eliminar cubriendo solo con SPX al cierre, y por eso ninguna vía probada llega de forma robusta a M = 1,1.

---

*Chuleta incorporada el 13 de diciembre de 2026 y revisada por Claude Opus 5.5. Revisión: P&L de abril verificados con el motor oficial; atribución de M por día indicada como dependiente del método; añadidos de la sección 13 (mediana de la IV y banda cerca del vencimiento) y matiz del desfase en el punto 8.*
