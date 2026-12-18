#!/usr/bin/env python3
"""Figuras de la cinemática con los nombres de las fórmulas sobre el propio brazo.

Dibuja el modelo 3D (brazo_xk-js1-1.glb) en proyección ortogonal y superpone los pivotes, longitudes y ángulos que
calcula web/js/cinematica.js para la misma pose, así cada símbolo queda sobre la pieza real.

    python3 graficos_cinematica.py
"""
import json
import math
import os
import subprocess
import sys

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import Arc, FancyArrowPatch

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'planta', 'modelo-3d'))
import dibujar_modelo as DM          # noqa: E402  (lectura del GLB y pose de cada nodo)

SAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'png')
Q = {'theta': 0, 'sX': 60, 'sY': 110}

AZUL, NAR, VERDE, ROJO, MORADO, TINTA = '#1f5fa0', '#e0701a', '#18946a', '#c0392b', '#6b4bb8', '#1b1b1b'
COLOR = {0: (0.80, 0.82, 0.85), 1: (0.60, 0.63, 0.68), 2: (0.22, 0.22, 0.24), 3: (0.76, 0.38, 0.05),
         4: (0.85, 0.72, 0.30), 5: (0.30, 0.30, 0.32)}


def cinematica(q):
    js = ("const K=require(process.argv[1]);const f=K.directa(JSON.parse(process.argv[2]));"
          "console.log(JSON.stringify({f:f,P:K.parametros,D:K.derivados}))")
    out = subprocess.run(['node', '-e', js, os.path.join(REPO, 'web', 'js', 'cinematica.js'), json.dumps(q)],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def triangulos(q):
    nodos = DM.leer_glb(DM.GLB)
    tris, _ = DM.triangulos(nodos, q, garra_cerrada=True)
    out = []
    for t, mat in tris:
        p = t[:, :, [0, 2, 1]] * [1, -1, 1] * 1000      # (X adelante, Y = -z glTF, Z arriba) en mm
        out.append((p, mat))
    return out


def dibujar_modelo(ax, tris, ejes, prof, sentido=1, palido=0.45):
    """Proyección ortogonal: ejes = (i, j) de las coordenadas a dibujar; prof = eje de profundidad."""
    polys, cols, depth = [], [], []
    luz = np.array([0.35, -0.6, 0.75]); luz /= np.linalg.norm(luz)
    for p, mat in tris:
        n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
        n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
        k = 0.55 + 0.45 * np.abs(n @ luz)
        base = np.array(COLOR.get(mat, (0.8, 0.8, 0.8)))
        c = np.clip(base[None, :] * k[:, None], 0, 1)
        c = c * (1 - palido) + palido                      # más claro: el modelo queda de fondo
        polys.append(p[:, :, list(ejes)]); cols.append(c); depth.append(p[:, :, prof].mean(1) * sentido)
    polys = np.concatenate(polys); cols = np.concatenate(cols); depth = np.concatenate(depth)
    orden = np.argsort(depth)
    ax.add_collection(PolyCollection(polys[orden], facecolors=cols[orden], edgecolors=cols[orden], linewidths=0.15))


def punto(ax, xy, nombre, dx=8, dy=8, color=TINTA, ha='left'):
    ax.plot(*xy, 'o', ms=7, color='white', mec=color, mew=2, zorder=20)
    ax.text(xy[0] + dx, xy[1] + dy, nombre, fontsize=13, fontweight='bold', color=color, ha=ha, zorder=21,
            bbox=dict(boxstyle='round,pad=0.15', fc='white', ec='none', alpha=0.85))


def barra(ax, a, b, nombre, color, off=(0, 0), lw=3.2, ha='center'):
    ax.plot([a[0], b[0]], [a[1], b[1]], color=color, lw=lw, zorder=15, solid_capstyle='round')
    m = ((a[0] + b[0]) / 2 + off[0], (a[1] + b[1]) / 2 + off[1])
    ax.text(*m, nombre, fontsize=12.5, fontweight='bold', color=color, ha=ha, va='center', zorder=21,
            bbox=dict(boxstyle='round,pad=0.15', fc='white', ec='none', alpha=0.9))


def angulo(ax, c, r, a0, a1, nombre, color, rt=None):
    ax.add_patch(Arc(c, 2 * r, 2 * r, theta1=min(a0, a1), theta2=max(a0, a1), color=color, lw=2, zorder=16))
    am = math.radians((a0 + a1) / 2); rt = rt or r + 18
    ax.text(c[0] + rt * math.cos(am), c[1] + rt * math.sin(am), nombre, fontsize=13, color=color, fontweight='bold',
            ha='center', va='center', zorder=21, bbox=dict(boxstyle='round,pad=0.1', fc='white', ec='none', alpha=0.85))


def flecha(ax, a, b, nombre, color, off=(0, 0), fs=11.5):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle='<|-|>', mutation_scale=14, color=color, lw=1.8, zorder=17))
    ax.text((a[0] + b[0]) / 2 + off[0], (a[1] + b[1]) / 2 + off[1], nombre, fontsize=fs, color=color,
            fontweight='bold', ha='center', va='center', zorder=21,
            bbox=dict(boxstyle='round,pad=0.15', fc='white', ec='none', alpha=0.9))


# ====================================================================== figura 1: vista lateral anotada
def lateral(datos, tris):
    f, P, D = datos['f'], datos['P'], datos['D']
    pt = {k: (v['u'], v['h']) for k, v in f['puntos'].items()}
    A, B, C, E, A2, E2 = pt['A'], pt['B'], pt['C'], pt['E'], pt['A2'], pt['E2']
    TCP = (f['r'], f['z'])
    fig, ax = plt.subplots(figsize=(13, 8.2))
    dibujar_modelo(ax, tris, (0, 2), 1, sentido=-1)
    # eslabones de las fórmulas
    barra(ax, A, B, 'a', AZUL, off=(24, 36))
    barra(ax, B, C, '$L_{12}$ (biela 12)', ROJO, off=(0, 16))
    barra(ax, A, E, '$L_9$ (brazo 9)', NAR, off=(10, -22))
    barra(ax, A2, E2, '$L_{13}$ (varilla 13)', MORADO, off=(0, 17), lw=2.4)
    barra(ax, A, A2, '$L_{14}$', VERDE, off=(-26, 0), lw=2.4)
    barra(ax, E, E2, '$L_{14E}$', VERDE, off=(28, 0), lw=2.4)
    ax.plot([E[0], TCP[0]], [E[1], TCP[1]], color=TINTA, lw=1.4, ls='--', zorder=15)
    ax.text((E[0] + TCP[0]) / 2 + 10, (E[1] + TCP[1]) / 2 - 30, '$d_g$', fontsize=12.5, color=TINTA, ha='center', zorder=21)
    # pivotes
    punto(ax, A, 'A', dx=-30, dy=-24)
    punto(ax, B, 'B', dx=8, dy=10)
    punto(ax, C, 'C', dx=-28, dy=10)
    punto(ax, E, 'E', dx=6, dy=-26)
    punto(ax, A2, "A'", dx=-34, dy=4)
    punto(ax, E2, "E'", dx=8, dy=6)
    punto(ax, TCP, 'TCP (garra)', dx=10, dy=12, color=ROJO)
    # ángulos en A
    phi, psi = f['phi'], f['psi']
    ax.plot([A[0], A[0] + 120], [A[1], A[1]], color='#777', lw=1, ls=':', zorder=14)
    angulo(ax, A, 70, 0, phi, r'$\varphi$', NAR, rt=90)
    angulo(ax, A, 42, phi, psi, r'$\beta$', AZUL, rt=58)
    # inclinación de la pinza
    ax.plot([E[0], E[0] + 90], [E[1], E[1]], color='#777', lw=1, ls=':', zorder=14)
    g = f['gamma']
    if abs(g) > 0.5:
        angulo(ax, E, 55, 0, g, r'$\gamma$', MORADO, rt=80)
    # desplazamientos de los carros
    u5_0 = D['u5_0']
    yX = 150
    flecha(ax, (u5_0, yX), (u5_0 + Q['sX'], yX), f"$s_X$ = {Q['sX']} mm", AZUL, off=(0, 15))
    ax.text(u5_0, yX - 18, 'placa 5 con $s_X$ = 0', fontsize=9, color='#555', ha='center')
    C0u = A[0] + P['recorridoY'] * 0 + (D['carreraLibre'] - 2 * P['holgura']) + D['cu0']
    yY = C[1] + 48
    flecha(ax, (C0u, yY), (C[0], yY), f"$s_Y$ = {Q['sY']} mm", ROJO, off=(0, 15))
    ax.plot([C0u, C0u], [C[1], yY], color=ROJO, lw=1, ls=':')
    ax.text(C0u + 4, C[1] - 6, 'C con $s_Y$ = 0', fontsize=9, color='#555', ha='left', va='top')
    # r y z de la garra, desde el eje de giro sobre la mesa
    ax.axvline(0, color='#555', lw=1, ls='-.', zorder=13)
    ax.text(4, 8, 'eje de giro (θ)', fontsize=10, color='#555', rotation=90, va='bottom')
    ax.axhline(0, color='#555', lw=1.2, zorder=13)
    flecha(ax, (0, -28), (TCP[0], -28), f"r = {f['r']:.0f} mm", TINTA, off=(0, -16))
    flecha(ax, (TCP[0] + 70, 0), (TCP[0] + 70, TCP[1]), f"z = {f['z']:.0f} mm", TINTA, off=(46, 0))
    ax.plot([TCP[0], TCP[0] + 75], [TCP[1], TCP[1]], color='#999', lw=0.8, ls=':')
    ax.set_aspect('equal'); ax.set_xlim(-430, TCP[0] + 170); ax.set_ylim(-70, 520); ax.axis('off')
    ax.set_title(f"Vista lateral del brazo con los elementos de la cinemática  (pose: θ = 0°, $s_X$ = {Q['sX']} mm, "
                 f"$s_Y$ = {Q['sY']} mm → φ = {phi:.1f}°, γ = {g:.1f}°)", fontsize=12, loc='left', fontweight='bold')
    nota = ('A: pivote del brazo 9 sobre la placa delantera 5 (viaja con el carro X)   ·   C: pivote de la biela 12 '
            'en el bloque 1 (carro Y)\nB: unión de la biela con la escuadra 8   ·   E: unión del brazo con la pinza   ·   '
            "A', E': extremos de la varilla 13 (postes 14)   ·   TCP: punto de trabajo de la garra")
    fig.text(0.01, 0.015, nota, fontsize=9.5, color='#333')
    fig.subplots_adjust(left=0.01, right=0.99, top=0.94, bottom=0.08)
    fig.savefig(os.path.join(SAL, 'cinematica_lateral_anotada.png'), dpi=160)
    plt.close(fig)
    print('cinematica_lateral_anotada.png')


# ====================================================================== figura 2: triángulo A-B-C (ley de cosenos)
def triangulo(datos, tris):
    f, P, D = datos['f'], datos['P'], datos['D']
    pt = {k: (v['u'], v['h']) for k, v in f['puntos'].items()}
    A, B, C = pt['A'], pt['B'], pt['C']
    fig, ax = plt.subplots(figsize=(12, 6.4))
    dibujar_modelo(ax, tris, (0, 2), 1, sentido=-1, palido=0.6)
    ax.fill([A[0], B[0], C[0]], [A[1], B[1], C[1]], color=AZUL, alpha=0.10, zorder=14)
    barra(ax, A, B, 'a = 134,1 mm', AZUL, off=(42, -6))
    barra(ax, B, C, '$L_{12}$ = 230 mm', ROJO, off=(0, 16))
    d = math.dist(A, C)
    barra(ax, A, C, f'd = {d:.0f} mm', VERDE, off=(-6, -20), lw=2.2)
    # componentes de C - A
    ax.plot([A[0], C[0]], [A[1], A[1]], color='#666', lw=1, ls='--', zorder=15)
    ax.plot([C[0], C[0]], [A[1], C[1]], color='#666', lw=1, ls='--', zorder=15)
    ax.text((A[0] + C[0]) / 2, A[1] - 16, '$g + c_{u0}$', fontsize=12, ha='center', color='#333', zorder=21)
    ax.text(C[0] - 12, (A[1] + C[1]) / 2, '$c_h$', fontsize=12, ha='right', va='center', color='#333', zorder=21)
    punto(ax, A, 'A', dx=4, dy=-26)
    punto(ax, B, 'B', dx=8, dy=8)
    punto(ax, C, 'C', dx=-24, dy=10)
    ang_AC = math.degrees(math.atan2(C[1] - A[1], C[0] - A[0]))
    ang_AB = math.degrees(math.atan2(B[1] - A[1], B[0] - A[0]))
    angulo(ax, A, 48, ang_AB, ang_AC, r'$\alpha$', VERDE, rt=66)
    angulo(ax, A, 26, 0, ang_AB, r'$\psi$', AZUL, rt=40)
    ax.plot([A[0], A[0] + 80], [A[1], A[1]], color='#777', lw=1, ls=':', zorder=14)
    texto = (r'$d=\sqrt{(g+c_{u0})^2+c_h^2}$' '\n\n'
             r'$\cos\alpha=\dfrac{a^2+d^2-L_{12}^2}{2\,a\,d}$' '\n\n'
             r'$\psi=\mathrm{atan2}(c_h,\ g+c_{u0})-\alpha$' '\n\n'
             r'$\varphi=\psi-\beta$')
    ax.text(0.985, 0.5, texto, transform=ax.transAxes, fontsize=14, ha='right', va='center',
            bbox=dict(boxstyle='round,pad=0.6', fc='white', ec='#ccc'))
    ax.set_aspect('equal'); ax.set_xlim(-150, 560); ax.set_ylim(150, 470); ax.axis('off')
    ax.set_title('Paso 2 de la cinemática directa: el triángulo A–B–C se cierra con la ley de cosenos', fontsize=12.5,
                 loc='left', fontweight='bold')
    fig.text(0.01, 0.02, 'Se conocen los tres lados: a y $L_{12}$ son piezas rígidas y d sale de la posición del carro Y.\n'
             'Con ellos sale el ángulo α en A, y de ahí el ángulo ψ de la recta A–B y el ángulo φ del brazo.',
             fontsize=10, color='#333')
    fig.subplots_adjust(left=0.01, right=0.99, top=0.93, bottom=0.1)
    fig.savefig(os.path.join(SAL, 'cinematica_triangulo_abc.png'), dpi=160)
    plt.close(fig)
    print('cinematica_triangulo_abc.png')


# ====================================================================== figura 3: vista superior (θ, r, X, Y)
def superior():
    q = {'theta': 35, 'sX': Q['sX'], 'sY': Q['sY']}
    datos = cinematica(q)
    f = datos['f']
    tris = triangulos(q)
    fig, ax = plt.subplots(figsize=(10, 8.4))
    dibujar_modelo(ax, tris, (0, 1), 2, sentido=1)
    th = math.radians(q['theta'])
    X, Y = f['r'] * math.cos(th), f['r'] * math.sin(th)
    ax.axhline(0, color='#555', lw=1.1, zorder=13); ax.axvline(0, color='#555', lw=1.1, zorder=13)
    ax.annotate('', xy=(620, 0), xytext=(0, 0), arrowprops=dict(arrowstyle='-|>', color='#333', lw=1.4))
    ax.annotate('', xy=(0, 420), xytext=(0, 0), arrowprops=dict(arrowstyle='-|>', color='#333', lw=1.4))
    ax.text(628, -6, 'X\n(hacia el sensor\ninductivo, θ = 0)', fontsize=10.5, va='top', color='#333')
    ax.text(10, 425, 'Y', fontsize=12, color='#333')
    ax.plot([0, X], [0, Y], color=ROJO, lw=2.6, zorder=15)
    ax.text(X / 2 - 30, Y / 2 + 22, 'r', fontsize=15, color=ROJO, fontweight='bold', zorder=21)
    angulo(ax, (0, 0), 140, 0, q['theta'], 'θ', NAR, rt=165)
    ax.plot([X, X], [0, Y], color='#777', lw=1, ls='--'); ax.plot([0, X], [Y, Y], color='#777', lw=1, ls='--')
    ax.text(X, -22, 'X = r cos θ', fontsize=11, ha='center', color='#333')
    ax.text(-12, Y, 'Y = r sen θ', fontsize=11, ha='right', va='center', color='#333')
    punto(ax, (X, Y), 'TCP', dx=10, dy=10, color=ROJO)
    ax.set_aspect('equal'); ax.set_xlim(-260, 760); ax.set_ylim(-230, 520); ax.axis('off')
    ax.set_title(f"Vista superior: la base gira θ y la garra queda a una distancia r del eje  (θ = {q['theta']}°)",
                 fontsize=12.5, loc='left', fontweight='bold')
    fig.text(0.01, 0.02, 'El carro X y el carro Y fijan r y z en el plano del brazo (vista lateral); la base gira ese '
             'plano un ángulo θ.\nX, Y y Z = z son las coordenadas cartesianas de la garra.', fontsize=10, color='#333')
    fig.subplots_adjust(left=0.01, right=0.99, top=0.94, bottom=0.08)
    fig.savefig(os.path.join(SAL, 'cinematica_superior_theta.png'), dpi=160)
    plt.close(fig)
    print('cinematica_superior_theta.png')


if __name__ == '__main__':
    datos = cinematica(Q)
    tris = triangulos(Q)
    lateral(datos, tris)
    triangulo(datos, tris)
    superior()
