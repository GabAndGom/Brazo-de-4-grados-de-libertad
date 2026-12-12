#!/usr/bin/env python3
"""Movimientos reales del brazo (28/11/2026) tomados de la telemetría de la app, guía 4.

    python3 analisis_planta.py CARPETA_TELEMETRIA     extrae los tramos (necesita la base para las órdenes) y analiza
    python3 analisis_planta.py                        solo analiza datos/tramos_PLANTA_20261128.csv

Son movimientos de operación normal, no un ensayo escalón dedicado. Se conserva un tramo si: el PLC era el real y
respondía (sesiones con perfil "gemelo" en el registro), el selector estaba en remoto (I0.5 = 1), lo precede (<= 2,5 s)
una orden "mover" aceptada, no hay otra orden de movimiento hasta que termina, se mueve un solo eje, no cambia el
sentido, no hay huecos en la telemetría y el brazo estaba referenciado. Así quedan fuera el jog y el homing.
Limitaciones: 1 muestra por segundo; la posición es la cuenta de pulsos del PLC, no una medición independiente.
"""
import csv, datetime as dt, os, subprocess, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, 'datos', 'tramos_PLANTA_20261128.csv')
SESIONES = ['093716', '093915', '103831', '105408', '110502', '114649']
DIR = {'base': 2, 'X': 3, 'Y': 4}
CAB = ['sesion', 'orden_utc', 'primera_muestra_utc', 'eje', 'f_ordenada_hz', 'pulsos', 'muestras_en_mov']


def extraer(carpeta):
    o = subprocess.run(['psql', '-d', 'brazo4gdl', '-At', '-F', ',', '-c',
                        "select extract(epoch from instante), tipo from orden where aceptada and instante::date = '2026-11-28' "
                        "and tipo in ('mover','homing','detener') order by 1"], capture_output=True, text=True, check=True).stdout
    ordenes = [(float(a), b) for a, b in (l.split(',') for l in o.split())]
    seg = lambda r: dt.datetime.fromisoformat(r['instante_utc']).timestamp()
    filas, fuera = [], {}
    def no(m): fuera[m] = fuera.get(m, 0) + 1
    for s in SESIONES:
        R = [r for r in csv.DictReader(open(os.path.join(carpeta, f'telemetria_20261128_{s}.csv'))) if r['conectado'] == '1']
        i = 1
        while i < len(R) - 1:
            if not (R[i]['en_movimiento'] == '1' and R[i - 1]['en_movimiento'] == '0'):
                i += 1; continue
            j = i
            while j + 1 < len(R) and R[j + 1]['en_movimiento'] == '1': j += 1
            if j + 1 >= len(R): break
            T, a, b = R[i:j + 1], R[i - 1], R[j + 1]; t0, t1 = seg(T[0]), seg(b); ini = i; i = j + 1
            if max(seg(R[k + 1]) - seg(R[k]) for k in range(ini - 1, j + 1)) > 1.3: no('hueco en la telemetría'); continue
            if any(r['entradas'][5] != '1' for r in T): no('selector en manual (jog)'); continue
            if '0' in (a['referenciado'], b['referenciado']): no('sin referencia (homing)'); continue
            prev = [x for x in ordenes if t0 - 2.5 <= x[0] <= t0]
            if not prev or prev[-1][1] != 'mover': no('sin orden mover antes'); continue
            if any(prev[-1][0] < x[0] < t1 for x in ordenes): no('otra orden durante el movimiento'); continue
            d = {'base': int(b['pulsos_base']) - int(a['pulsos_base']), 'X': int(b['pulsos_x']) - int(a['pulsos_x']), 'Y': int(b['pulsos_y']) - int(a['pulsos_y'])}
            ejes = [e for e in d if d[e]]
            if len(ejes) != 1: no('varios ejes'); continue
            e = ejes[0]
            if len({r['salidas'][DIR[e]] for r in T}) > 1: no('cambio de sentido'); continue
            f = max(int(r['f_base_hz' if e == 'base' else 'f_xy_hz'] or 0) for r in T)
            iso = lambda t: dt.datetime.fromtimestamp(t, dt.timezone.utc).isoformat(timespec='milliseconds')
            filas.append([s, iso(prev[-1][0]), iso(t0), e, f, d[e], len(T)])
    with open(SALIDA, 'w', newline='') as fo:
        fo.write('# brazo XK-JS1-1, PLANTA REAL, 28/11/2026: movimientos de un eje en operación normal (telemetría de la app, 1 muestra/s)\n')
        w = csv.writer(fo, lineterminator='\n'); w.writerow(CAB); w.writerows(filas)
    print('conservados', len(filas), '| descartados', fuera)


def analizar():
    R = list(csv.DictReader(l for l in open(SALIDA) if l[0] != '#'))
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7.5, 4))
    for e, c in (('X', 'tab:blue'), ('Y', 'tab:green'), ('base', 'tab:orange')):
        Q = [r for r in R if r['eje'] == e]
        if len(Q) < 4: print(e, 'solo', len(Q)); continue
        p = np.array([abs(int(r['pulsos'])) for r in Q], float); n = np.array([int(r['muestras_en_mov']) for r in Q], float)
        f0 = {int(r['f_ordenada_hz']) for r in Q}; print(e, 'n', len(Q), 'f ordenadas', f0, 'pulsos', p.min(), p.max())
        rng = np.random.default_rng(1)
        aj = lambda i: np.polyfit(p[i], n[i], 1)
        m, b = aj(np.arange(len(p))); B = np.array([aj(rng.integers(0, len(p), len(p))) for _ in range(4000)])
        q = np.percentile(1 / B[:, 0], [2.5, 97.5]); qb = np.percentile(B[:, 1], [2.5, 97.5])
        ret = np.array([(dt.datetime.fromisoformat(r['primera_muestra_utc']) - dt.datetime.fromisoformat(r['orden_utc'])).total_seconds() for r in Q])
        print(f'   f_ef {1 / m:.0f} Hz [{q[0]:.0f}, {q[1]:.0f}]  ordenada {b:.2f} s [{qb[0]:.2f}, {qb[1]:.2f}]  rms {np.std(n - m * p - b):.2f} s  '
              f'orden->1.a muestra {ret.mean():.2f} s (menos 0,5 = {ret.mean() - .5:.2f} +- {1.96 * ret.std(ddof=1) / len(ret) ** .5:.2f})')
        ax.plot(p, n, 'o', color=c, label=f'{e} (n = {len(Q)})'); x = np.array([0, p.max()]); ax.plot(x, m * x + b, '-', color=c, lw=1)
    ax.set(xlabel='pulsos contados por el PLC', ylabel='duración [s] (±1 s)', title='Movimientos reales, 28/11/2026'); ax.grid(alpha=.3); ax.legend()
    fig.tight_layout(); fig.savefig(os.path.join(AQUI, 'datos', 'tramos_PLANTA_20261128.png'), dpi=150)


if __name__ == '__main__':
    if len(sys.argv) > 1: extraer(sys.argv[1])
    analizar()
