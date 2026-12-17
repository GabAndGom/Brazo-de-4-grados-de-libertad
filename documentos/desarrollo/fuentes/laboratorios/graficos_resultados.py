#!/usr/bin/env python3
"""Gráficos de resultados para los informes 3, 6 y 8 (se guardan en la carpeta de cada laboratorio).

Usa solo datos reales que ya están en el repositorio:
  - historial de Git de la rama main (commits por semana y PR fusionados)
  - lab06: lazo_flotante_PLC_*.csv (PI en el PLC real) y corte_tren_*.csv (paros en la planta)
  - lab08: salida_estres_*.csv (prueba de estrés con Modbus TCP)
  - base brazo4gdl (PostgreSQL local), ciclos 10 a 24: telemetría real de la planta del 28/11 (lab06)

    python3 documentos/desarrollo/fuentes/laboratorios/graficos_resultados.py
"""
import csv
import datetime as dt
import glob
import os
import subprocess
from collections import Counter

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, '..', '..', '..', '..'))
LAB6 = os.path.join(RAIZ, 'documentos', 'laboratorios', 'lab06_control_discreto_y_middleware')
LAB8 = os.path.join(RAIZ, 'documentos', 'laboratorios', 'lab08_modbus_api_y_cierre')
LAB3 = os.path.join(RAIZ, 'documentos', 'laboratorios', 'lab03_git_y_modelo_er')

# Paleta categórica de referencia (validada) y tinta de texto
AZUL, NARANJA, AQUA, ROJO = '#2a78d6', '#eb6834', '#1baf7a', '#e34948'
GRIS, TINTA, TINTA2, FONDO = '#9a9890', '#0b0b0b', '#52514e', '#fcfcfb'

plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 11, 'axes.edgecolor': '#c9c7c0', 'axes.labelcolor': TINTA2,
    'xtick.color': TINTA2, 'ytick.color': TINTA2, 'axes.grid': True, 'grid.color': '#e6e4de', 'grid.linewidth': 0.8,
    'axes.spines.top': False, 'axes.spines.right': False, 'figure.facecolor': FONDO, 'axes.facecolor': FONDO,
    'axes.titleweight': 'bold', 'axes.titlesize': 12, 'axes.titlecolor': TINTA,
})


def leer(ruta):
    with open(ruta, encoding='utf-8') as f:
        return list(csv.DictReader(f))


def guardar(fig, ruta, fuente):
    fig.text(0.01, 0.01, 'Fuente: ' + fuente, fontsize=8.5, color=TINTA2)
    fig.savefig(ruta, dpi=150, facecolor=FONDO)
    plt.close(fig)
    print('figura', os.path.relpath(ruta, RAIZ))


# ------------------------------------------------------------------ 1. Git: trabajo colaborativo
def figura_git():
    salida = subprocess.run(['git', '-C', RAIZ, 'log', 'origin/main', '--since=2026-08-01', '--format=%ad|%s',
                             '--date=short'], capture_output=True, text=True, check=True).stdout.strip().splitlines()
    semanas, prs = Counter(), []
    for linea in salida:
        fecha, asunto = linea.split('|', 1)
        d = dt.date.fromisoformat(fecha)
        lunes = d - dt.timedelta(days=d.weekday())
        semanas[lunes] += 1
        if asunto.startswith('Merge pull request #'):
            prs.append(lunes)
    inicio, fin = min(semanas), max(semanas)
    xs, ys = [], []
    d = inicio
    while d <= fin:
        xs.append(d); ys.append(semanas.get(d, 0)); d += dt.timedelta(days=7)
    fig, ax = plt.subplots(figsize=(10, 4.6))
    fig.subplots_adjust(left=0.07, right=0.98, top=0.84, bottom=0.2)
    ax.bar(xs, ys, width=5, color=AZUL, edgecolor=FONDO, linewidth=2)
    for lunes, n in Counter(prs).items():
        ax.annotate(f'{n} PR', (lunes, semanas[lunes]), xytext=(0, 4), textcoords='offset points', ha='center',
                    fontsize=9, color=TINTA2)
    ax.set_ylabel('commits por semana')
    ax.grid(axis='x', visible=False)
    fig.suptitle(f'Git y GitHub: {sum(ys)} commits en main y {len(prs)} pull requests fusionados', x=0.07, ha='left',
                 fontsize=13, fontweight='bold', color=TINTA)
    ax.set_title('Barras: commits por semana (lunes de cada semana). Etiqueta: pull requests fusionados esa semana',
                 loc='left', fontsize=10, fontweight='normal', color=TINTA2)
    fig.autofmt_xdate(rotation=0, ha='center')
    guardar(fig, os.path.join(LAB3, 'git_commits_por_semana.png'), 'git log de la rama main (repositorio GabAndGom/Brazo-de-4-grados-de-libertad)')


# ------------------------------------------------------------------ 2. PI discreto en el PLC real
def figura_pi():
    ruta = sorted(glob.glob(os.path.join(LAB6, 'lazo_flotante_PLC_*.csv')))[-1]
    f = leer(ruta)
    k = [int(r['k']) for r in f]
    e = [float(r['e_simulado_mm']) for r in f]
    up = [float(r['u_plc_hz']) for r in f]
    ue = [float(r['u_esperado_hz']) for r in f]
    dif = max(float(r['diferencia_hz']) for r in f)
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(10, 6), sharex=True, gridspec_kw={'height_ratios': [1, 2]})
    fig.subplots_adjust(left=0.09, right=0.98, top=0.86, bottom=0.12, hspace=0.18)
    a1.step(k, e, where='post', color=GRIS, lw=2)
    a1.set_ylabel('error e(k)\n[mm]')
    a2.plot(k, ue, color=AZUL, lw=6, alpha=0.35, label='ecuación de diferencias (diseño)')
    a2.plot(k, up, 'o', color=NARANJA, ms=5, label='u(k) calculado por el PLC S7-200')
    a2.axhline(5000, color=GRIS, lw=1, ls='--'); a2.text(1, 5150, 'saturación 5000 Hz', fontsize=9, color=TINTA2)
    a2.annotate('sube 80 Hz por muestra\n(parte integral, Ki·Ts)', (5, 2000), xytext=(12, 3300), fontsize=9.5,
                color=TINTA2, arrowprops=dict(arrowstyle='-', color=GRIS))
    a2.set_ylabel('acción u(k) [Hz]'); a2.set_xlabel('muestra k (una cada Ts = 25 ms)')
    a2.legend(loc='lower left', frameon=False, fontsize=9.5)
    fig.suptitle('PI discreto en el PLC real: 60 pasos de lazo flotante', x=0.09, ha='left', fontsize=13,
                 fontweight='bold', color=TINTA)
    a1.set_title(f'Diferencia máxima PLC − ecuación: {dif:.4f}'.replace('.', ',') + ' Hz  ·  periodo medido Ts = 24,997 ms (programado 25 ms)',
                 loc='left', fontsize=10, fontweight='normal', color=TINTA2)
    guardar(fig, os.path.join(LAB6, 'pi_plc_lazo_flotante.png'), 'lab06/' + os.path.basename(ruta) + ' y ts_plc_20261215.txt')


# ------------------------------------------------------------------ 3. Corte del tren de pulsos
def _evento(filas, prueba):
    for a, b in zip(filas, filas[1:]):
        if prueba == 'reset' and a['I0.6'] == '0' and b['I0.6'] == '1':
            return float(b['t_s'])
        if prueba == 'selector' and a['I0.5'] == '1' and b['I0.5'] == '0':
            return float(b['t_s'])
        if prueba in ('seta', 'cable') and a['conectado'] == 'True' and b['conectado'] == 'False':
            return float(b['t_s'])
    return None


def figura_corte():
    casos = [('paro_I06', 'reset', 'Pulsador «Reset» (I0.6)', 'se detiene en < 0,1 s', AQUA),
             ('selector', 'selector', 'Selector a manual (I0.5)', 'se detiene en < 0,1 s', AQUA),
             ('seta', 'seta', 'Seta de emergencia', 'corta la energía del PLC: para al instante', AQUA),
             ('cable', 'cable', 'Cable USB-PPI desconectado', 'watchdog del PLC: para (~2 s)', AQUA)]
    fig, ejes = plt.subplots(1, 5, figsize=(15, 4.4), sharey=True)
    fig.subplots_adjust(left=0.05, right=0.99, top=0.78, bottom=0.27, wspace=0.12)
    for ax, (arch, prueba, titulo, nota, color) in zip(ejes, casos):
        ruta = sorted(glob.glob(os.path.join(LAB6, f'corte_tren_{arch}_*.csv')))[-1]
        f = [r for r in leer(ruta) if r['app'] == 'ok']
        t0 = _evento(f, prueba)
        antes = [r for r in f if r['conectado'] == 'True' and float(r['t_s']) <= t0 and r['plc_estado'] == 'moviendo']
        t = [float(r['t_s']) - t0 for r in antes]
        x = [float(r['sX_mm']) for r in antes]
        ax.plot(t, x, color=AZUL, lw=2)
        ax.axvline(0, color=TINTA2, lw=1, ls='--')
        ax.plot([t[-1]], [x[-1]], 'o', color=color, ms=9, markeredgecolor=FONDO, markeredgewidth=2)
        ax.text(0.03, 0.96, f'se detuvo en ≈ {x[-1]:.0f} mm', transform=ax.transAxes, fontsize=9.5, va='top', color=TINTA)
        ax.set_title(titulo, loc='left', fontsize=10.5)
        ax.set_xlabel('tiempo desde el evento [s]')
        ax.set_xlim(-20, 3)
        ax.text(0.0, -0.27, '✓ ' + nota, transform=ax.transAxes, fontsize=9, color=TINTA2)
    # Stop rojo: no tiene efecto, el carro llega al final
    ax = ejes[4]
    ruta = sorted(glob.glob(os.path.join(LAB6, 'corte_tren_stop_2*.csv')))[-1]
    f = [r for r in leer(ruta) if r['app'] == 'ok' and r['plc_estado'] == 'moviendo']
    ini = os.path.join(LAB6, 'corte_tren_stop_arranque_20261215_1251.csv')
    t = [float(r['t_s']) for r in f]
    x = [float(r['sX_mm']) for r in f]
    ax.plot([v - t[-1] for v in t], x, color=AZUL, lw=2)
    ax.plot([0], [x[-1]], 'o', color=ROJO, ms=9, markeredgecolor=FONDO, markeredgewidth=2)
    ax.text(0.03, 0.96, 'llegó al final (160 mm)', transform=ax.transAxes, fontsize=9.5, va='top', color=TINTA)
    ax.set_title('Pulsador rojo «Stop» (I1.0)', loc='left', fontsize=10.5)
    ax.set_xlabel('tiempo hasta el final [s]')
    ax.set_xlim(-20, 3)
    ax.text(0.0, -0.27, '✗ no detiene: I1.0 es el jog de la base', transform=ax.transAxes, fontsize=9, color=ROJO)
    ejes[0].set_ylabel('posición del carro X [mm]')
    ejes[0].set_ylim(0, 175)
    fig.suptitle('Seguridad: corte del tren de pulsos con un movimiento en curso (carro X a 1000 Hz)', x=0.05,
                 ha='left', fontsize=13, fontweight='bold', color=TINTA)
    fig.text(0.05, 0.86, 'Línea: posición leída cada 0,1 s hasta el corte. Punto: donde se detuvo. Línea punteada: el evento.',
             fontsize=10, color=TINTA2)
    guardar(fig, os.path.join(LAB6, 'corte_tren_de_pulsos.png'), 'lab06/corte_tren_*.csv (registro_corte_tren.py) y resultados_corte_tren.md')


# ------------------------------------------------------------------ 4. Prueba de estrés con Modbus TCP
def figura_estres():
    ruta = sorted(glob.glob(os.path.join(LAB8, 'salida_estres_2*.csv')))[-1]
    f = leer(ruta)
    n = [int(r['n']) for r in f]
    dur = [float(r['duracion_s']) for r in f]
    hz = [int(r['f_hz']) for r in f]
    ok = sum(int(r['aceptada']) for r in f)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.8), gridspec_kw={'width_ratios': [3, 1]})
    fig.subplots_adjust(left=0.06, right=0.97, top=0.8, bottom=0.17, wspace=0.28)
    a1.bar(n, dur, color=AZUL, edgecolor=FONDO, linewidth=2)
    for i, (x, y, h) in enumerate(zip(n, dur, hz)):
        a1.text(x, y + 0.3, f'{h / 1000:g}k'.replace('.', ','), ha='center', fontsize=8, color=TINTA2)
    a1.set_xticks(n); a1.set_xlabel('movimiento (pose y frecuencia aleatorias)'); a1.set_ylabel('duración [s]')
    a1.grid(axis='x', visible=False)
    a1.set_title(f'{ok} de {len(f)} órdenes aceptadas, 0 errores del PLC (etiqueta: frecuencia en kHz)', loc='left',
                 fontsize=10, fontweight='normal', color=TINTA2)
    a2.bar(['correctas', 'con error'], [777, 0], color=[AQUA, ROJO], edgecolor=FONDO, linewidth=2, width=0.6)
    a2.text(0, 777 + 15, '777', ha='center', fontsize=11, fontweight='bold', color=TINTA)
    a2.text(1, 15, '0', ha='center', fontsize=11, fontweight='bold', color=TINTA)
    a2.set_ylim(0, 880); a2.set_ylabel('lecturas Modbus TCP'); a2.grid(axis='x', visible=False)
    a2.set_title('Modbus en paralelo\n(cada 0,2 s, mediana 1,1 ms)', loc='left', fontsize=10, fontweight='normal',
                 color=TINTA2)
    fig.suptitle('Prueba de estrés con la planta real: 20 poses aleatorias y Modbus TCP leyendo a la vez', x=0.06,
                 ha='left', fontsize=13, fontweight='bold', color=TINTA)
    fig.text(0.06, 0.865, 'Sin pérdida de pasos visible: la garra volvió a la marca de cinta de la pose de referencia.',
             fontsize=10, color=TINTA2)
    guardar(fig, os.path.join(LAB8, 'estres_modbus_planta.png'), 'lab08/' + os.path.basename(ruta) + ' y resultados_estres_planta.md')


# ------------------------------------------------------------------ 5. Telemetría real en PostgreSQL
def figura_telemetria():
    sql = ("select v.tag_isa, m.ciclo_id, extract(epoch from m.instante), m.valor from muestra m "
           "join variable v on v.id = m.variable_id where m.ciclo_id between 10 and 24 order by v.tag_isa, m.instante")
    try:
        filas = subprocess.run(['psql', '-d', 'brazo4gdl', '-At', '-F', ',', '-c', sql], capture_output=True, text=True,
                               check=True).stdout.strip().splitlines()
    except (OSError, subprocess.CalledProcessError) as ex:
        print('telemetría: sin acceso a la base brazo4gdl, no se dibuja', ex)
        return
    serie, por_ciclo = {}, {}
    for f in filas:
        tag, ciclo, t, v = f.split(',')
        serie.setdefault(tag, []).append((float(t), float(v)))
        por_ciclo.setdefault((tag, ciclo), []).append(float(t))
    t0 = min(p[0] for v in serie.values() for p in v)
    intervalos = []                                   # como la auditoría: dentro de cada ciclo y variable
    for ts in por_ciclo.values():
        intervalos += [b - a for a, b in zip(ts, ts[1:])]
    normal = sum(1 for d in intervalos if 0.99 <= d <= 1.01)
    pausas = sum(1 for d in intervalos if d > 2)
    otros = len(intervalos) - normal - pausas

    fig = plt.figure(figsize=(12, 7))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.25, 1], hspace=0.55, wspace=0.28, left=0.07, right=0.98, top=0.86, bottom=0.1)
    a1 = fig.add_subplot(gs[0, :])
    for tag, nombre, color in (('ZI-102', 'carro X', AZUL), ('ZI-103', 'carro Y', NARANJA)):
        xs, ys = [], []
        for (ta, va), (tb, vb) in zip(serie[tag], serie[tag][1:] + [(None, None)]):
            xs.append((ta - t0) / 60); ys.append(va)
            if tb is None or tb - ta > 2:                     # pausa: se corta la línea
                a1.plot(xs, ys, color=color, lw=1.4)
                xs, ys = [], []
        a1.plot([], [], color=color, lw=2, label=f'{tag} · {nombre}')
    a1.set_ylabel('posición [mm]'); a1.set_xlabel('minutos desde el inicio de la sesión (28/11, 09:24)')
    a1.legend(loc='upper right', frameon=False, ncol=2, fontsize=9.5)
    a1.set_title('Posición de los carros guardada en PostgreSQL, una muestra por segundo (los cortes son pausas sin brazo referenciado)',
                 loc='left', fontsize=10, fontweight='normal', color=TINTA2)

    a2 = fig.add_subplot(gs[1, 0])
    tags = sorted(serie)
    cant = [len(serie[t]) for t in tags]
    a2.bar(tags, cant, color=AZUL, edgecolor=FONDO, linewidth=2, width=0.6)
    for x, c in zip(tags, cant):
        a2.text(x, c + 80, f'{c:,}'.replace(',', ' '), ha='center', fontsize=9, color=TINTA)
    a2.set_ylim(0, max(cant) * 1.18); a2.set_ylabel('muestras'); a2.grid(axis='x', visible=False)
    a2.set_title(f'{sum(cant):,} muestras en 5 variables · 0 duplicadas · 0 fuera de rango'.replace(',', ' '), loc='left',
                 fontsize=10, fontweight='normal', color=TINTA2)

    a3 = fig.add_subplot(gs[1, 1])
    cats = ['1,00 s (±0,01)', 'otros < 2 s', 'pausas > 2 s']
    vals = [normal, otros, pausas]
    a3.barh(cats[::-1], vals[::-1], color=[AQUA, GRIS, GRIS][::-1], edgecolor=FONDO, linewidth=2, height=0.6)
    for y, v in zip(cats[::-1], vals[::-1]):
        a3.text(v + 300, y, f'{v:,}'.replace(',', ' '), va='center', fontsize=9.5, color=TINTA)
    a3.set_xlim(0, len(intervalos) * 1.15); a3.set_xlabel('intervalos entre muestras consecutivas'); a3.grid(axis='y', visible=False)
    a3.set_title(f'Periodo de registro: {100 * normal / len(intervalos):.1f} % exactamente cada 1 s'.replace('.', ','), loc='left',
                 fontsize=10, fontweight='normal', color=TINTA2)

    fig.suptitle('Middleware de telemetría con la planta real: del PLC a PostgreSQL sin perder ni repetir datos', x=0.07,
                 ha='left', fontsize=13, fontweight='bold', color=TINTA)
    guardar(fig, os.path.join(LAB6, 'telemetria_planta_real.png'),
            'base brazo4gdl, ciclos 10 a 24 (planta real, 28/11) · auditoria_insercion.sql')


if __name__ == '__main__':
    figura_git()
    figura_pi()
    figura_corte()
    figura_estres()
    figura_telemetria()
