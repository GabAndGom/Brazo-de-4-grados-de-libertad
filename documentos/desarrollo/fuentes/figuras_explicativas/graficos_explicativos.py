"""Gráficos explicativos animados (videos, diapositivas y figuras de los informes). Cada función recibe u en [0, 1] (avance del segmento)
y un dict de argumentos, y devuelve una imagen PIL del tamaño del área de contenido (VW x VH).

Datos: datos/barrido_sY.json (cinemática de web/js/cinematica.js, carro X = 0), datos/escalon_X_1000Hz_*.csv
(planta real), datos/medicion_calibre.csv (11 poses medidas a mano).
"""
import csv
import io
import json
import math
import os

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle, FancyArrowPatch
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
DAT = os.path.join(AQUI, 'datos')
VW, VH = 1840, 830
FONDO = '#FAFAF8'; TINTA = '#1F2933'; GRIS = '#8A94A3'; NAR = '#E0701A'; AZUL = '#2878D6'; VERDE = '#1BA37A'
ROJO = '#C8402E'; MORADO = '#8E5BC8'; AMAR = '#E8B21A'

plt.rcParams.update({'font.size': 19, 'axes.titlesize': 23, 'axes.labelsize': 20, 'font.family': 'DejaVu Sans',
                     'axes.spines.top': False, 'axes.spines.right': False, 'axes.edgecolor': '#B8BEC7',
                     'axes.grid': True, 'grid.color': '#E3E6EA', 'figure.facecolor': FONDO, 'axes.facecolor': FONDO,
                     'axes.titleweight': 'bold', 'axes.titlelocation': 'left'})


def ease(u):
    u = max(0.0, min(1.0, u)); return 1 - (1 - u) ** 3


def tramo(u, a, b):
    """Avance local 0..1 de u dentro de [a, b]."""
    return max(0.0, min(1.0, (u - a) / (b - a)))


def lienzo(**kw):
    return plt.figure(figsize=(VW / 100, VH / 100), dpi=100, **kw)


def a_imagen(fig):
    b = io.BytesIO(); fig.savefig(b, format='png', dpi=100, facecolor=fig.get_facecolor()); plt.close(fig)
    b.seek(0); return Image.open(b).convert('RGB').resize((VW, VH))


# ------------------------------------------------------------------ V2: mecanismo en movimiento
_BARRIDO = None
def barrido():
    global _BARRIDO
    if _BARRIDO is None:
        _BARRIDO = json.load(open(os.path.join(DAT, 'barrido_sY.json')))
    return _BARRIDO


def mecanismo(u, a):
    """0-0.62: carro Y 0 -> 170 (carro X = 0). 0.62-1: carro X 0 -> 170 con carro Y = 170."""
    B = barrido()
    if u < 0.62:
        sY = 170 * ease(tramo(u, 0.04, 0.58)); sX = 0.0
    else:
        sY = 170.0; sX = 170 * ease(tramo(u, 0.66, 0.95))
    i = sY; k0 = int(math.floor(i)); k1 = min(170, k0 + 1); w = i - k0
    def interp(get):
        return get(B[k0]) * (1 - w) + get(B[k1]) * w
    P = {n: (interp(lambda b: b['P'][n]['u']) + sX, interp(lambda b: b['P'][n]['h'])) for n in B[0]['P']}
    tcp = (interp(lambda b: b['r']) + sX, interp(lambda b: b['z']))
    phi = interp(lambda b: b['phi'])
    fig = lienzo(); ax = fig.add_axes([0.05, 0.1, 0.6, 0.84]); ax.set_aspect('equal')
    ax.set_xlim(-260, 860); ax.set_ylim(-20, 600)
    ax.set_xlabel('r [mm]'); ax.set_ylabel('z [mm]')
    ax.axhline(0, color='#9AA1AB', lw=5); ax.text(-250, 12, 'mesa', color=GRIS, fontsize=16)
    # rastro de la garra
    hasta = int(sY)
    ax.plot([b['r'] for b in B[:hasta + 1]], [b['z'] for b in B[:hasta + 1]], color=NAR, lw=2.5, ls='--', alpha=0.7)
    if sX > 0:
        ax.plot([B[170]['r'], tcp[0]], [B[170]['z'], tcp[1]], color=AZUL, lw=2.5, ls='--', alpha=0.7)
    A, Bp, C, E, A2, E2 = (P[n] for n in ('A', 'B', 'C', 'E', 'A2', 'E2'))
    # columna del carro X (soporte del pivote A) y riel
    ax.plot([A[0], A[0]], [0, A[1]], color='#5B6470', lw=10, solid_capstyle='butt')
    ax.add_patch(Rectangle((A[0] - 45, 0), 90, 28, color=AZUL, alpha=0.85))
    ax.text(A[0], 50 - 36, 'carro X', ha='center', va='center', color='white', fontsize=13, weight='bold')
    ax.plot([C[0] - 60, C[0] + 40], [C[1] + 14, C[1] + 14], color='#C2C8D0', lw=4)
    ax.add_patch(Rectangle((C[0] - 30, C[1] - 12), 60, 24, color=NAR, alpha=0.9))
    ax.text(C[0], C[1] + 40, 'carro Y mueve C', ha='center', color=NAR, fontsize=15, weight='bold')
    ax.plot([C[0], Bp[0]], [C[1], Bp[1]], color=GRIS, lw=5)                  # biela L12
    ax.plot([A[0], Bp[0]], [A[1], Bp[1]], color=TINTA, lw=8)                 # brazo corto a
    ax.plot([A[0], E[0]], [A[1], E[1]], color=TINTA, lw=8)                   # brazo L9
    ax.plot([A2[0], E2[0]], [A2[1], E2[1]], color='#9AA1AB', lw=3)           # varilla paralela
    ax.plot([E[0], tcp[0]], [E[1], tcp[1]], color=TINTA, lw=5)
    ax.plot([A[0], A2[0]], [A[1], A2[1]], color=VERDE, lw=4)                  # postes 14
    ax.plot([E[0], E2[0]], [E[1], E2[1]], color=VERDE, lw=4)
    for n, p in (('A', A), ('B', Bp), ('C', C), ('E', E)):
        ax.add_patch(Circle(p, 9, color='white', ec=TINTA, lw=2.5, zorder=5))
        ax.text(p[0] + 14, p[1] + 14, n, fontsize=18, weight='bold', color=TINTA, zorder=6)
    ax.add_patch(Circle(tcp, 11, color=ROJO, zorder=6)); ax.text(tcp[0] + 16, tcp[1] - 8, 'TCP', color=ROJO, weight='bold')
    # panel de lectura
    tx = fig.add_axes([0.69, 0.1, 0.29, 0.84]); tx.axis('off')
    filas = [('carro Y', f'{sY:6.1f} mm', NAR), ('carro X', f'{sX:6.1f} mm', AZUL), ('ángulo φ', f'{phi:6.1f}°', TINTA),
             ('alcance r', f'{tcp[0]:6.1f} mm', ROJO), ('altura z', f'{tcp[1]:6.1f} mm', ROJO)]
    tx.text(0, 0.97, 'Cinemática directa en vivo', fontsize=22, weight='bold', va='top')
    for j, (n, v, c) in enumerate(filas):
        y = 0.82 - j * 0.13
        tx.text(0, y, n, fontsize=21, color=GRIS, va='center'); tx.text(1, y, v, fontsize=26, color=c, weight='bold',
                                                                       ha='right', va='center', family='DejaVu Sans Mono')
    msg = ('el carro Y gira el brazo:\nla garra traza un arco' if u < 0.62 else 'el carro X traslada todo\nsin deformar el mecanismo')
    tx.text(0, 0.1, msg, fontsize=20, color=NAR if u < 0.62 else AZUL, weight='bold', va='center')
    return a_imagen(fig)


# ------------------------------------------------------------------ V3: identificación y gemelo
def _escalon():
    filas = [r for r in csv.DictReader(l for l in open(os.path.join(DAT, 'escalon_X_1000Hz_20261205_104205.csv'))
                                       if not l.startswith('#'))]
    t = np.array([float(r['t_s']) for r in filas]); est = np.array([float(r['posicion_mm']) for r in filas])
    cont = np.array([float(r['pulsos']) for r in filas]) / 200.0
    return t, est, cont


def estimada_vs_contada(u, a):
    t, est, cont = _escalon()
    fig = lienzo(); ax = fig.add_axes([0.08, 0.13, 0.88, 0.75])
    tf = t[0] + (t[-1] - t[0]) * ease(tramo(u, 0.03, 0.75)); m = t <= tf
    ax.plot(t[m], est[m], color=AZUL, lw=4, label='posición estimada por la app (integra la frecuencia)')
    ax.plot(t[m], cont[m], color=NAR, lw=4, label='cuenta de pulsos del PLC / 200 pulsos por mm')
    ax.set_xlim(0, 37); ax.set_ylim(-8, 185); ax.set_xlabel('tiempo desde la orden [s]'); ax.set_ylabel('posición [mm]')
    ax.set_title('Ensayo real a 1000 Hz: estimación continua y cuenta al final')
    ax.legend(loc='upper left', frameon=False, fontsize=18)
    if u > 0.78:
        al = ease(tramo(u, 0.78, 0.9))
        ax.annotate('34 000 pulsos = 170 mm\nlas dos terminan igual', xy=(35.6, 170), xytext=(23, 120), fontsize=19,
                    color=TINTA, alpha=al, arrowprops=dict(arrowstyle='->', color=TINTA, lw=2, alpha=al))
    return a_imagen(fig)


def ajuste_T(u, a):
    nf = np.array([34.0, 17.0, 11.333, 8.5]); T = np.array([34.543, 17.562, 11.953, 9.122])
    f = ['1000 Hz', '2000 Hz', '3000 Hz', '4000 Hz']
    fig = lienzo(); ax = fig.add_axes([0.08, 0.13, 0.55, 0.76])
    ax.plot([0, 37], [0, 37], color=GRIS, ls=':', lw=2, label='modelo ideal T = N/f')
    n = int(round(4 * ease(tramo(u, 0.02, 0.45))))
    for i in range(n):
        ax.plot(nf[i], T[i], 'o', ms=16, color=NAR, zorder=5)
        ax.text(nf[i] + 0.6, T[i] - 2.2, f[i], fontsize=17, color=TINTA)
    al = ease(tramo(u, 0.48, 0.62))
    if al > 0:
        x = np.linspace(0, 37, 10)
        ax.plot(x, 0.997 * x + 0.64, color=AZUL, lw=3.5, alpha=al, label='ajuste T = 0,997·N/f + 0,64 s')
    ax.set_xlim(0, 37); ax.set_ylim(0, 37); ax.set_xlabel('modelo N/f [s]   (N = 34 000 pulsos)')
    ax.set_ylabel('duración medida T [s]'); ax.set_title('Duración medida frente al modelo integrador')
    ax.legend(loc='upper left', frameon=False)
    tx = fig.add_axes([0.67, 0.13, 0.31, 0.76]); tx.axis('off')
    filas = [('f', 'medida', 'N/f')] + [(f[i], f'{T[i]:.3f} s', f'{nf[i]:.2f} s') for i in range(n)]
    for j, (c1, c2, c3) in enumerate(filas):
        y = 0.95 - j * 0.1; w = 'bold' if j == 0 else 'normal'
        tx.text(0, y, c1, weight=w, fontsize=20); tx.text(0.45, y, c2, weight=w, fontsize=20, ha='center')
        tx.text(0.85, y, c3, weight=w, fontsize=20, ha='center')
    if u > 0.62:
        al = ease(tramo(u, 0.62, 0.75))
        tx.text(0, 0.36, 'pendiente 0,997 ≈ 1', fontsize=21, color=AZUL, weight='bold', alpha=al)
        tx.text(0, 0.27, '→ integrador confirmado', fontsize=19, alpha=al)
        tx.text(0, 0.16, 'desfase fijo 0,64 s', fontsize=21, color=NAR, weight='bold', alpha=al)
        tx.text(0, 0.07, '→ arranque y comunicación', fontsize=19, alpha=al)
    return a_imagen(fig)


def zoh(u, a):
    Ts = 0.025; f = 4000; h = 1.25e-4
    fig = lienzo(); ax = fig.add_axes([0.08, 0.13, 0.6, 0.76])
    tmax = 0.25 * ease(tramo(u, 0.03, 0.7)) + 1e-4
    tt = np.linspace(0, tmax, 300)
    ax.plot(tt, f * tt / 200, color=AZUL, lw=3, label='continuo: velocidad constante (rampa)')
    k = np.arange(0, int(tmax / Ts) + 1)
    xs = h * f * k
    ax.step(k * Ts, xs, where='post', color=NAR, lw=3.5, label='discreto: x(k+1) = x(k) + h·u(k)')
    ax.plot(k * Ts, xs, 'o', color=NAR, ms=10)
    ax.set_xlim(0, 0.26); ax.set_ylim(0, 5.4); ax.set_xlabel('tiempo [s]  (una muestra cada Ts = 25 ms)')
    ax.set_ylabel('posición del carro [mm]'); ax.set_title('Retención de orden cero a 4000 Hz')
    ax.legend(loc='upper left', frameon=False)
    if len(k) > 2:
        ax.annotate('', xy=(2 * Ts, xs[2]), xytext=(2 * Ts, xs[1]), arrowprops=dict(arrowstyle='<->', color=TINTA, lw=2))
        ax.text(2 * Ts + 0.004, (xs[1] + xs[2]) / 2, '0,5 mm\npor muestra', fontsize=16, va='center')
    tx = fig.add_axes([0.72, 0.13, 0.27, 0.76]); tx.axis('off')
    tx.text(0, 0.92, r'$h = \dfrac{T_s}{200} = 1{,}25\cdot10^{-4}$', fontsize=27)
    tx.text(0, 0.80, 'mm por Hz y por muestra', fontsize=18, color=GRIS)
    tx.text(0, 0.62, r'$h\cdot u = 1{,}25\cdot10^{-4}\cdot 4000$', fontsize=24)
    tx.text(0, 0.52, r'$= 0{,}5$ mm', fontsize=26, color=NAR)
    if u > 0.72:
        tx.text(0, 0.3, 'Para un integrador la\ndiscretización es exacta:\nla escalera toca la rampa\nen cada muestra.',
                fontsize=19, alpha=ease(tramo(u, 0.72, 0.85)))
    return a_imagen(fig)


def _calibre():
    filas = [r for r in csv.DictReader(l for l in open(os.path.join(DAT, 'medicion_calibre.csv')) if not l.startswith('#'))]
    B = barrido()
    out = []
    for r in filas:
        th, sX, sY = float(r['theta_deg']), float(r['sX_mm']), float(r['sY_mm'])
        b = B[int(sY)]
        out.append(dict(pose=f'{th:.0f}° · {sX:.0f} · {sY:.0f}', sX=sX, sY=sY, rg=b['r'] + sX, zg=b['z'],
                        rm=float(r['r_medido_mm']), zm=float(r['z_medido_mm'])))
    return out


def fidelidad(u, a):
    D = _calibre(); fase = a.get('fase', 1)
    fig = lienzo()
    x = np.arange(len(D)); n = len(D) if fase == 2 else int(round(len(D) * ease(tramo(u, 0.05, 0.8))))
    for j, (cl, cm, nom, lim) in enumerate((('rg', 'rm', 'alcance r [mm]', (350, 720)), ('zg', 'zm', 'altura z [mm]', (0, 560)))):
        ax = fig.add_axes([0.06 + j * 0.48, 0.25, 0.42, 0.62])
        ax.bar(x[:n] - 0.2, [d[cl] for d in D[:n]], 0.4, color='#AFC8EA', label='gemelo (cinemática)')
        ax.bar(x[:n] + 0.2, [d[cm] for d in D[:n]], 0.4, color='#1F4E8C', label='medido en la planta')
        ax.set_xlim(-0.6, len(D) - 0.4); ax.set_ylim(*lim); ax.set_title(nom, loc='left')
        ax.set_xticks(x); ax.set_xticklabels([d['pose'] for d in D], rotation=60, ha='right', fontsize=13)
        ax.grid(axis='x', visible=False)
        if j == 0:
            ax.legend(loc='upper left', frameon=False, fontsize=16, ncol=2)
        if fase == 2:
            if j == 0:
                ax.add_patch(Rectangle((-0.5, 350), 3, 300, fill=False, ec=NAR, lw=3))
                ax.text(1, 660, 'carro X: pasos de 85 mm\nmedidos 83 y 85', ha='center', color=NAR, fontsize=15, weight='bold')
            else:
                ax.add_patch(Rectangle((5.5, 380), 3, 160, fill=False, ec=ROJO, lw=3))
                ax.text(7, 545, 'carro Y = 170: gemelo 518,\nmedido 452–482', ha='center', color=ROJO, fontsize=15,
                        weight='bold', va='bottom')
    fig.text(0.06, 0.94, 'Medición independiente en 11 poses (θ · carro X · carro Y)', fontsize=23,
             weight='bold')
    fig.text(0.06, 0.03, 'Fidelidad = 100·(1 − e_rms / 268 mm) = 82,3 %   (meta de la guía: 95 %)', fontsize=20,
             color=ROJO if fase == 2 else TINTA, weight='bold')
    return a_imagen(fig)


# ------------------------------------------------------------------ V5: PI
def plano_z(u, a):
    fig = lienzo(); ax = fig.add_axes([0.04, 0.08, 0.5, 0.86]); ax.set_aspect('equal')
    th = np.linspace(0, 2 * np.pi, 300); ax.plot(np.cos(th), np.sin(th), color=GRIS, lw=2)
    ax.axhline(0, color='#C9CED5', lw=1.5); ax.axvline(0, color='#C9CED5', lw=1.5)
    ax.set_xlim(-1.25, 1.25); ax.set_ylim(-1.15, 1.15); ax.set_xlabel('Re z'); ax.set_ylabel('Im z')
    ax.set_title('Plano z: dónde quedan los polos')
    ax.text(-0.95, 0.85, 'círculo unitario:\nadentro = estable', fontsize=16, color=GRIS)
    # ventana de zoom cerca de 1
    az = fig.add_axes([0.58, 0.3, 0.4, 0.6]); az.set_xlim(0.85, 1.03); az.set_ylim(-0.07, 0.07)
    az.axhline(0, color='#C9CED5', lw=1.5); az.plot(np.cos(th), np.sin(th), color=GRIS, lw=2)
    az.set_title('acercamiento cerca de z = 1'); az.set_yticks([])
    ax.add_patch(Rectangle((0.85, -0.07), 0.18, 0.14, fill=False, ec=NAR, lw=2))
    tx = fig.add_axes([0.58, 0.02, 0.4, 0.24]); tx.axis('off')
    p1 = tramo(u, 0.02, 0.15); p2 = tramo(u, 0.3, 0.42); p3 = tramo(u, 0.55, 0.85)
    if p1 > 0:
        for A in (ax, az):
            A.plot(1, 0, 'x', ms=22, mew=4, color=AZUL, alpha=ease(p1))
        az.text(1.0, 0.025, 'planta\n(integrador)', color=AZUL, ha='center', fontsize=15)
    if p2 > 0:
        az.plot(1, 0, 'x', ms=30, mew=4, color=VERDE, alpha=ease(p2))
        az.plot(0.95, 0, 'o', ms=18, mfc='none', mew=3.5, color=VERDE, alpha=ease(p2))
        az.text(0.95, -0.03, 'cero del PI\n0,95', color=VERDE, ha='center', fontsize=15, va='top')
        az.text(1.0, -0.03, 'polo del PI\n(integral)', color=VERDE, ha='center', fontsize=15, va='top')
    if p3 > 0:
        x = 1 - 0.1 * ease(p3)
        for A in (ax, az):
            A.plot(x, 0, 'X', ms=20, color=NAR, zorder=6)
        az.text(x, 0.025, 'lazo cerrado:\npolo doble', color=NAR, ha='center', fontsize=15, weight='bold')
        tx.text(0, 0.7, r'$(z-1)^2 + h\,b_0\,(z-0{,}95) = (z-0{,}9)^2$', fontsize=24)
        tx.text(0, 0.2, 'polos reales: no oscila (el cero 0,95 da un\nsobrepaso de 15 % en escalones chicos)', fontsize=17, color=NAR)
    return a_imagen(fig)


def ts_ventanas(u, a):
    v = [25.020, 25.019, 25.019, 24.897, 25.019, 25.019, 25.018, 25.019, 25.019, 24.897, 25.020]
    fig = lienzo(); ax = fig.add_axes([0.08, 0.14, 0.62, 0.74])
    n = int(round(len(v) * ease(tramo(u, 0.02, 0.6))))
    ax.bar(range(1, n + 1), v[:n], color=[AZUL if x > 25 else NAR for x in v[:n]], width=0.7)
    ax.axhline(25, color=TINTA, lw=2, ls='--'); ax.text(0.4, 25.035, '- - -  programado 25 ms', fontsize=16)
    ax.set_ylim(24.85, 25.05); ax.set_xlim(0.3, 11.7); ax.set_xticks(range(1, 12))
    ax.set_xlabel('ventana de 5,1 s'); ax.set_ylabel('periodo medio [ms]')
    ax.set_title('Periodo real de la interrupción, medido en el PLC')
    tx = fig.add_axes([0.74, 0.14, 0.25, 0.74]); tx.axis('off')
    al = ease(tramo(u, 0.6, 0.75))
    tx.text(0, 0.9, '2246 interrupciones', fontsize=22, weight='bold', alpha=al)
    tx.text(0, 0.8, 'en 56,14 s', fontsize=20, alpha=al)
    tx.text(0, 0.62, 'Ts = 24,997 ms', fontsize=28, weight='bold', color=VERDE, alpha=al)
    tx.text(0, 0.42, 'azul: 204 por ventana\nnaranja: 205 (una de más\npor el borde del conteo)', fontsize=17, alpha=al)
    tx.text(0, 0.18, 'la escala vertical va de\n24,85 a 25,05 ms:\ndiferencias de milésimas', fontsize=17, color=GRIS,
            alpha=al)
    return a_imagen(fig)


# ------------------------------------------------------------------ V7: arquitectura del middleware
def arquitectura(u, a):
    fase = a.get('fase', 1)
    fig = lienzo(); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 18.4); ax.set_ylim(0, 8.3); ax.axis('off')
    ax.grid(False)
    def caja(x, y, w, h, txt, sub, color, on=True):
        al = 1 if on else 0.25
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.05,rounding_size=0.25', fc=color, ec='none',
                                    alpha=0.95 * al))
        ax.text(x + w / 2, y + h * 0.62, txt, ha='center', va='center', color='white', fontsize=21, weight='bold', alpha=al)
        ax.text(x + w / 2, y + h * 0.27, sub, ha='center', va='center', color='white', fontsize=14, alpha=al)
    def flecha(p, q, txt='', on=True, k=0.0):
        al = 1 if on else 0.25
        ax.add_patch(FancyArrowPatch(p, q, arrowstyle='-|>', mutation_scale=28, lw=3, color=TINTA, alpha=al))
        if txt:
            ax.text((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + 0.3, txt, ha='center', fontsize=15, color=TINTA, alpha=al)
        if on:   # paquetes viajando
            for j in range(3):
                s = (u * 6 + j / 3 + k) % 1
                ax.plot(p[0] + (q[0] - p[0]) * s, p[1] + (q[1] - p[1]) * s, 'o', ms=12, color=NAR, zorder=6)
    f1 = True; f2 = fase >= 2; f3 = fase >= 3
    caja(0.4, 3.4, 3.0, 1.6, 'PLC S7-200', 'pulsos, finales, relés', '#5B6470')
    caja(5.0, 3.4, 3.6, 1.6, 'Lector', 'Python · ~6 lecturas/s', AZUL)
    caja(10.4, 5.8, 3.4, 1.6, 'Estado JSON', 'app web y gemelo 3D', VERDE)
    caja(10.4, 3.4, 3.4, 1.6, 'Registrador', 'hilo aparte · 1 muestra/s', NAR, f2)
    caja(10.4, 0.9, 3.4, 1.6, 'Cola de eventos', 'órdenes, sesiones, modo', '#B36B1F', f2)
    caja(15.0, 3.4, 3.1, 1.6, 'PostgreSQL', 'tabla muestra', '#2F4B7C', f2)
    caja(15.0, 0.9, 3.1, 1.6, 'Trigger', 'BEFORE INSERT: rangos', ROJO, f3)
    flecha((3.45, 4.2), (4.95, 4.2), 'PPI', f1)
    flecha((8.65, 4.6), (10.35, 6.4), '', f1, 0.2)
    flecha((8.65, 4.2), (10.35, 4.2), 'último estado', f2, 0.4)
    flecha((8.65, 3.8), (10.35, 1.9), '', f2, 0.6)
    flecha((13.85, 4.2), (14.95, 4.2), '', f2, 0.1)
    flecha((13.85, 1.7), (15.3, 3.35), '', f2, 0.3)
    flecha((16.55, 3.35), (16.55, 2.55), '', f3, 0.5)
    tit = {1: 'Paso 1: leer el PLC y publicar el estado', 2: 'Paso 2: guardar sin frenar la lectura',
           3: 'Paso 3: la base valida lo que entra'}[fase]
    ax.text(0.4, 7.7, tit, fontsize=26, weight='bold', color=TINTA)
    nota = {1: 'La lectura nunca espera a la base de datos.',
            2: 'Si PostgreSQL se pone lenta, solo se atrasa el hilo registrador.',
            3: 'INSERT parametrizado (%s): los valores nunca se pegan al texto SQL.'}[fase]
    ax.text(0.4, 0.35, nota, fontsize=19, color=GRIS)
    return a_imagen(fig)


# ------------------------------------------------------------------ V8: LQR
def _sim_lqr(K, ref=10.0, n=160, h=1.25e-4, sat=5000):
    x = 0.0; xs, us = [], []
    for _ in range(n):
        uu = max(-sat, min(sat, K * (ref - x))); xs.append(x); us.append(uu); x += h * uu
    return np.array(xs), np.array(us)


def carreras(u, a):
    casos = [(200, 198, AZUL), (1000, 939.5, VERDE), (5000, 3676, MORADO)]
    T = 3.0 * ease(tramo(u, 0.05, 0.85)); k = int(T / 0.025)
    fig = lienzo(); ax = fig.add_axes([0.04, 0.12, 0.6, 0.78]); ax.set_xlim(-1, 11.5); ax.set_ylim(-0.5, 3.3)
    ax.set_yticks([]); ax.set_xlabel('posición del carro [mm]'); ax.grid(axis='y', visible=False)
    ax.set_title(f'Escalón de 10 mm · t = {T:4.2f} s')
    ax.axvline(10, color=ROJO, lw=3, ls='--'); ax.text(10, 3.1, 'destino', color=ROJO, ha='center', fontsize=17)
    tx = fig.add_axes([0.67, 0.12, 0.32, 0.78]); tx.axis('off')
    tx.text(0, 0.97, 'frecuencia que pide el LQR', fontsize=19, weight='bold', va='top')
    for i, (rho, K, c) in enumerate(casos):
        xs, us = _sim_lqr(K); x = xs[min(k, len(xs) - 1)]; uu = us[min(k, len(us) - 1)]
        y = 2.4 - i * 1.05
        ax.plot([0, 10.5], [y - 0.25, y - 0.25], color='#C9CED5', lw=4)
        ax.add_patch(FancyBboxPatch((x - 0.45, y - 0.22), 0.9, 0.42, boxstyle='round,pad=0.02,rounding_size=0.1', fc=c))
        ax.text(-0.9, y + 0.38, f'ρ = {rho}', fontsize=18, color=c, weight='bold')
        llegado = np.argmax(np.abs(10 - xs) < 0.5) * 0.025 if np.any(np.abs(10 - xs) < 0.5) else None
        if llegado is not None and T >= llegado:
            ax.text(10.6, y - 0.05, f'llegó\n{llegado:.2f} s', fontsize=14, color=c, va='center')
        yy = 0.78 - i * 0.27
        tx.text(0, yy, f'ρ = {rho}  (K = {K:g})', fontsize=17, color=c, weight='bold')
        tx.add_patch(Rectangle((0, yy - 0.1), 0.7, 0.06, fc='#E3E6EA', transform=tx.transAxes))
        tx.add_patch(Rectangle((0, yy - 0.1), 0.7 * uu / 5000, 0.06, fc=c, transform=tx.transAxes))
        tx.text(0.73, yy - 0.07, f'{uu:5.0f} Hz', fontsize=15, va='center')
    tx.text(0, 0.0, 'barra llena = 5000 Hz (saturación)', fontsize=15, color=GRIS)
    return a_imagen(fig)


def decaimiento(u, a):
    p = 0.8826; k = np.arange(0, 33); e = 10 * p ** k
    n = int(round(len(k) * ease(tramo(u, 0.03, 0.55))))
    fig = lienzo(); ax = fig.add_axes([0.08, 0.14, 0.62, 0.74])
    ax.bar(k[:n], e[:n], color=[VERDE if x > 0.5 else NAR for x in e[:n]], width=0.75)
    ax.axhline(0.5, color=ROJO, ls='--', lw=2); ax.text(32, 0.7, '5 % del error inicial', color=ROJO, ha='right',
                                                         fontsize=17)
    ax.set_xlim(-0.8, 32.8); ax.set_ylim(0, 10.8); ax.set_xlabel('muestra k  (25 ms cada una)')
    ax.set_ylabel('error [mm]'); ax.set_title('Error con el polo en 0,883: se multiplica por 0,883 en cada muestra')
    if n > 24:
        ax.annotate('k = 24 → 0,6 s', xy=(24, e[24]), xytext=(20, 4.5), fontsize=20, color=NAR, weight='bold',
                    arrowprops=dict(arrowstyle='->', color=NAR, lw=2))
    tx = fig.add_axes([0.74, 0.14, 0.25, 0.74]); tx.axis('off')
    tx.text(0, 0.9, r'$e_{k+1} = (1 - hK)\,e_k$', fontsize=26)
    tx.text(0, 0.76, r'$1 - hK = 0{,}883$', fontsize=26, color=VERDE)
    al = ease(tramo(u, 0.55, 0.7))
    tx.text(0, 0.56, r'$0{,}883^{24} \approx 0{,}05$', fontsize=26, alpha=al)
    tx.text(0, 0.42, r'$24 \times 25$ ms $= 0{,}6$ s', fontsize=24, alpha=al)
    al2 = ease(tramo(u, 0.72, 0.85))
    tx.text(0, 0.15, 'polo real y positivo:\nel error nunca cambia\nde signo → sin sobreimpulso', fontsize=18,
            alpha=al2, color=NAR)
    return a_imagen(fig)


def dos_carros(u, a):
    fase = a.get('fase', 1); h = 1.25e-4; Ts = 0.025
    fig = lienzo(); ax = fig.add_axes([0.04, 0.14, 0.62, 0.74]); ax.set_xlim(-5, 130); ax.set_ylim(-0.4, 3.2)
    ax.set_yticks([]); ax.set_xlabel('posición [mm]'); ax.grid(axis='y', visible=False)
    T = 2.6 * ease(tramo(u, 0.05, 0.8)); n = int(T / Ts)
    if fase in (1, 2):
        x, y = 20.0, 60.0; ref = 75.0
        for _ in range(n):
            uu = max(-5000, min(5000, 939.5 * (ref - x))); x += h * uu; y += h * uu
        ax.set_title('Hoy: un solo tren de pulsos para los dos carros')
        tren = 'mismo u(k) a los dos'
    else:
        x, y = 20.0, 60.0; rx, ry = 80.0, 30.0
        for _ in range(n):
            ux = max(-5000, min(5000, 939.5 * (rx - x))); uy = max(-5000, min(5000, 939.5 * (ry - y)))
            x += h * ux; y += h * uy
        ax.set_title('Propuesta: un tren de pulsos por eje')
        ax.axvline(rx, ymin=0.55, ymax=0.85, color=AZUL, ls='--', lw=2); ax.axvline(ry, ymin=0.1, ymax=0.4, color=NAR,
                                                                                     ls='--', lw=2)
        tren = 'u_X(k) y u_Y(k) independientes'
    for yy, pos, c, nom in ((2.2, x, AZUL, 'carro X'), (0.9, y, NAR, 'carro Y')):
        ax.plot([0, 125], [yy - 0.3, yy - 0.3], color='#C9CED5', lw=5)
        ax.add_patch(FancyBboxPatch((pos - 5, yy - 0.25), 10, 0.5, boxstyle='round,pad=0.02,rounding_size=0.15', fc=c))
        ax.text(pos, yy + 0.45, f'{nom}: {pos:5.1f} mm', ha='center', fontsize=17, color=c, weight='bold')
    ax.text(-4, 2.95, tren, fontsize=17, color=GRIS)
    tx = fig.add_axes([0.70, 0.14, 0.29, 0.74]); tx.axis('off')
    w = x - y
    if fase in (1, 2):
        tx.text(0, 0.9, r'$w = s_X - s_Y$', fontsize=30)
        tx.text(0, 0.72, f'w = {w:6.1f} mm', fontsize=32, weight='bold', color=ROJO, family='DejaVu Sans Mono')
        tx.text(0, 0.55, r'$w_{k+1} = w_k$', fontsize=30)
        if fase == 2:
            tx.text(0, 0.36, 'polo en 1 que ninguna\nganancia puede mover', fontsize=19, color=ROJO, weight='bold')
            tx.text(0, 0.12, '→ Riccati sin solución\nestabilizante para 3 ejes', fontsize=19)
    else:
        tx.text(0, 0.9, 'cada carro con su LQR', fontsize=22, weight='bold')
        tx.text(0, 0.72, f'w = {w:6.1f} mm', fontsize=32, weight='bold', color=VERDE, family='DejaVu Sans Mono')
        tx.text(0, 0.5, 'w ahora sí cambia:\nlos dos llegan a destinos\ndistintos', fontsize=19)
        tx.text(0, 0.2, 'requiere hardware nuevo:\nun tren de pulsos por eje', fontsize=19, color=VERDE)
    return a_imagen(fig)


GRAFICOS = {f.__name__: f for f in (mecanismo, estimada_vs_contada, ajuste_T, zoh, fidelidad, plano_z, ts_ventanas,
                                    arquitectura, carreras, decaimiento, dos_carros)}
