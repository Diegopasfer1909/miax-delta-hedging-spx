# ==============================================================================
# Parte 2 · Mi algoritmo de delta hedging
# ------------------------------------------------------------------------------
# Idea en tres pasos (todo se decide una vez al día, al cierre):
#   1. Volatilidad de cada opción: uso la volatilidad implícita (IV) de su propio
#      precio de mercado, no un 18 % fijo para todas.
#   2. Delta de mínima varianza: cuando el SPX baja, la IV suele subir (skew).
#      Por eso corrijo la delta con la vega:  Δ_MV = Δ − K · 100 · vega / S.
#   3. Banda de no-rebalanceo: solo opero si la delta se ha alejado de mi
#      posición más que una banda. La banda es la mayor de dos:
#        · Whalley-Wilmott  h_WW = (1,5 · c · S · Γ² / λ)^(1/3)
#          (más gamma -> más ancha; pagar comisión por ajustes pequeños no compensa).
#        · Suelo de volatilidad realizada  h_RV = c / (2 · λ · S · H · σ²_RV)
#          (cuando gamma casi se anula, h_WW se va a cero y operaría por ruido;
#          este suelo lo evita en días tranquilos y se estrecha solo cuando
#          el mercado se mueve más, porque σ²_RV sube).
#      λ = 1 / (2 · σ_anual del P&L cubierto) se estima sobre la marcha.
# Solo usa `estado` y una caché propia (_mem) que se vacía al empezar cada simulación.
# ==============================================================================
# ---- BLINDAJE: reinicio de caché por _mem vacío / timestamp que retrocede; try/except -> pos_actual; salida finita ----
_mem = {}
FALLOS_BLINDAJE = 0   # contador global de excepciones atrapadas (0 en una ejecución normal)


def _reiniciar():
    _mem.clear()
    _mem.update(
        iv={}, precios_ayer={}, spot_prev=None, pnl_cob=0.0, pnl_diario=[],
        fecha_dia=None, spots_dia=[], rv_var_d=None, ts_ultimo=None,
    )


def _retrocede(ts):
    ult = _mem.get('ts_ultimo')
    return ult is not None and ts < ult

K_SPOT_VOL = 0.20   # puntos de IV que sube la vol por cada 1 % que cae el SPX (pendiente spot-vol)
N_PRIOR = 20        # días de peso del valor inicial al estimar la volatilidad del P&L cubierto
H_DIAS = 5.0        # horizonte del suelo de la banda: una semana de mercado (5 días)
ALPHA_RV = 0.10     # peso de cada día nuevo en la media exponencial de la varianza realizada (~10 días)


def _v5_nucleo(estado) -> float:
    if len(estado['historial_spot']) == 1 or not _mem or _retrocede(estado['timestamp']):
        _reiniciar()                                     # simulación nueva (o caché vacía o reloj hacia atrás)
    _mem['ts_ultimo'] = estado['timestamp']

    S, pos = estado['spot'], estado['pos_actual']
    fecha = estado['fecha']

    # Guardo los precios horarios de HOY (solo los ya vistos: nada del futuro)
    if _mem['fecha_dia'] != fecha:
        _mem['fecha_dia'] = fecha
        _mem['spots_dia'] = [S]
    else:
        _mem['spots_dia'].append(S)

    # P&L de mi cobertura barra a barra (para medir mi propio riesgo diario)
    if _mem['spot_prev'] is not None:
        _mem['pnl_cob'] += pos * (S - _mem['spot_prev'])
    _mem['spot_prev'] = S

    if not estado['es_cierre']:
        return pos                                       # durante el día no opero

    r, q, precios = estado['r'], estado['q'], estado['precios_opciones']

    # --- 1) P&L cubierto de hoy = cambio de valor de las opciones + cobertura ---------
    pnl_opc, precios_hoy = 0.0, {}
    for p in estado['cartera_activa'].itertuples():
        clave = (p.vencimiento, p.strike, p.tipo)
        v = precios.get(clave)
        if v is None:
            continue
        if clave in _mem['precios_ayer']:
            pnl_opc += p.contratos * MULT * (v - _mem['precios_ayer'][clave])
        if p.vencimiento > fecha:                        # las que vencen hoy ya no cuentan mañana
            precios_hoy[clave] = v
    if _mem['precios_ayer']:
        _mem['pnl_diario'].append(pnl_opc + _mem['pnl_cob'])
    _mem['precios_ayer'], _mem['pnl_cob'] = precios_hoy, 0.0

    # --- 2) Griegas de la cartera con la IV de cada opción ---------------------------
    delta = gamma = vega = 0.0
    iv_num = iv_den = 0.0
    for p in estado['cartera_activa'].itertuples():
        T = (p.vencimiento - fecha).days / 365
        if T <= 0:
            continue                                     # el motor ya la liquida hoy
        clave = (p.vencimiento, p.strike, p.tipo)
        sigma = iv(precios.get(clave, 0), S, p.strike, T, r, q, p.tipo)
        if np.isfinite(sigma):
            _mem['iv'][clave] = sigma                    # si hoy no se puede calcular, uso la última válida
        sig = _mem['iv'].get(clave, 0.18)
        g = griegas(S, p.strike, T, r, q, sig, p.tipo)
        n = p.contratos * MULT
        delta += n * (g['delta'] - K_SPOT_VOL * 100 * g['vega'] / S)   # delta de mínima varianza
        gamma += n * g['gamma']
        vega += n * g['vega']
        iv_num += abs(n * g['vega']) * sig               # IV media de la cartera (ponderada por vega)
        iv_den += abs(n * g['vega'])
    objetivo = -delta                                    # posición en SPX que neutraliza la delta

    # --- 3) Varianza realizada diaria a partir de los retornos HORARIOS de hoy --------
    # Las barras de 10:00 a 16:00 recogen ~la mitad de la varianza de cierre a cierre
    # (el resto es la noche), por eso multiplico por 2. No mezclo el salto nocturno.
    if _mem['rv_var_d'] is None:                         # primer día: parto de la IV de la cartera
        iv_ref = (iv_num / iv_den) if iv_den > 0 else 0.16
        _mem['rv_var_d'] = (iv_ref * iv_ref) / 252.0
    spots_d = _mem['spots_dia']
    if len(spots_d) >= 2:
        rets_h = np.diff(np.log(spots_d))
        rv_dia = 2.0 * float(np.sum(rets_h * rets_h))
        _mem['rv_var_d'] = ALPHA_RV * rv_dia + (1.0 - ALPHA_RV) * _mem['rv_var_d']
    rv_var_d = max(_mem['rv_var_d'], 1e-8)

    # --- 4) Banda de no-rebalanceo ---------------------------------------------------
    # σ_anual del P&L cubierto: mezcla del P&L observado con un valor inicial (vega² ~ 1 punto de IV)
    x = np.array(_mem['pnl_diario'])
    sigma_anual = np.sqrt(252 * (np.sum(x * x) + N_PRIOR * vega**2) / (len(x) + N_PRIOR))
    lam = 1.0 / (2.0 * max(sigma_anual, 1.0))            # aversión al riesgo coherente con la métrica
    coste = COSTE_BPS / 1e4

    h_ww = (1.5 * coste * S * gamma**2 / lam) ** (1.0 / 3.0)
    h_rv = coste / (2.0 * lam * S * H_DIAS * rv_var_d)
    banda = max(h_ww, h_rv)

    # Si estoy dentro de la banda no toco nada; si me salgo, vuelvo a la delta objetivo
    return pos if abs(objetivo - pos) <= banda else objetivo


def _seguro(x, pos):
    try:
        x = float(x)
        if np.isfinite(x):
            return x
    except Exception:
        pass
    try:
        p = float(pos)
        return p if np.isfinite(p) else 0.0
    except Exception:
        return 0.0


def mi_delta_hedge(estado) -> float:
    global FALLOS_BLINDAJE
    try:
        pos = estado['pos_actual']
    except Exception:
        pos = 0.0
    try:
        salida = _v5_nucleo(estado)
    except Exception:
        FALLOS_BLINDAJE += 1
        return _seguro(pos, 0.0)
    ok = _seguro(salida, pos)
    if ok != salida:
        FALLOS_BLINDAJE += 1
    return ok
