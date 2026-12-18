"""Animaciones del gemelo digital para las diapositivas (mismo estilo que graficos_explicativos.py).

Cada función recibe u en [0, 1] y un dict de argumentos y devuelve una imagen PIL de VW x VH.
Fuentes de los datos: manual técnico del gemelo (capítulos PPI, brazo_gemelo y cinemática),
programas/gemelo-digital/app/*.py, web/js/cinematica.js (barrido en datos/barrido_sY.json) y lab07/lqr_un_eje.py.
"""
import math

import numpy as np
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle, FancyArrowPatch

from graficos_explicativos import (lienzo, a_imagen, ease, tramo, barrido, FONDO, TINTA, GRIS, NAR, AZUL, VERDE,
                                   ROJO, MORADO, AMAR)

AZUL_O = '#2F4B7C'; GRAFITO = '#5B6470'


def _ejes_vacios(fig, xl, yl):
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, xl); ax.set_ylim(0, yl); ax.axis('off'); ax.grid(False)
    return ax


def _caja(ax, x, y, w, h, txt, sub='', color=AZUL, al=1.0, fs=19, fs2=13.5, borde=None):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.04,rounding_size=0.18', fc=color,
                                ec=borde or 'none', lw=4 if borde else 0, alpha=0.95 * al))
    if sub:
        ax.text(x + w / 2, y + h * 0.64, txt, ha='center', va='center', color='white', fontsize=fs, weight='bold', alpha=al)
        ax.text(x + w / 2, y + h * 0.28, sub, ha='center', va='center', color='white', fontsize=fs2, alpha=al,
                family='DejaVu Sans Mono')
    else:
        ax.text(x + w / 2, y + h / 2, txt, ha='center', va='center', color='white', fontsize=fs, weight='bold', alpha=al)


# ------------------------------------------------------------------ PPI: intercambio maestro-esclavo
PET = [('68', NAR), ('1b', NAR), ('1b', NAR), ('68', NAR), ('02', AZUL), ('00', AZUL), ('6c', AZUL),
       ('32', VERDE), ('01', VERDE), ('00', VERDE), ('00', VERDE), ('00', VERDE), ('01', VERDE), ('00', VERDE),
       ('0e', VERDE), ('00', VERDE), ('00', VERDE), ('04', MORADO), ('01', MORADO),
       ('12', GRAFITO), ('0a', GRAFITO), ('10', GRAFITO), ('02', GRAFITO), ('00', ROJO), ('28', ROJO), ('00', GRAFITO),
       ('01', GRAFITO), ('84', ROJO), ('00', ROJO), ('23', ROJO), ('00', ROJO), ('b3', AMAR), ('16', NAR)]


def ppi_intercambio(u, a):
    """Lectura de 40 bytes desde VB1120: petición, acuse, sondeo, respuesta; con los tiempos medidos."""
    fig = lienzo(); ax = _ejes_vacios(fig, 18.4, 8.3)
    ax.text(0.3, 7.8, 'PPI: una lectura del estado del PLC (9,6 kbit/s)', fontsize=25, weight='bold', color=TINTA)
    xa, xb = 1.6, 7.6
    _caja(ax, xa - 1.2, 6.55, 2.4, 0.8, 'PC · maestro 0', color=AZUL, fs=16)
    _caja(ax, xb - 1.2, 6.55, 2.4, 0.8, 'PLC · esclavo 2', color=GRAFITO, fs=16)
    ax.plot([xa, xa], [1.6, 6.5], color='#B8BEC7', ls='--', lw=2); ax.plot([xb, xb], [1.6, 6.5], color='#B8BEC7', ls='--', lw=2)
    msgs = [(xa, xb, 5.9, 5.55, 'SD2 petición S7 · 33 bytes', '38 ms', NAR, 0.00, 0.22),
            (xb, xa, 5.0, 4.8, 'E5 · acuse «recibido»', '1 ms', VERDE, 0.24, 0.30),
            (xa, xb, 3.7, 3.45, 'SD1 sondeo · 6 bytes', '7 ms', AZUL, 0.40, 0.48),
            (xb, xa, 2.9, 2.1, 'SD2 respuesta · 67 bytes (40 de datos)', '77 ms', MORADO, 0.50, 0.80)]
    t_ms = 0.0
    tiempos = [38, 1, 7, 77]
    for (x0, x1, y0, y1, txt, dur, c, t0, t1), tm in zip(msgs, tiempos):
        s = tramo(u, t0, t1)
        if s <= 0:
            continue
        xe = x0 + (x1 - x0) * s; ye = y0 + (y1 - y0) * s
        ax.add_patch(FancyArrowPatch((x0, y0), (xe, ye), arrowstyle='-|>', mutation_scale=26, lw=3.5, color=c))
        ax.text((x0 + x1) / 2, max(y0, y1) + 0.18, txt, ha='center', fontsize=15.5, color=c, weight='bold')
        ax.text(x1 + (0.25 if x1 > x0 else -0.25), y1, dur, ha='left' if x1 > x0 else 'right', va='center',
                fontsize=14, color=GRIS)
        t_ms += tm * s
    # silencio entre tramas
    if u > 0.31:
        al = ease(tramo(u, 0.31, 0.38))
        ax.add_patch(Rectangle((xa - 0.12, 4.0), 0.24, 0.6, fc=AMAR, alpha=0.8 * al))
        ax.text(xa + 0.3, 4.3, 'silencio ≈150 bits (16 ms)', ha='left', va='center', fontsize=13.5, color='#9A7A10',
                alpha=al)
        t_ms += 16 * tramo(u, 0.31, 0.38)
    if u > 0.83:
        al = ease(tramo(u, 0.83, 0.9))
        ax.text((xa + xb) / 2, 1.05, 'si aún no tiene la respuesta, el PLC contesta E5 y la PC repite el sondeo (hasta 8 veces)', ha='center', fontsize=14,
                color=GRIS, alpha=al)
    t_ms *= 155 / 139          # con los retardos de cada lado, lo medido en la planta: 155 ms
    ax.text(0.3, 0.25, f'tiempo acumulado: {t_ms:5.0f} ms   (≈ 6 lecturas por segundo)', fontsize=19, color=TINTA,
            weight='bold', family='DejaVu Sans Mono')
    # bytes de la petición
    ax.text(10.0, 6.85, 'La petición, byte a byte', fontsize=20, weight='bold', color=TINTA)
    n = int(round(len(PET) * ease(tramo(u, 0.02, 0.22))))
    for i, (b, c) in enumerate(PET[:n]):
        fila, col = divmod(i, 11)
        x = 10.0 + col * 0.74; y = 6.0 - fila * 0.75
        ax.add_patch(FancyBboxPatch((x, y), 0.64, 0.55, boxstyle='round,pad=0.01,rounding_size=0.08', fc=c, ec='none'))
        ax.text(x + 0.32, y + 0.27, b, ha='center', va='center', color='white', fontsize=15, family='DejaVu Sans Mono',
                weight='bold')
    ley = [(NAR, 'delimitadores 68 … 16 y longitud (27)'), (AZUL, 'destino 02, origen 00, control 6C'),
           (VERDE, 'cabecera S7: petición, 14 bytes de parámetros'), (MORADO, 'función 04 = leer, 1 zona'),
           (ROJO, '40 bytes (0x28), área V (0x84), bit 8960 = VB1120'), (AMAR, 'FCS: suma módulo 256 = 0xB3')]
    al = ease(tramo(u, 0.2, 0.3))
    for j, (c, t) in enumerate(ley):
        y = 3.35 - j * 0.48
        ax.add_patch(Rectangle((10.0, y - 0.13), 0.32, 0.3, fc=c, alpha=al))
        ax.text(10.5, y + 0.02, t, va='center', fontsize=15, color=TINTA, alpha=al)
    return a_imagen(fig)


# ------------------------------------------------------------------ buzón de órdenes (memoria V del PLC)
BUZON = [('VB1100', 'orden', ['02'], 'mover'), ('VB1101', 'secuencia', ['05'], '5'), ('VW1102', 'latido', ['00', '07'], '7'),
         ('VD1104', 'pulsos base', ['00', '00', '00', '00'], '0'), ('VD1108', 'pulsos X', ['00', '00', '0f', 'a0'], '+4000'),
         ('VD1112', 'pulsos Y', ['ff', 'ff', 'f8', '30'], '−2000'), ('VW1116', 'ciclo X/Y', ['00', 'fa'], '250 µs'),
         ('VW1118', 'ciclo base', ['01', '90'], '400 µs')]


def buzon(u, a):
    fase = a.get('fase', 1)
    fig = lienzo(); ax = _ejes_vacios(fig, 18.4, 8.3)
    if fase == 1:
        ax.text(0.3, 7.8, 'La PC escribe una orden: 20 bytes en VB1100–VB1119', fontsize=25, weight='bold', color=TINTA)
        ax.text(0.3, 7.25, 'Ejemplo: mover X +20 mm (+4000 pulsos) e Y −10 mm (−2000 pulsos)', fontsize=18, color=GRIS)
        ax.text(0.3, 0.3, "brazo.py: struct.pack('>BBHiiiHH', orden, secuencia, latido, dθ, dX, dY, ciclo_xy, ciclo_z)",
                fontsize=16, color=TINTA, family='DejaVu Sans Mono')
        k = 0
        tot = sum(len(b) for _, _, b, _ in BUZON)
        n = int(round(tot * ease(tramo(u, 0.05, 0.7))))
        for j, (dirv, campo, bs, val) in enumerate(BUZON):
            y = 6.35 - j * 0.72
            ax.text(0.4, y + 0.25, dirv, fontsize=17, family='DejaVu Sans Mono', color=GRIS, va='center')
            ax.text(2.4, y + 0.25, campo, fontsize=17, color=TINTA, va='center')
            for i, b in enumerate(bs):
                on = k < n; k += 1
                x = 5.2 + i * 0.95
                ax.add_patch(FancyBboxPatch((x, y), 0.82, 0.52, boxstyle='round,pad=0.01,rounding_size=0.08',
                                            fc=NAR if on else '#E3E6EA', ec='none'))
                if on:
                    ax.text(x + 0.41, y + 0.26, b, ha='center', va='center', color='white', fontsize=16,
                            family='DejaVu Sans Mono', weight='bold')
            if k <= n:
                ax.text(9.2, y + 0.25, val, fontsize=18, color=NAR, weight='bold', va='center')
        al = ease(tramo(u, 0.72, 0.85))
        _caja(ax, 11.4, 4.2, 6.4, 2.4, 'PLC · SBR4 (modo remoto)', 'VB1101 ≠ VB1121 → orden nueva', GRAFITO, al, fs=19)
        ax.add_patch(FancyArrowPatch((10.6, 5.4), (11.3, 5.4), arrowstyle='-|>', mutation_scale=28, lw=3, color=TINTA,
                                     alpha=al))
        al2 = ease(tramo(u, 0.84, 0.95))
        for j, t in enumerate(['1. copia la secuencia como eco (VB1121)', '2. valida: referenciado, rango 0–34 000',
                               '3. ejecuta la máquina de pasos 10 → 15', '4. el latido debe cambiar cada < 2 s']):
            ax.text(11.5, 3.5 - j * 0.6, t, fontsize=16.5, color=TINTA, alpha=al2)
    else:
        ax.text(0.3, 7.8, 'El PLC publica su estado: la PC lee 40 bytes desde VB1120', fontsize=25, weight='bold',
                color=TINTA)
        filas = [('VB1120', 'estado', '0 reposo · 1 homing · 2 moviendo'), ('VB1121', 'eco de secuencia', 'la orden fue tomada'),
                 ('VB1122', 'banderas', 'referenciado, remoto, PTO ocupados, watchdog'),
                 ('VB1123', 'error', '1 ocupado · 2 fuera de rango · 3 watchdog'),
                 ('VD1124–1132', 'posición θ, X, Y', 'pulsos contados con signo'),
                 ('VB1138–1140', 'E/S', 'copia de IB0, IB1 y QB0'), ('VB1141', 'firma', '16#47 = programa del gemelo'),
                 ('VD1144–1152', 'tramo en curso', 'para interpolar mientras se mueve')]
        n = int(round(len(filas) * ease(tramo(u, 0.03, 0.6))))
        for j, (d, c, t) in enumerate(filas[:n]):
            y = 6.6 - j * 0.74
            ax.add_patch(FancyBboxPatch((0.4, y - 0.05), 10.6, 0.6, boxstyle='round,pad=0.01,rounding_size=0.08',
                                        fc='#EEF2F7' if j % 2 else '#F6F7F9', ec='none'))
            ax.text(0.6, y + 0.25, d, fontsize=16, family='DejaVu Sans Mono', color=AZUL, va='center', weight='bold')
            ax.text(3.3, y + 0.25, c, fontsize=16.5, color=TINTA, va='center', weight='bold')
            ax.text(6.0, y + 0.25, t, fontsize=14.5, color=GRIS, va='center')
        al = ease(tramo(u, 0.62, 0.78))
        _caja(ax, 11.8, 4.6, 6.0, 1.8, 'brazo.py · leer()', "struct.unpack('>iii', v[4:16])", AZUL, al)
        ax.add_patch(FancyArrowPatch((11.1, 4.5), (11.7, 5.3), arrowstyle='-|>', mutation_scale=28, lw=3, color=TINTA, alpha=al))
        al2 = ease(tramo(u, 0.78, 0.92))
        _caja(ax, 11.8, 2.2, 6.0, 1.8, 'de_pulsos()', 'θ = nZ / 190,3 · X = nX / 200', VERDE, al2)
        ax.add_patch(FancyArrowPatch((14.8, 4.55), (14.8, 4.05), arrowstyle='-|>', mutation_scale=28, lw=3, color=TINTA, alpha=al2))
        ax.text(11.8, 1.4, 'la posición es exacta mientras no\nse pierdan pasos: no hay encoder', fontsize=15.5, color=GRIS,
                alpha=al2)
    return a_imagen(fig)


# ------------------------------------------------------------------ cinemática inversa paso a paso
def _interp(B, sY):
    k0 = int(math.floor(sY)); k1 = min(170, k0 + 1); w = sY - k0
    return {k: B[k0][k] * (1 - w) + B[k1][k] * w for k in ('r', 'z', 'phi')}, k0, k1, w


def _dibujar_brazo(ax, B, sY, sX, color=TINTA, al=1.0, lw=7):
    q, k0, k1, w = _interp(B, sY)
    P = {n: (B[k0]['P'][n]['u'] * (1 - w) + B[k1]['P'][n]['u'] * w + sX,
             B[k0]['P'][n]['h'] * (1 - w) + B[k1]['P'][n]['h'] * w) for n in B[0]['P']}
    tcp = (q['r'] + sX, q['z'])
    A, Bp, C, E = P['A'], P['B'], P['C'], P['E']
    ax.plot([A[0], A[0]], [0, A[1]], color=GRAFITO, lw=lw + 2, alpha=al, solid_capstyle='butt')
    ax.plot([C[0], Bp[0]], [C[1], Bp[1]], color=GRIS, lw=lw - 3, alpha=al)
    ax.plot([A[0], Bp[0]], [A[1], Bp[1]], color=color, lw=lw, alpha=al)
    ax.plot([A[0], E[0]], [A[1], E[1]], color=color, lw=lw, alpha=al)
    ax.plot([E[0], tcp[0]], [E[1], tcp[1]], color=color, lw=lw - 2, alpha=al)
    return tcp, q


def inversa(u, a):
    B = barrido()
    X, Y, Z = 500.0, 200.0, 250.0
    th = math.degrees(math.atan2(Y, X)); r = math.hypot(X, Y)
    fig = lienzo()
    ax = fig.add_axes([0.07, 0.1, 0.53, 0.8]); ax.set_aspect('equal'); ax.set_xlim(-250, 760); ax.set_ylim(-20, 600)
    ax.set_xlabel('r [mm]'); ax.set_ylabel('z [mm]'); ax.axhline(0, color='#9AA1AB', lw=5)
    tx = fig.add_axes([0.63, 0.05, 0.36, 0.9]); tx.axis('off')
    tx.text(0, 0.98, 'Cinemática inversa en el gemelo', fontsize=22, weight='bold', va='top')
    tx.text(0, 0.9, f'objetivo: X = {X:.0f}, Y = {Y:.0f}, Z = {Z:.0f} mm', fontsize=17, color=ROJO, va='top')
    ax.plot([r], [Z], marker='X', ms=22, color=ROJO, zorder=8)
    ax.text(r + 14, Z + 18, 'objetivo', color=ROJO, fontsize=16, weight='bold')
    pasos = []
    # 1. base
    s1 = tramo(u, 0.02, 0.16)
    if s1 > 0:
        pasos.append(('1. θ = atan2(Y, X)', f'{th:6.2f}°', AZUL))
        pasos.append(('   r = √(X² + Y²)', f'{r:6.1f} mm', AZUL))
    # 2. bisección sobre el carro Y (z solo depende de sY)
    lo, hi = 0.0, 170.0; it = int(12 * ease(tramo(u, 0.18, 0.62)))
    for _ in range(it):
        m = (lo + hi) / 2
        if _interp(B, m)[0]['z'] < Z:
            lo = m
        else:
            hi = m
    sY = (lo + hi) / 2 if it else 85.0
    if u > 0.18:
        for s in (lo, hi):
            _dibujar_brazo(ax, B, s, 0.0, color='#B8BEC7', al=0.6, lw=4)
        tcp, q = _dibujar_brazo(ax, B, sY, 0.0, color=NAR, al=1.0)
        ax.axhline(Z, color=ROJO, ls=':', lw=2)
        pasos.append((f'2. bisección z(φ) = Z · it. {it:2d}', f'sY ∈ [{lo:5.1f}; {hi:5.1f}]', NAR))
        pasos.append(('   altura con ese sY', f'{q["z"]:6.1f} mm', NAR))
    else:
        tcp, q = _dibujar_brazo(ax, B, 0.0, 0.0)
    # 3. carro X
    s3 = ease(tramo(u, 0.66, 0.84))
    if u > 0.66:
        sX = (r - q['r']) * s3
        tcp, q = _dibujar_brazo(ax, B, sY, sX, color=VERDE)
        pasos.append(('3. sX = r − r(φ)', f'{(r - _interp(B, sY)[0]["r"]):6.2f} mm', VERDE))
        ax.add_patch(FancyArrowPatch((_interp(B, sY)[0]['r'], Z - 40), (_interp(B, sY)[0]['r'] + sX, Z - 40),
                                     arrowstyle='-|>', mutation_scale=22, lw=3, color=VERDE))
    ax.plot([tcp[0]], [tcp[1]], 'o', ms=14, color=ROJO if u > 0.84 else TINTA, zorder=9)
    if u > 0.86:
        sXf = r - _interp(B, sY)[0]['r']
        pasos.append(('4. a pulsos (aPulsos)', '', MORADO))
        pasos.append((f'   nZ = {th:.2f}° × 190,3', f'{round(th * 190.3):6d}', MORADO))
        pasos.append((f'   nX = {sXf:.2f} mm × 200', f'{round(sXf * 200):6d}', MORADO))
        pasos.append((f'   nY = {sY:.2f} mm × 200', f'{round(sY * 200):6d}', MORADO))
    for j, (t, v, c) in enumerate(pasos):
        y = 0.8 - j * 0.075
        tx.text(0, y, t, fontsize=15.5, color=c, va='center', weight='bold' if t[0].isdigit() else 'normal')
        tx.text(1, y, v, fontsize=16, color=c, va='center', ha='right', family='DejaVu Sans Mono')
    ax.set_title({True: 'z depende solo del carro Y: se busca por bisección', False: 'el carro X completa el alcance'}[u < 0.66],
                 fontsize=19)
    return a_imagen(fig)


# ------------------------------------------------------------------ el ciclo completo del gemelo
def bucle_gemelo(u, a):
    fase = a.get('fase', 1)
    fig = lienzo(); ax = _ejes_vacios(fig, 18.4, 8.3)
    tit = {1: 'Ida: del punto pedido a los pulsos del PLC', 2: 'Vuelta: de la cuenta de pulsos al modelo 3D'}[fase]
    ax.text(0.3, 7.8, tit, fontsize=25, weight='bold', color=TINTA)
    if fase == 1:
        cajas = [(0.3, 5.0, 'Usuario', 'X, Y, Z o θ, sX, sY', AZUL, 'modelo3d.js'),
                 (3.9, 5.0, 'inversa(obj)', 'θ, sX, sY', NAR, 'cinematica.js'),
                 (7.5, 5.0, 'POST /api/orden/mover', '{theta, sX, sY}', VERDE, 'conexion-plc.js'),
                 (11.1, 5.0, 'filtros y mando', 'rol, homing, automático', MORADO, 'gemelo_brazo.py'),
                 (14.7, 5.0, 'a_pulsos − actual', 'Δθ, ΔX, ΔY [pulsos]', AZUL_O, 'brazo.py'),
                 (14.7, 1.7, 'escribir VB1100', 'trama SD2 de 57 bytes', NAR, 'ppi.py + serie.py'),
                 (11.1, 1.7, 'SBR4 valida', 'error 1, 2, 4, 5 o acepta', GRAFITO, 'PLC brazo_gemelo'),
                 (7.5, 1.7, 'trenes de pulsos', 'PTO0 base · PTO1 X/Y', GRAFITO, 'SBR1 · SBR2'),
                 (3.9, 1.7, 'drivers y motores', '200 pulsos = 1 mm', '#3A4048', 'planta')]
    else:
        cajas = [(0.3, 1.7, 'motores', 'cada pulso = un paso', '#3A4048', 'planta'),
                 (3.9, 1.7, 'cuenta de pulsos', 'VD1124 · 1128 · 1132', GRAFITO, 'OB1 seg. 8–9'),
                 (7.5, 1.7, 'finales de carrera', 'cortan y fijan X=0, 34 000', GRAFITO, 'OB1 seg. 4–7'),
                 (11.1, 1.7, 'leer VB1120 (40 B)', '≈155 ms por lectura', NAR, 'ppi.py'),
                 (14.7, 1.7, 'estado + latido', 'interpola el tramo en curso', AZUL_O, 'brazo.py'),
                 (14.7, 5.0, 'GET /api/estado', 'theta_deg, sX_mm, sY_mm', VERDE, 'gemelo_brazo.py'),
                 (11.1, 5.0, 'directa(q)', 'φ, γ, biela, varilla, TCP', NAR, 'cinematica.js'),
                 (7.5, 5.0, 'aplicarPose()', 'gira y desplaza cada nodo', AZUL, 'modelo3d.js'),
                 (3.9, 5.0, 'three.js + GLB', 'piezas de Inventor', MORADO, 'brazo_xk-js1-1.glb')]
    n = len(cajas); w, h = 3.3, 1.7
    act = u * (n + 0.6)
    for i, (x, y, t, s, c, arch) in enumerate(cajas):
        al = 1.0 if act >= i else 0.22
        borde = AMAR if int(act) == i else None
        _caja(ax, x, y, w, h, t, s, c, al, fs=16.5, fs2=12.5, borde=borde)
        ax.text(x + w / 2, y - 0.28 if y < 3 else y + h + 0.22, arch, ha='center', fontsize=13.5, color=GRIS, alpha=al,
                style='italic')
        if i < n - 1:
            x2, y2 = cajas[i + 1][0], cajas[i + 1][1]
            if abs(y2 - y) < 0.1:
                p, q = ((x + w, y + h / 2), (x2, y2 + h / 2)) if x2 > x else ((x, y + h / 2), (x2 + w, y2 + h / 2))
            else:
                p, q = ((x + w / 2, y), (x2 + w / 2, y2 + h)) if y2 < y else ((x + w / 2, y + h), (x2 + w / 2, y2))
            on = act >= i + 1
            ax.add_patch(FancyArrowPatch(p, q, arrowstyle='-|>', mutation_scale=24, lw=3, color=TINTA,
                                         alpha=1 if on else 0.2))
            if int(act) == i and act - i > 0.5:
                s_ = (act - i - 0.5) * 2
                ax.plot(p[0] + (q[0] - p[0]) * s_, p[1] + (q[1] - p[1]) * s_, 'o', ms=15, color=NAR, zorder=9)
    nota = {1: 'La PC solo envía destinos: el PLC genera los pulsos y vigila los finales de carrera y el watchdog.',
            2: 'Las bielas no se animan a mano: cada cuadro la cinemática directa calcula el ángulo de cada pieza.'}[fase]
    ax.text(0.3, 0.35, nota, fontsize=17.5, color=GRIS)
    return a_imagen(fig)


# ------------------------------------------------------------------ del modelo de Inventor al GLB
def inventor_glb(u, a):
    fig = lienzo(); ax = _ejes_vacios(fig, 18.4, 8.3)
    ax.text(0.3, 7.8, 'Del modelo de Inventor al gemelo 3D', fontsize=25, weight='bold', color=TINTA)
    pasos = [(0.3, 'Inventor', 'ensambleGeneral.iam\n24 piezas .ipt', GRAFITO),
             (3.9, 'Exportar STL', 'un .stl por pieza,\nen su posición', '#3A4048'),
             (7.5, 'medidas_inventor.py', 'ajusta círculos a los\nagujeros: pivotes', NAR),
             (11.1, 'cinematica.js', 'parámetros únicos:\na, L9, L12, L13, β…', AZUL),
             (14.7, 'generar_modelo.js', 'nodos articulados\n→ brazo_xk-js1-1.glb', VERDE)]
    act = u * 7.2
    for i, (x, t, s, c) in enumerate(pasos):
        al = 1.0 if act >= i else 0.2
        ax.add_patch(FancyBboxPatch((x, 4.9), 3.0, 1.9, boxstyle='round,pad=0.04,rounding_size=0.18', fc=c, alpha=al))
        ax.text(x + 1.5, 6.35, t, ha='center', color='white', fontsize=16.5, weight='bold', alpha=al)
        ax.text(x + 1.5, 5.45, s, ha='center', va='center', color='white', fontsize=13.5, alpha=al)
        if i < len(pasos) - 1:
            ax.add_patch(FancyArrowPatch((x + 3.05, 5.85), (x + 3.55, 5.85), arrowstyle='-|>', mutation_scale=22, lw=3,
                                         color=TINTA, alpha=1 if act >= i + 1 else 0.2))
    # árbol de nodos del GLB
    al = ease(tramo(u, 0.72, 0.9))
    arbol = [(0, 'brazo_xk_js1_1', ''), (1, 'base_giratoria', 'R  θ'), (2, 'carro_x', 'P  sX'), (3, 'carro_y', 'P  sY'),
             (4, 'biela_12', 'R  pasiva'), (3, 'brazo_9', 'R  φ (pasiva)'), (4, 'pinza', 'R  γ − φ'),
             (5, 'mordazas · tcp', 'garra ON/OFF'), (3, 'varilla_13', 'R  pasiva')]
    for j, (niv, nom, mov) in enumerate(arbol):
        y = 4.15 - j * 0.42
        ax.text(0.6 + niv * 0.55, y, ('└─ ' if niv else '') + nom, fontsize=15, family='DejaVu Sans Mono', color=TINTA,
                alpha=al, va='center')
        ax.text(6.6, y, mov, fontsize=15, color=NAR if 'pasiva' in mov or 'γ' in mov else AZUL, alpha=al, va='center',
                weight='bold')
    al2 = ease(tramo(u, 0.86, 0.98))
    ax.text(9.6, 3.6, 'Error del modelo frente al ensamble:\n≤ 0,4 mm en todos los pivotes', fontsize=18, color=VERDE,
            weight='bold', alpha=al2)
    ax.text(9.6, 2.0, 'R = rotación · P = prismática.\nLas uniones pasivas (biela, brazo, pinza,\nvarilla) '
            'las calcula la cinemática directa\nen cada cuadro.', fontsize=16, color=GRIS, alpha=al2)
    return a_imagen(fig)


# ------------------------------------------------------------------ qué es ρ en el LQR
H = 1.25e-4


def _K(rho):
    R = 1 / rho ** 2
    P = (H ** 2 + math.sqrt(H ** 4 + 4 * H ** 2 * R)) / (2 * H ** 2)
    return H * P / (R + H ** 2 * P)


def rho_barrido(u, a):
    lr = 2 + 1.7 * (0.5 - 0.5 * math.cos(2 * math.pi * ease(tramo(u, 0.02, 0.98))))   # 100 -> 5000 -> 100
    rho = a.get('rho', 10 ** lr); K = _K(rho); polo = 1 - H * K
    fig = lienzo()
    ax = fig.add_axes([0.08, 0.14, 0.27, 0.7]); ax.set_xscale('log')
    rr = np.logspace(2, 3.7, 120); KK = [_K(x) for x in rr]
    ax.plot(rr, KK, color=AZUL, lw=3); ax.plot([rho], [K], 'o', ms=16, color=NAR)
    ax.set_xlabel('ρ  [Hz por mm de error]'); ax.set_ylabel('ganancia K [Hz/mm]'); ax.set_title('K crece con ρ')
    ax.axvline(1000, color=VERDE, ls='--', lw=2); ax.text(1050, 300, 'ρ = 1000\nelegido', color=VERDE, fontsize=15)
    ax2 = fig.add_axes([0.42, 0.14, 0.26, 0.7])
    x = 0.0; xs = []; us = []
    for _ in range(120):
        uu = max(-5000, min(5000, K * (10 - x))); xs.append(x); us.append(uu); x += H * uu
    t = np.arange(120) * 0.025
    ax2.plot(t, xs, color=NAR, lw=3); ax2.axhline(10, color=ROJO, ls='--'); ax2.set_ylim(0, 11)
    ax2.set_xlabel('tiempo [s]'); ax2.set_ylabel('posición [mm]'); ax2.set_title('escalón de 10 mm')
    ax3 = ax2.twinx(); ax3.fill_between(t, us, color=AZUL, alpha=0.18); ax3.set_ylim(0, 5500); ax3.grid(False)
    ax3.set_ylabel('frecuencia pedida [Hz]', color=AZUL)
    tx = fig.add_axes([0.78, 0.1, 0.21, 0.8]); tx.axis('off')
    tx.text(0, 0.98, r'$J=\sum_k \left(e_k^2+\dfrac{u_k^2}{\rho^2}\right)$', fontsize=24, va='top')
    tx.text(0, 0.8, f'ρ = {rho:6.0f}', fontsize=26, color=NAR, weight='bold', family='DejaVu Sans Mono')
    tx.text(0, 0.7, f'K = {K:6.1f} Hz/mm', fontsize=20, color=AZUL, family='DejaVu Sans Mono')
    tx.text(0, 0.62, f'polo = {polo:5.3f}', fontsize=20, color=VERDE, family='DejaVu Sans Mono')
    k5 = next((i for i, v in enumerate(xs) if abs(10 - v) < 0.5 and all(abs(10 - w) < 0.5 for w in xs[i:])), None)
    tx.text(0, 0.54, f't 5 % = {k5 * 0.025:4.2f} s' if k5 else 't 5 % > 3 s', fontsize=20, color=TINTA,
            family='DejaVu Sans Mono')
    tx.text(0, 0.38, '1 mm de error «cuesta»\nlo mismo que ρ Hz de\nfrecuencia pedida.', fontsize=16, color=TINTA)
    tx.text(0, 0.16, 'ρ grande → la acción es\nbarata → más rápido,\nhasta saturar en 5 kHz.', fontsize=16, color=GRIS)
    return a_imagen(fig)


# ------------------------------------------------------------------ telemetría y trigger
def trigger(u, a):
    fig = lienzo(); ax = _ejes_vacios(fig, 18.4, 8.3)
    ax.text(0.3, 7.8, 'Cada muestra pasa por el trigger antes de entrar', fontsize=25, weight='bold', color=TINTA)
    filas = [('ZI-102', 'carro X', 42.5, 'mm', 0, 170), ('ZI-103', 'carro Y', 58.2, 'mm', 0, 170),
             ('ZI-101', 'base', 21.8, '°', -175, 175), ('SY-100', 'tren X/Y', 4000, 'Hz', 0, 5000),
             ('ZI-102', 'carro X', 250.0, 'mm', 0, 170), ('ZI-103', 'carro Y', 60.1, 'mm', 0, 170)]
    _caja(ax, 0.4, 5.6, 3.4, 1.5, 'telemetria.py', 'hilo · 1 muestra/s', NAR, fs=17)
    _caja(ax, 6.6, 5.6, 4.2, 1.5, 'BEFORE INSERT', 'verificar_limites_variables()', ROJO, fs=17, fs2=11.5)
    _caja(ax, 13.6, 5.6, 4.4, 1.5, 'tabla muestra', 'filas aceptadas', AZUL_O, fs=17)
    _caja(ax, 13.6, 0.9, 4.4, 1.5, 'evento_alarma', "'limite_variable' activa", '#B36B1F', fs=17, fs2=12)
    ax.add_patch(FancyArrowPatch((3.85, 6.35), (6.55, 6.35), arrowstyle='-|>', mutation_scale=24, lw=3, color=TINTA))
    ax.add_patch(FancyArrowPatch((10.85, 6.35), (13.55, 6.35), arrowstyle='-|>', mutation_scale=24, lw=3, color=VERDE))
    ax.add_patch(FancyArrowPatch((8.7, 5.55), (13.55, 1.65), arrowstyle='-|>', mutation_scale=24, lw=3, color=ROJO,
                                 connectionstyle='arc3,rad=0.2'))
    act = u * (len(filas) + 0.8)
    aceptadas = 0
    for i, (tag, nom, v, un, lo, hi) in enumerate(filas):
        s = act - i
        if s < 0:
            continue
        ok = lo <= v <= hi
        if s < 1:   # viajando
            x = 2.1 + (8.7 - 2.1) * min(1, s * 1.6)
            if s > 0.62:
                x = 8.7 + ((15.8 - 8.7) * (s - 0.62) / 0.38 if ok else 0)
            y = 6.35 if (ok or s <= 0.62) else 6.35 - (6.35 - 1.65) * (s - 0.62) / 0.38
            ax.add_patch(FancyBboxPatch((x - 1.0, y - 0.28), 2.0, 0.56, boxstyle='round,pad=0.02,rounding_size=0.1',
                                        fc=VERDE if ok else ROJO, zorder=9))
            ax.text(x, y, f'{tag} = {v:g}', ha='center', va='center', color='white', fontsize=13.5, zorder=10, weight='bold')
        if ok and s >= 1:
            aceptadas += 1
    # tabla de muestras aceptadas
    k = 0
    for i, (tag, nom, v, un, lo, hi) in enumerate(filas):
        if act - i >= 1 and lo <= v <= hi:
            y = 4.9 - k * 0.48; k += 1
            ax.text(13.7, y, f'{tag}  {v:>7g} {un}', fontsize=14.5, family='DejaVu Sans Mono', color=AZUL_O, va='center')
    if act >= 5:
        al = ease(tramo(u, 0.78, 0.9))
        ax.text(0.4, 4.6, 'ZI-102 = 250 mm está fuera de [0, 170]:', fontsize=18, color=ROJO, weight='bold', alpha=al)
        for j, t in enumerate(['• la fila NO se inserta (RETURN NULL)', '• se registra la alarma con su detalle',
                               '• sistema.en_operacion = false', '• la app ve la planta fuera de operación']):
            ax.text(0.6, 3.9 - j * 0.55, t, fontsize=16.5, color=TINTA, alpha=al)
    ax.text(0.4, 0.4, 'INSERT parametrizado (%s): ningún valor se pega al texto SQL.', fontsize=16, color=GRIS)
    return a_imagen(fig)


# ------------------------------------------------------------------ hilos de la app
def hilos(u, a):
    fig = lienzo(); ax = fig.add_axes([0.2, 0.16, 0.77, 0.68])
    T = 3.0; t = T * ease(tramo(u, 0.02, 0.92))
    carriles = [('lector PPI\n(brazo.py)', NAR), ('latido\n(con mando)', AMAR), ('servidor HTTP\n(gemelo_brazo.py)', AZUL),
                ('registrador\n(telemetria.py)', VERDE), ('PLC\n(ciclo de scan)', GRAFITO)]
    ax.set_xlim(0, T); ax.set_ylim(-0.6, 4.6); ax.set_yticks(range(5)); ax.set_yticklabels([c for c, _ in carriles][::-1],
                                                                                           fontsize=16)
    ax.set_xlabel('tiempo [s]'); ax.grid(axis='y', visible=False)
    ax.set_title('Cuatro hilos: las páginas nunca esperan al PLC; leen el último estado guardado', fontsize=19)
    y = {n: 4 - i for i, (n, _) in enumerate(carriles)}
    # lector: lecturas de 155 ms seguidas
    s = 0.0
    while s < t:
        ax.add_patch(Rectangle((s, y[carriles[0][0]] - 0.3), min(0.15, t - s), 0.6, fc=NAR, ec='white'))
        s += 0.155
    s = 0.0
    while s < t:
        ax.add_patch(Rectangle((s + 0.05, y[carriles[1][0]] - 0.2), 0.04, 0.4, fc=AMAR)); s += 0.5
    for s in np.arange(0.1, t, 0.166):
        ax.add_patch(Rectangle((s, y[carriles[2][0]] - 0.25), 0.03, 0.5, fc=AZUL))
    for s in np.arange(0.0, t, 1.0):
        ax.add_patch(Rectangle((s, y[carriles[3][0]] - 0.3), 0.12, 0.6, fc=VERDE))
        ax.text(s + 0.14, y[carriles[3][0]] + 0.38, 'INSERT', fontsize=12, color=VERDE)
    for s in np.arange(0.0, t, 0.01):
        ax.plot([s, s], [y[carriles[4][0]] - 0.15, y[carriles[4][0]] + 0.15], color=GRAFITO, lw=0.6)
    ax.axvline(t, color=ROJO, lw=2)
    fig.text(0.2, 0.05, 'lectura PPI ≈155 ms · /api/estado 6 veces por segundo · latido cada 0,5 s (watchdog del PLC: 2 s) · '
             '1 muestra por segundo y por variable', fontsize=14.5, color=GRIS)
    return a_imagen(fig)


GRAFICOS = {f.__name__: f for f in (ppi_intercambio, buzon, inversa, bucle_gemelo, inventor_glb, rho_barrido, trigger, hilos)}
