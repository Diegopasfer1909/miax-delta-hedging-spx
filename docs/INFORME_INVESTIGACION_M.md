# Investigación de M · certificación de Sprint 3

## Decisión

Recomiendo L3b2_prog_030 si se prioriza superar M = 1,05 con los controles solicitados. Reduce el error anual frente a A en 964,94 dólares (0,27 %) con tres intervenciones, mantiene los cuatro externos y supera o iguala v5 en las seis composiciones. Pierde 0,0691 en 2020 frente a A. La mejora de 0,0239 en práctica desaparece a cuatro decimales al excluir abril. Faltan 0,0467 para 1,10 y no hay evidencia de que se puedan recuperar de forma estable. Mantendría A si se exige una mejora independiente de abril sin sacrificar 2020.

| Modelo | M | Sin abril | 2018 | 2020 | Peor adversarial | Controles |
|---|---:|---:|---:|---:|---:|---|
| v5 | 0,9538 | 0,8041 | 1,6477 | 2,2884 | 0 % | referencia |
| A | 1,0295 | 0,8040 | 1,7325 | 2,5066 | +1,5835 % | referencia |
| L3d | 1,0416 | 0,8040 | 1,7550 | 2,5066 | +1,5835 % | 8/8 |
| L3b2 | 1,0533 | 0,8040 | 1,7484 | 2,4375 | +1,7803 % | 8/8 |
| Combo | 1,0435 | 0,8119 | 1,7212 | 2,4588 | +1,9548 % | 8/8 |
| Diagnóstico | 1,0533 | 0,8040 | 1,7699 | 2,4375 | +1,7803 % | 8/8 |

L3d añade una segunda oportunidad en la misma dirección, sin nuevos parámetros calibrados. Conserva el máximo adversarial y 2020, pero pierde en solo_puts (1,7699 → 1,7627) y empeora dos recorridos de 2020–21. La dominancia solo vale en las métricas agregadas seleccionadas. El diagnóstico L3b2_dos_disp mejora 2018 frente a L3b2 y mantiene las otras tres superficies. No activa el segundo paso en práctica. Empeora ambos recorridos de 2020–21 en unos 0,02 puntos porcentuales. La complejidad adicional aporta poco.

Combo_L2c150_L3d es el único con mejora visible sin abril y mejora cinco ciclos y los externos SPX y SPY 2023. Cede en solo_calls (1,5763 frente a 1,5952), en las dos superficies de crisis frente a A y queda a 0,0452 puntos porcentuales del límite adversarial.

### Sensibilidad

Se han usado los valores explícitos solicitados, cambiando un parámetro cada vez. No todos equivalen a multiplicar por 0,5 y 2. La pendiente de L3b2 lleva M de 1,0421 a 1,0640 y el peor adversarial de 1,6818 % a 1,8792 %. El techo apenas mueve M (menos de 0,001). La pendiente baja incumple 1,05. En L3d, z = 2 incumple el límite adversarial y z = 3 deteriora ambas crisis. Ampliar la banda a 3 baja M a 0,9730. En Combo, M apenas varía entre 1,0425 y 1,0435, pero C_K = 0,125 lleva el peor adversarial a 2,4769 %. Los extremos de sensibilidad no se han certificado como nuevas finalistas.

Las 180 M compartidas con Sprint 2 coinciden a menos de 1e−12. Las 216 filas de Sprint 3 incluyen cortes del mismo recorrido. Cero fallos en ejecuciones normales. Máximo desvío de escala 6,33e−14 y reinicio exacto. Los 20 casos de humo devolvieron valores finitos. Las excepciones provocadas con datos dañados se contabilizan aparte. Las superficies y los escenarios ya se han utilizado al seleccionar modelos, por lo que su reutilización no equivale a validación independiente.

## Autopsia del paso completo

Se descartan las dos variantes con umbral 3. En práctica, los tres primeros disparos de A ya superan 3 sigmas (3,446, 3,207 y 3,491 en valor absoluto). Por eso L3e y L3f al 75 % coinciden. El salto de 1,0594 a 1,1702 al pasar al 100 % tiene dos componentes.

| Reducción de error anual | USD |
|---|---:|
| Desviación del P&L anualizada | 4.391,36 |
| Comisiones anualizadas | 91,51 |
| Total | 4.482,87 |

Las comisiones acumuladas bajan 179,76 dólares. Tras anualizar por 252/495 explican solo el 2,04 % del salto. El cambio de posición que se mantiene de un día al siguiente domina el resultado.

| Abril de 2025 | P&L 75 % | P&L 100 % | Cambio en comisiones | Aporte a M |
|---|---:|---:|---:|---:|
| 3 | 127.846 | 129.560 | +0,43 | −0,0078 |
| 4 | −108.090 | −99.202 | −159,05 | +0,0352 |
| 7 | 64.298 | 63.265 | +239,28 | −0,0005 |
| 8 | −66.831 | −61.496 | 0 | +0,0123 |
| 9 | −4.071 | −19.742 | −92,96 | −0,0056 |
| 10 | −93.910 | −68.349 | −167,45 | +0,0771 |

El 4 al cierre, el paso del 75 % exige ajustar 211,92 unidades frente a una banda de 134,39. Con el 100 % quedan 127,10 frente a 134,20 y se omite la orden. El 7 solo reajusta el 100 %. El 9 vuelve a cambiar la decisión. Con el 75 % se compran 228,57 al cierre (banda 135,78). Con el 100 % faltan 127,28 para el mismo objetivo frente a una banda de 135,55. Se conserva −2.204,42 en lugar de −2.077,14. La caída del índice de 5.461,64 a 5.262,58 beneficia a la posición más corta en unos 25.336 dólares antes de otras partidas. El 10 ambas vuelven a −2.357,24.

El 10 explica aproximadamente el 70 % de la ganancia. M penaliza la dispersión, así que también puede penalizar un beneficio extremo como el del día 3.

### Superficie de 2018

| Cambio aislado | ΔM anual | Aporte de febrero | Aporte de octubre |
|---|---:|---:|---:|
| A → 75 % con z = 2,5 | +0,0731 | +0,0245 | +0,0468 |
| z = 2,5 → 3 con 75 % | −0,2351 | −0,0708 | −0,1617 |
| 75 % → 100 % con z = 3 | −0,0934 | inferior a 0,002 en valor absoluto | −0,0925 |

El 5 de febrero se entra a las 14 h en vez de las 13 h. El 8 se pierde la señal de −2,546 sigmas. Los días 10 y 24 de octubre se entra una hora más tarde (12 h y 14 h). El 24, con z = 3, la pérdida pasa de 39.219 a 41.489 dólares y el 25 el P&L pasa de +199 a −6.854. Ambos días aportan −0,0837 de M. La combinación termina en 1,4771 frente a 1,7325 de A y 1,6477 de v5. En 2020 apenas conserva 0,0011 sobre v5. El resultado depende de la trayectoria.

### Método y reproducción

Desde esta carpeta, ejecutar con el Python del entorno MIAX 14, PYTHONUTF8=1 y la opción -B los scripts sprint3_certificacion.py, sprint3_aportes.py y sprint3_tablas.py de scripts/, en ese orden. Se necesitan los módulos y datos originales de los dos anexos. Las estrategias se cargan individualmente con las funciones y constantes del motor. Coste de 2,5 pb y q = 1,2 %. El total usa la desviación poblacional del motor y los cortes siguen err_subtramo (desviación muestral). El primer cierre queda fuera de las diferencias diarias y sus costes son idénticos entre los pares de la autopsia.

En sprint3_autopsia_z30.csv hay una fila por operación o cierre. P&L y coste diario se repiten en cada fila de la jornada. Para agregarlos, tomar solo el cierre. En sprint3_aportes.csv cada fecha aporta la diferencia de cuadrados de P&L centrados en sus respectivas medias, dividida por N y por la suma de ambas desviaciones, anualizada con √252. Se añade el cambio de comisiones por 252/N y se multiplica por −10/error base. La suma reproduce cada cambio de M con tolerancia 1e−8. Es una descomposición contable con medias globales, no una simulación eliminando días.

## Anexo de resultados

### Practica · M

| corte | v5 | A | L3d | L3b2 | Combo | Diagnóstico |
| --- | --- | --- | --- | --- | --- | --- |
| 2024 | 0,8231 | 0,8231 | 0,8231 | 0,8231 | 0,8314 | 0,8231 |
| 2025 | 0,9950 | 1,0873 | 1,1021 | 1,1162 | 1,1025 | 1,1162 |
| SinAbr | 0,8041 | 0,8040 | 0,8040 | 0,8040 | 0,8119 | 0,8040 |
| Total | 0,9538 | 1,0295 | 1,0416 | 1,0533 | 1,0435 | 1,0533 |

### Ciclos · M

| corte | v5 | A | L3d | L3b2 | Combo | Diagnóstico |
| --- | --- | --- | --- | --- | --- | --- |
| 2024-01-02 a 2024-03-15 | 0,1797 | 0,1797 | 0,1797 | 0,1797 | 0,2218 | 0,1797 |
| 2024-03-15 a 2024-06-21 | 0,4041 | 0,4041 | 0,4041 | 0,4041 | 0,4051 | 0,4041 |
| 2024-06-21 a 2024-09-20 | 1,6003 | 1,6003 | 1,6003 | 1,6003 | 1,6003 | 1,6003 |
| 2024-09-20 a 2024-12-20 | 0,8543 | 0,8543 | 0,8543 | 0,8543 | 0,8565 | 0,8543 |
| 2024-12-20 a 2025-03-21 | 0,4442 | 0,4442 | 0,4442 | 0,4442 | 0,4764 | 0,4442 |
| 2025-03-21 a 2025-06-20 | 0,9493 | 1,0745 | 1,0958 | 1,1119 | 1,0909 | 1,1119 |
| 2025-06-20 a 2025-09-19 | 1,6018 | 1,6014 | 1,6014 | 1,6012 | 1,6013 | 1,6012 |
| 2025-09-19 a 2025-12-19 | 1,3043 | 1,3042 | 1,3042 | 1,3041 | 1,3042 | 1,3041 |

### Composiciones · M

| dataset | v5 | A | L3d | L3b2 | Combo | Diagnóstico |
| --- | --- | --- | --- | --- | --- | --- |
| ejemplo_profesor | 0,0355 | 0,0355 | 0,0355 | 0,0355 | 0,0442 | 0,0355 |
| signos_invertidos | 0,9437 | 0,9437 | 0,9437 | 0,9437 | 0,9457 | 0,9437 |
| solo_anuales | 0,4524 | 0,4786 | 0,4786 | 0,4843 | 0,5151 | 0,4843 |
| solo_calls | 1,5952 | 1,5952 | 1,5952 | 1,5952 | 1,5763 | 1,5952 |
| solo_puts | 1,5298 | 1,7699 | 1,7627 | 1,8179 | 1,7652 | 1,8179 |
| solo_trimestrales | 1,0854 | 1,1624 | 1,1760 | 1,1832 | 1,1760 | 1,1832 |

### Externos · M

| dataset | v5 | A | L3d | L3b2 | Combo | Diagnóstico |
| --- | --- | --- | --- | --- | --- | --- |
| SPX 2023 | 2,6290 | 2,6290 | 2,6290 | 2,6290 | 2,6494 | 2,6290 |
| SPXW 2022 puente | 0,0500 | 0,0500 | 0,0500 | 0,0500 | 0,0500 | 0,0500 |
| SPXW 2022 spy | 0,0410 | 0,0410 | 0,0410 | 0,0410 | 0,0410 | 0,0410 |
| SPY 2023 | 1,7835 | 1,7835 | 1,7835 | 1,7835 | 1,8008 | 1,7835 |

### Superficies · M

| dataset | v5 | A | L3d | L3b2 | Combo | Diagnóstico |
| --- | --- | --- | --- | --- | --- | --- |
| Surf 2017 | 2,0921 | 2,0921 | 2,0921 | 2,0921 | 2,0929 | 2,0921 |
| Surf 2018 | 1,6477 | 1,7325 | 1,7550 | 1,7484 | 1,7212 | 1,7699 |
| Surf 2020 | 2,2884 | 2,5066 | 2,5066 | 2,4375 | 2,4588 | 2,4375 |
| Surf 2021 | 4,5479 | 4,5479 | 4,5479 | 4,5479 | 4,5504 | 4,5479 |

### Adversarial · variación del error frente a v5 (%)

| dataset | v5 | A | L3d | L3b2 | Combo | Diagnóstico |
| --- | --- | --- | --- | --- | --- | --- |
| 2008-2009__max_primero__101 | 0,0000 | 0,0000 | 0,0000 | 0,0000 | -0,0566 | 0,0000 |
| 2008-2009__min_primero__101 | 0,0000 | 0,0000 | 0,0000 | 0,0000 | -0,0566 | 0,0000 |
| 2019-2020__max_primero__101 | 0,0000 | 0,3174 | 0,3174 | 0,4549 | 0,8539 | 0,4549 |
| 2019-2020__min_primero__101 | 0,0000 | 0,0127 | 0,0127 | 0,0068 | 0,5503 | 0,0068 |
| 2020-2021__max_primero__101 | 0,0000 | 0,0330 | 0,0529 | 0,0326 | 0,6474 | 0,0519 |
| 2020-2021__min_primero__101 | 0,0000 | -0,0161 | 0,0036 | -0,0172 | 0,5978 | 0,0018 |
| 2022-2023__max_primero__101 | 0,0000 | 0,0000 | 0,0000 | 0,0000 | 0,3205 | 0,0000 |
| 2022-2023__min_primero__101 | 0,0000 | 0,0000 | 0,0000 | 0,0000 | 0,3205 | 0,0000 |
| 2024-2025__max_primero__101 | 0,0000 | 1,5835 | 1,5835 | 1,7803 | 1,9548 | 1,7803 |
| 2024-2025__min_primero__101 | 0,0000 | 0,1020 | 0,1020 | 0,1146 | 0,4792 | 0,1146 |
| Peor % | 0,0000 | 1,5835 | 1,5835 | 1,7803 | 1,9548 | 1,7803 |

### Sensibilidad univariante

| estrategia | parametro | valor | peor_pct | Practica 24-25 | SPX 2023 | SPY 2023 | SPXW 2022 spy | SPXW 2022 puente | Surf 2018 | Surf 2020 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Combo_L2c150_L3d | C_K | 0,1250 | 2,4769 | 1,0425 | 2,6492 | 1,8063 | 0,0423 | 0,0514 | 1,6747 | 2,3951 |
| Combo_L2c150_L3d | C_K | 0,1500 | 1,9548 | 1,0435 | 2,6494 | 1,8008 | 0,0410 | 0,0500 | 1,7212 | 2,4588 |
| Combo_L2c150_L3d | C_K | 0,1750 | 1,5836 | 1,0433 | 2,6362 | 1,7893 | 0,0410 | 0,0500 | 1,7446 | 2,5011 |
| L3b2_prog_030 | SLOPE_STEP | 0,1500 | 1,6818 | 1,0421 | 2,6290 | 1,7835 | 0,0410 | 0,0500 | 1,7302 | 2,4959 |
| L3b2_prog_030 | SLOPE_STEP | 0,3000 | 1,7803 | 1,0533 | 2,6290 | 1,7835 | 0,0410 | 0,0500 | 1,7484 | 2,4375 |
| L3b2_prog_030 | SLOPE_STEP | 0,4500 | 1,8792 | 1,0640 | 2,6290 | 1,7835 | 0,0410 | 0,0500 | 1,7466 | 2,4367 |
| L3b2_prog_030 | STEP_MAX | 0,7500 | 1,7803 | 1,0542 | 2,6290 | 1,7835 | 0,0410 | 0,0500 | 1,7484 | 2,4375 |
| L3b2_prog_030 | STEP_MAX | 0,9000 | 1,7803 | 1,0533 | 2,6290 | 1,7835 | 0,0410 | 0,0500 | 1,7484 | 2,4375 |
| L3b2_prog_030 | STEP_MAX | 1,0000 | 1,7803 | 1,0533 | 2,6290 | 1,7835 | 0,0410 | 0,0500 | 1,7484 | 2,4375 |
| L3d_dos_disp_banda | MULT_BAND_INTRA | 1,5000 | 1,5835 | 1,0601 | 2,6290 | 1,7835 | 0,0540 | 0,0607 | 1,7267 | 2,5478 |
| L3d_dos_disp_banda | MULT_BAND_INTRA | 2,0000 | 1,5835 | 1,0416 | 2,6290 | 1,7835 | 0,0410 | 0,0500 | 1,7550 | 2,5066 |
| L3d_dos_disp_banda | MULT_BAND_INTRA | 3,0000 | 1,5835 | 0,9730 | 2,6290 | 1,7835 | 0,0410 | 0,0500 | 1,6889 | 2,1780 |
| L3d_dos_disp_banda | Z_TAIL | 2,0000 | 2,8092 | 0,9968 | 2,6290 | 1,7835 | 0,0410 | 0,0500 | 1,7587 | 2,6298 |
| L3d_dos_disp_banda | Z_TAIL | 2,5000 | 1,5835 | 1,0416 | 2,6290 | 1,7835 | 0,0410 | 0,0500 | 1,7550 | 2,5066 |
| L3d_dos_disp_banda | Z_TAIL | 3,0000 | 0,0294 | 1,0416 | 2,6290 | 1,7835 | 0,0410 | 0,0500 | 1,5942 | 2,3005 |

### Invarianzas y humo

| prueba | estrategia | diferencia_abs | fallos_blindaje | ok |
| --- | --- | --- | --- | --- |
| escala_x0.3 | L3d_dos_disp_banda | 0,0000 | 0 | True |
| escala_x0.3 | L3b2_prog_030 | 0,0000 | 0 | True |
| escala_x0.3 | Combo_L2c150_L3d | 0,0000 | 0 | True |
| escala_x0.3 | L3b2_dos_disp | 0,0000 | 0 | True |
| escala_x3.0 | L3d_dos_disp_banda | 0,0000 | 0 | True |
| escala_x3.0 | L3b2_prog_030 | 0,0000 | 0 | True |
| escala_x3.0 | Combo_L2c150_L3d | 0,0000 | 0 | True |
| escala_x3.0 | L3b2_dos_disp | 0,0000 | 0 | True |
| prefijo_123_luego_55 | L3d_dos_disp_banda | 0,0000 | 0 | True |
| prefijo_123_luego_55 | L3b2_prog_030 | 0,0000 | 0 | True |
| prefijo_123_luego_55 | Combo_L2c150_L3d | 0,0000 | 0 | True |
| prefijo_123_luego_55 | L3b2_dos_disp | 0,0000 | 0 | True |
| cartera_vacia | L3d_dos_disp_banda | — | 0 | True |
| reloj_atras | L3d_dos_disp_banda | — | 0 | True |
| precios_faltantes | L3d_dos_disp_banda | — | 0 | True |
| spot_nan | L3d_dos_disp_banda | — | 1 | True |
| estado_corrupto | L3d_dos_disp_banda | — | 1 | True |
| cartera_vacia | L3b2_prog_030 | — | 0 | True |
| reloj_atras | L3b2_prog_030 | — | 0 | True |
| precios_faltantes | L3b2_prog_030 | — | 0 | True |
| spot_nan | L3b2_prog_030 | — | 1 | True |
| estado_corrupto | L3b2_prog_030 | — | 1 | True |
| cartera_vacia | Combo_L2c150_L3d | — | 0 | True |
| reloj_atras | Combo_L2c150_L3d | — | 0 | True |
| precios_faltantes | Combo_L2c150_L3d | — | 0 | True |
| spot_nan | Combo_L2c150_L3d | — | 1 | True |
| estado_corrupto | Combo_L2c150_L3d | — | 1 | True |
| cartera_vacia | L3b2_dos_disp | — | 0 | True |
| reloj_atras | L3b2_dos_disp | — | 0 | True |
| precios_faltantes | L3b2_dos_disp | — | 0 | True |
| spot_nan | L3b2_dos_disp | — | 1 | True |
| estado_corrupto | L3b2_dos_disp | — | 1 | True |

### Sprint 1 · M y peor variación adversarial

| estrategia | 2024 | 2025 | SinAbr | Total | Surf 2017 | Surf 2018 | Surf 2020 | Surf 2021 | SPX 2023 | SPXW 2022 puente | SPXW 2022 spy | SPY 2023 | ejemplo_profesor | signos_invertidos | solo_anuales | solo_calls | solo_puts | solo_trimestrales | Peor % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L2a_k_cap020_c10 | 0,8400 | 1,0801 | 0,8225 | 1,0270 | 2,0839 | 1,6252 | 2,3439 | 4,5453 | 2,5832 | 0,0661 | 0,0570 | 1,8115 | 0,0634 | 0,9421 | 0,5519 | 1,5282 | 1,7552 | 1,1624 | 5,7684 |
| L2a_k_cap020_c125 | 0,8371 | 1,0845 | 0,8180 | 1,0299 | 2,0887 | 1,6523 | 2,3951 | 4,5511 | 2,6492 | 0,0514 | 0,0423 | 1,8063 | 0,0621 | 0,9448 | 0,5448 | 1,5547 | 1,7630 | 1,1624 | 2,4769 |
| L2b_k_exp_largo | 0,8490 | 1,0717 | 0,8286 | 1,0221 | 2,0787 | 1,5754 | 2,2622 | 4,5386 | 2,5812 | 0,0695 | 0,0605 | 1,8211 | 0,0747 | 0,9377 | 0,5495 | 1,4881 | 1,6607 | 1,1624 | 7,8072 |
| L3a_intra_rango | 0,8231 | 1,0873 | 0,8040 | 1,0295 | 2,0921 | 1,7325 | 2,5066 | 4,5479 | 2,6290 | 0,0500 | 0,0410 | 1,7835 | 0,0355 | 0,9437 | 0,4786 | 1,5952 | 1,7699 | 1,1624 | 2,3344 |
| L3b_step_progresivo | 0,8231 | 1,1026 | 0,8040 | 1,0421 | 2,0921 | 1,7302 | 2,4959 | 4,5479 | 2,6290 | 0,0500 | 0,0410 | 1,7835 | 0,0355 | 0,9437 | 0,4818 | 1,5952 | 1,7950 | 1,1734 | 1,6818 |
| L3c_dos_disparos_mono | 0,8231 | 1,0873 | 0,8040 | 1,0295 | 2,0921 | 1,7325 | 2,5066 | 4,5479 | 2,6290 | 0,0500 | 0,0410 | 1,7835 | 0,0355 | 0,9437 | 0,4786 | 1,5952 | 1,7699 | 1,1624 | 1,5835 |
| L4a_banda_asim_gpos | 0,8228 | 1,0960 | 0,8186 | 1,0378 | 2,1497 | 1,7636 | 2,5020 | 4,5680 | 2,5437 | 0,0361 | 0,0298 | 1,8812 | 0,1389 | 0,9478 | 0,4894 | 1,2762 | 1,7699 | 1,1764 | 1,8580 |
| L4b_banda_x125 | 0,6421 | 1,0817 | 0,6801 | 0,9970 | 2,1648 | 1,5700 | 2,7476 | 4,5332 | 2,2437 | 0,0316 | 0,0337 | 1,2609 | 0,2281 | 0,9178 | 0,4704 | 1,4178 | 1,8162 | 1,1581 | 7,8268 |
| L4c_ewma_sigma_anual | 0,7068 | 1,0461 | 0,6523 | 0,9781 | 2,2021 | 1,8155 | 2,6665 | 4,5618 | 2,5346 | 0,0410 | 0,0410 | 1,7967 | 0,0193 | 0,8974 | 0,4781 | 1,6661 | 1,7163 | 1,1454 | 1,0367 |
| Ref_PropA | 0,8231 | 1,0873 | 0,8040 | 1,0295 | 2,0921 | 1,7325 | 2,5066 | 4,5479 | 2,6290 | 0,0500 | 0,0410 | 1,7835 | 0,0355 | 0,9437 | 0,4786 | 1,5952 | 1,7699 | 1,1624 | 1,5835 |
| Ref_v5 | 0,8231 | 0,9950 | 0,8041 | 0,9538 | 2,0921 | 1,6477 | 2,2884 | 4,5479 | 2,6290 | 0,0500 | 0,0410 | 1,7835 | 0,0355 | 0,9437 | 0,4524 | 1,5952 | 1,5298 | 1,0854 | 0,0000 |

### Sprint 2 · M y peor variación adversarial

| estrategia | 2024 | 2025 | SinAbr | Total | Surf 2017 | Surf 2018 | Surf 2020 | Surf 2021 | SPX 2023 | SPXW 2022 puente | SPXW 2022 spy | SPY 2023 | ejemplo_profesor | signos_invertidos | solo_anuales | solo_calls | solo_puts | solo_trimestrales | Peor % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Combo_L2c150_L3b2 | 0,8314 | 1,1160 | 0,8119 | 1,0548 | 2,0929 | 1,7146 | 2,3764 | 4,5504 | 2,6494 | 0,0500 | 0,0410 | 1,8008 | 0,0442 | 0,9457 | 0,5202 | 1,5763 | 1,8162 | 1,1832 | 2,1509 |
| Combo_L2c150_L3d | 0,8314 | 1,1025 | 0,8119 | 1,0435 | 2,0929 | 1,7212 | 2,4588 | 4,5504 | 2,6494 | 0,0500 | 0,0410 | 1,8008 | 0,0442 | 0,9457 | 0,5151 | 1,5763 | 1,7652 | 1,1760 | 1,9548 |
| L2a_cap020_c150 | 0,8314 | 1,0874 | 0,8119 | 1,0312 | 2,0929 | 1,6988 | 2,4588 | 4,5504 | 2,6494 | 0,0500 | 0,0410 | 1,8008 | 0,0442 | 0,9457 | 0,5151 | 1,5763 | 1,7689 | 1,1624 | 1,9548 |
| L3b2_prog_030 | 0,8231 | 1,1162 | 0,8040 | 1,0533 | 2,0921 | 1,7484 | 2,4375 | 4,5479 | 2,6290 | 0,0500 | 0,0410 | 1,7835 | 0,0355 | 0,9437 | 0,4843 | 1,5952 | 1,8179 | 1,1832 | 1,7803 |
| L3b_prog_015 | 0,8231 | 1,1026 | 0,8040 | 1,0421 | 2,0921 | 1,7302 | 2,4959 | 4,5479 | 2,6290 | 0,0500 | 0,0410 | 1,7835 | 0,0355 | 0,9437 | 0,4818 | 1,5952 | 1,7950 | 1,1734 | 1,6818 |
| L3d_dos_disp_banda | 0,8231 | 1,1021 | 0,8040 | 1,0416 | 2,0921 | 1,7550 | 2,5066 | 4,5479 | 2,6290 | 0,0500 | 0,0410 | 1,7835 | 0,0355 | 0,9437 | 0,4786 | 1,5952 | 1,7627 | 1,1760 | 1,5835 |
| L3e_step075 | 0,8231 | 1,1237 | 0,8040 | 1,0594 | 2,0921 | 1,8056 | 2,4614 | 4,5479 | 2,6290 | 0,0500 | 0,0410 | 1,7835 | 0,0355 | 0,9437 | 0,4878 | 1,5952 | 1,5170 | 1,1806 | 2,2532 |
| L3f_z30_step075 | 0,8231 | 1,1237 | 0,8040 | 1,0594 | 2,0921 | 1,5705 | 2,2733 | 4,5479 | 2,6290 | 0,0500 | 0,0410 | 1,7835 | 0,0355 | 0,9437 | 0,4878 | 1,5952 | 1,8551 | 1,2067 | 0,0445 |
| L3f_z30_step100 | 0,8231 | 1,2609 | 0,8040 | 1,1702 | 2,0921 | 1,4771 | 2,2895 | 4,5479 | 2,6290 | 0,0500 | 0,0410 | 1,7835 | 0,0355 | 0,9437 | 0,5322 | 1,5952 | 2,0388 | 1,2447 | 0,0598 |
| L3g_sig_iv_puro | 0,8231 | 1,0606 | 0,7807 | 1,0077 | 2,0921 | 1,7325 | 2,3668 | 4,5479 | 2,6290 | 0,0500 | 0,0410 | 1,7835 | 0,0355 | 0,9437 | 0,4535 | 1,5952 | 1,6984 | 1,1319 | 3,4465 |
| L4a_asim_gpos_115 | 0,8514 | 1,0967 | 0,8295 | 1,0444 | 2,1224 | 1,7437 | 2,5066 | 4,4835 | 2,5503 | 0,0361 | 0,0410 | 1,8142 | 0,1607 | 0,9552 | 0,4824 | 1,7196 | 1,7699 | 1,1649 | 1,8663 |
| Ref_PropA | 0,8231 | 1,0873 | 0,8040 | 1,0295 | 2,0921 | 1,7325 | 2,5066 | 4,5479 | 2,6290 | 0,0500 | 0,0410 | 1,7835 | 0,0355 | 0,9437 | 0,4786 | 1,5952 | 1,7699 | 1,1624 | 1,5835 |
| Ref_v5 | 0,8231 | 0,9950 | 0,8041 | 0,9538 | 2,0921 | 1,6477 | 2,2884 | 4,5479 | 2,6290 | 0,0500 | 0,0410 | 1,7835 | 0,0355 | 0,9437 | 0,4524 | 1,5952 | 1,5298 | 1,0854 | 0,0000 |
