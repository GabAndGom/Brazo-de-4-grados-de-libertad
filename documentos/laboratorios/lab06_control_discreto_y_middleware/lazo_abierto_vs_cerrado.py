#!/usr/bin/env python3
"""Bitácora lazo abierto frente a lazo cerrado (guía 6, entregable 44), en SIMULACIÓN.

    python3 lazo_abierto_vs_cerrado.py      -> salida_lazo_abierto_vs_cerrado.txt y lazo_abierto_vs_cerrado.png

El brazo no tiene sensor de posición, así que esta comparación no se puede medir en la planta: se simula con el
modelo identificado (laboratorios 4 y 5) para mostrar QUÉ ganaría el brazo con un encoder y POR QUÉ cerrar el lazo
sobre la cuenta de pulsos no sirve. Carro X, de 0 a 100 mm, Ts = 25 ms, saturación 5000 Hz.

Perturbación simulada (escenario ilustrativo): mientras el carro pasa entre 40 y 70 mm el motor pierde el 5 % de
los pulsos (atasco, falta de lubricación, sobrecarga). Es el fallo típico de un paso a paso en lazo abierto.

Tres casos:
  A  lazo abierto (programa actual brazo_gemelo): manda los pulsos que faltan según su propia cuenta.
  B  PI cerrado sobre la CUENTA de pulsos (lo único que el PLC puede leer hoy): y(k) = pulsos enviados / 200.
  C  PI cerrado sobre un ENCODER (propuesta): y(k) = posición real cuantizada a 0,01 mm.
"""
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pi_discreto import B, TS, U_MAX, ganancias, RutinaINT

AQUI = os.path.dirname(os.path.abspath(__file__))
REF, N = 100.0, 600                    # mm, pasos de 25 ms (15 s)
ZONA, PERDIDA = (40.0, 70.0), 0.05      # escenario simulado: tramo con pérdida de pasos y fracción perdida
RES_ENC = 0.01                          # mm por cuenta del encoder propuesto


def avance_real(x, u):
    """Lo que avanza el carro en un periodo con la frecuencia u [Hz]."""
    perdida = PERDIDA if ZONA[0] <= x <= ZONA[1] else 0.0
    return TS * B * u * (1 - perdida)


def caso_abierto():
    x = cuenta = 0.0
    xs, cs = [], []
    for _ in range(N):
        falta = REF - cuenta
        u = np.sign(falta) * min(U_MAX, abs(falta) / (TS * B))   # pulsos que faltan, a la máxima frecuencia
        cuenta += TS * B * u
        x += avance_real(x, u)
        xs.append(x); cs.append(cuenta)
    return np.array(xs), np.array(cs)


def caso_pi(medicion):
    b0, b1 = ganancias()
    pi = RutinaINT(b0, b1)
    x = cuenta = 0.0
    xs, cs, us = [], [], []
    for _ in range(N):
        y = cuenta if medicion == 'cuenta' else round(x / RES_ENC) * RES_ENC
        _, u = pi.paso(REF, y)
        cuenta += TS * B * u
        x += avance_real(x, u)
        xs.append(x); cs.append(cuenta); us.append(u)
    return np.array(xs), np.array(cs), np.array(us)


def t_llegada(xs, tol=0.05):
    dentro = np.abs(xs - REF) <= tol
    for k in range(len(xs)):
        if dentro[k:].all():
            return k * TS
    return float('nan')


def main():
    t = np.arange(N) * TS
    xa, ca = caso_abierto()
    xb, cb, ub = caso_pi('cuenta')
    xc, cc, uc = caso_pi('encoder')
    filas = [('A  lazo abierto (actual)', xa, ca), ('B  PI sobre la cuenta de pulsos', xb, cb),
             ('C  PI sobre encoder (propuesta)', xc, cc)]
    lineas = [f'# SIMULACIÓN. Carro X 0 -> {REF:.0f} mm, Ts = {TS * 1000:.0f} ms, pérdida simulada del {PERDIDA * 100:.0f} % '
              f'de los pulsos entre {ZONA[0]:.0f} y {ZONA[1]:.0f} mm; encoder de {RES_ENC} mm',
              f'{"caso":34s} {"cuenta final [mm]":>18s} {"posición real [mm]":>19s} {"error real [mm]":>16s} {"llega ±0,05 mm [s]":>19s}']
    for nombre, x, c in filas:
        lineas.append(f'{nombre:34s} {c[-1]:18.2f} {x[-1]:19.2f} {REF - x[-1]:16.2f} {t_llegada(x):19.2f}')
    lineas += ['',
               'A y B terminan igual: el PLC cree que llegó (su cuenta dice 100 mm) pero el carro quedó corto.',
               'Cerrar el lazo sobre la cuenta no corrige nada porque la cuenta es la suma de lo que el propio PLC',
               'mandó: los pasos perdidos nunca aparecen en el error. Solo una medición de la posición real (C) los ve.']
    texto = '\n'.join(lineas)
    print(texto)
    open(os.path.join(AQUI, 'salida_lazo_abierto_vs_cerrado.txt'), 'w', encoding='utf-8').write(texto + '\n')

    fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
    for (nombre, x, c), col, est in zip(filas, ['tab:red', 'tab:orange', 'tab:green'], ['-', '--', '-']):
        ax[0].plot(t, x, est, color=col, label=nombre[3:])
        ax[1].plot(t, REF - x, est, color=col, label=nombre[3:])
    ax[0].axhspan(*ZONA, color='0.9', label='tramo con pérdida (simulado)')
    ax[0].set(xlabel='t [s]', ylabel='posición real del carro [mm]', title='Posición real (simulación)', xlim=(0, 8))
    ax[1].set(xlabel='t [s]', ylabel='error real [mm]', title='Error que el PLC no ve en A y B', xlim=(4, 15), ylim=(-0.5, 2.5))
    for a in ax:
        a.grid(alpha=.3)
    ax[0].legend(fontsize=7, loc='lower right')
    fig.tight_layout()
    fig.savefig(os.path.join(AQUI, 'lazo_abierto_vs_cerrado.png'), dpi=150)


if __name__ == '__main__':
    main()
