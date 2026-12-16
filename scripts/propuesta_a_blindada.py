# ==============================================================================
# Parte 2 · Propuesta A: v5 blindada + cortacircuitos intradía asimétrico de Short-Gamma
# ------------------------------------------------------------------------------
# Idea en cuatro pasos:
#   1. Volatilidad implícita (IV) de cada opción al cierre (con memoria de la última válida).
#   2. Delta de mínima varianza al cierre: Δ_MV = Δ − K · 100 · vega / S (K = 0,20).
#   3. Banda de no-rebalanceo al cierre: max(h_WW, h_RV), con λ = 1 / (2 · σ_anual)
#      estimada sobre la marcha a partir del P&L diario cubierto y la varianza
#      realizada intradía.
#   4. Cortacircuitos intradía asimétrico de Short-Gamma (horas 11:00–15:00,
#      nunca a las 10:00 para evitar el hueco nocturno, máx. 1 disparo por día):
#      Si el movimiento desde el cierre anterior supera Z_TAIL = 2,5 sigmas diarias,
#      se recalcula la cartera al spot actual (con IV ajustada causalmente por
#      spot-vol). Solo si la cartera tiene gamma negativa (short gamma) y la
#      desviación supera 2× la banda del último cierre, se cubre medio paso
#      (50 %) hacia el objetivo. Así se acota la convexidad en jornadas extremas
#      sin generar ruido ni comisiones en días normales.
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
        last_s_eod=None, last_iv_mean=0.16, last_band=None, intraday_traded=False,
    )


def _retrocede(ts):
    ult = _mem.get('ts_ultimo')
    return ult is not None and ts < ult


K_SPOT_VOL = 0.20     # puntos de IV que sube la vol por cada 1 % que cae el SPX (pendiente spot-vol)
N_PRIOR = 20          # días de peso del valor inicial al estimar la volatilidad del P&L cubierto
H_DIAS = 5.0          # horizonte del suelo de la banda: una semana de mercado (5 días)
ALPHA_RV = 0.10       # peso de cada día nuevo en la media exponencial de la varianza realizada (~10 días)

# Parámetros del cortacircuitos intradía (invariantes a escala de cartera)
Z_TAIL = 2.5          # umbral de cola intradía en sigmas diarias desde el cierre anterior
MULT_BAND_INTRA = 2.0 # múltiplo de la banda EOD exigido para actuar intradía
STEP_INTRA = 0.5      # fracción del ajuste ejecutada intradía (medio paso)
HORAS_INTRA = (11, 12, 13, 14, 15)  # excluye 10:00 (hueco nocturno) y 16:00 (cierre)


def _a_nucleo(estado) -> float:
    if len(estado['historial_spot']) == 1 or not _mem or _retrocede(estado['timestamp']):
        _reiniciar()                                     # simulación nueva (o caché vacía o reloj hacia atrás)
    _mem['ts_ultimo'] = estado['timestamp']

    S, pos = estado['spot'], estado['pos_actual']
    fecha = estado['fecha']

    # Guardo los precios horarios de HOY (solo los ya vistos: nada del futuro)
    if _mem['fecha_dia'] != fecha:
        _mem['fecha_dia'] = fecha
        _mem['spots_dia'] = [S]
        _mem['intraday_traded'] = False
    else:
        _mem['spots_dia'].append(S)

    # P&L de mi cobertura barra a barra (para medir mi propio riesgo diario)
    if _mem['spot_prev'] is not None:
        _mem['pnl_cob'] += pos * (S - _mem['spot_prev'])
    _mem['spot_prev'] = S

    # --- Cortacircuitos intradía asimétrico de Short-Gamma ---------------------------
    if not estado['es_cierre']:
        if (
            not _mem['intraday_traded']
            and _mem['last_s_eod'] is not None
            and _mem['last_band'] is not None
            and len(_mem['iv']) > 0
            and estado['hora'] in HORAS_INTRA
        ):
            d_logS = np.log(S / _mem['last_s_eod'])
            rv_d = np.sqrt(_mem['rv_var_d']) if _mem['rv_var_d'] else _mem['last_iv_mean'] / np.sqrt(252.0)
            sig_d = max(rv_d, _mem['last_iv_mean'] / np.sqrt(252.0))
            if abs(d_logS) > Z_TAIL * sig_d:
                delta_i = gamma_i = 0.0
                r_i, q_i = estado['r'], estado['q']
                for p in estado['cartera_activa'].itertuples():
                    T = (p.vencimiento - fecha).days / 365
                    if T <= 0:
                        continue
                    clave = (p.vencimiento, p.strike, p.tipo)
                    sig0 = _mem['iv'].get(clave, 0.18)
                    sig_adj = float(np.clip(sig0 - K_SPOT_VOL * d_logS, 0.04, 3.0))
                    g = griegas(S, p.strike, T, r_i, q_i, sig_adj, p.tipo)
                    n = p.contratos * MULT
                    delta_i += n * (g['delta'] - K_SPOT_VOL * 100.0 * g['vega'] / S)
                    gamma_i += n * g['gamma']
                obj_i = -delta_i
                if gamma_i < 0.0 and abs(obj_i - pos) > MULT_BAND_INTRA * _mem['last_band']:
                    _mem['intraday_traded'] = True
                    return pos + STEP_INTRA * (obj_i - pos)
        return pos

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
        delta += n * (g['delta'] - K_SPOT_VOL * 100.0 * g['vega'] / S)  # delta de mínima varianza
        gamma += n * g['gamma']
        vega += n * g['vega']
        iv_num += abs(n * g['vega']) * sig               # IV media de la cartera (ponderada por vega)
        iv_den += abs(n * g['vega'])
    objetivo = -delta                                    # posición en SPX que neutraliza la delta
    iv_mean = (iv_num / iv_den) if iv_den > 0 else 0.16

    # --- 3) Varianza realizada diaria a partir de los retornos HORARIOS de hoy --------
    if _mem['rv_var_d'] is None:                         # primer día: parto de la IV de la cartera
        _mem['rv_var_d'] = (iv_mean * iv_mean) / 252.0
    spots_d = _mem['spots_dia']
    if len(spots_d) >= 2:
        rets_h = np.diff(np.log(spots_d))
        rv_dia = 2.0 * float(np.sum(rets_h * rets_h))
        _mem['rv_var_d'] = ALPHA_RV * rv_dia + (1.0 - ALPHA_RV) * _mem['rv_var_d']
    rv_var_d = max(_mem['rv_var_d'], 1e-8)

    # --- 4) Banda de no-rebalanceo ---------------------------------------------------
    x = np.array(_mem['pnl_diario'])
    sigma_anual = np.sqrt(252 * (np.sum(x * x) + N_PRIOR * vega**2) / (len(x) + N_PRIOR))
    lam = 1.0 / (2.0 * max(sigma_anual, 1.0))            # aversión al riesgo coherente con la métrica
    coste = COSTE_BPS / 1e4

    h_ww = (1.5 * coste * S * gamma**2 / lam) ** (1.0 / 3.0)
    h_rv = coste / (2.0 * lam * S * H_DIAS * rv_var_d)
    banda = max(h_ww, h_rv)

    # Guardo referencias de cierre para el cortacircuitos del día siguiente
    _mem['last_s_eod'] = S
    _mem['last_iv_mean'] = iv_mean
    _mem['last_band'] = banda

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
        salida = _a_nucleo(estado)
    except Exception:
        FALLOS_BLINDAJE += 1
        return _seguro(pos, 0.0)
    ok = _seguro(salida, pos)
    if ok != salida:
        FALLOS_BLINDAJE += 1
    return ok
