#!/usr/bin/env python3
"""LQR de un eje con la ley completa de la guía 7, u(k) = -K x(k) + Kr r(k), en SIMULACIÓN.

    python3 lqr_un_eje.py      -> salida_lqr_un_eje.txt y lqr_un_eje.png

Complementa lqr_brazo.py (que demuestra que no hay LQR de tres ejes con el hardware actual) con lo que SÍ se puede
plantear eje por eje:
  1. Kr: para un integrador x(k+1) = x(k) + Ts b u(k), en régimen x = x + Ts b (-K x + Kr r)  =>  Kr = K.
  2. Base (θ en grados, constante medida 190,3 pulsos/°) y carro (mm, 200 pulsos/mm SUPUESTO): K, polo y tiempos.
  3. Qué pasa con la misma pérdida de pasos SUPUESTA del laboratorio 6 (5 % entre 40 y 70 mm) si x(k) es la
     cuenta de pulsos (lo que hay hoy) o un encoder (propuesta).
Con x(k) = cuenta, el LQR no corrige nada, pero sigue siendo útil: genera un perfil de velocidad que frena de forma
exponencial al llegar, en lugar de llegar a la frecuencia máxima y parar en seco.
"""
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from lqr_brazo import TS, U_MAX, bxy, dlqr

AQUI = os.path.dirname(os.path.abspath(__file__))
B_BASE = 1 / 190.3                 # °/pulso (medido con transportador)
ZONA, PERDIDA, RES_ENC = (40.0, 70.0), 0.05, 0.01


def k_escalar(b, rho):
    K, _ = dlqr(np.eye(1), np.array([[TS * b]]), np.eye(1), np.array([[1 / rho ** 2]]))
    return float(K[0, 0])


def simular(b, K, ref, n=600, medicion='real', perdida=False):
    x = cuenta = 0.0
    xs, us = [], []
    for _ in range(n):
        y = cuenta if medicion == 'cuenta' else (round(x / RES_ENC) * RES_ENC if medicion == 'encoder' else x)
        u = float(np.clip(-K * y + K * ref, -U_MAX, U_MAX))          # Kr = K
        p = PERDIDA if perdida and ZONA[0] <= x <= ZONA[1] else 0.0
        cuenta += TS * b * u
        x += TS * b * u * (1 - p)
        xs.append(x); us.append(u)
    return np.array(xs), np.array(us)


def t5(xs, ref):
    fuera = np.where(np.abs(xs - ref) > 0.05 * abs(ref))[0]
    return (fuera[-1] + 1) * TS if len(fuera) else 0.0


def main():
    L = ['# SIMULACIÓN. Ley u(k) = -K x(k) + Kr r(k), Kr = K (planta integradora), Ts = 25 ms, |u| <= 5000 Hz', '',
         '1. Ganancias por eje (Q = 1, R = 1/ρ²)',
         f'   {"eje":6s} {"ρ":>8s} {"K":>12s} {"polo":>7s} {"escalón":>9s} {"t 5 % [s]":>10s} {"u máx [Hz]":>11s}']
    for eje, b, unid, rho, ref in [('base', B_BASE, '°', 200, 30.0), ('base', B_BASE, '°', 1000, 30.0),
                                   ('carro', bxy, 'mm', 200, 10.0), ('carro', bxy, 'mm', 1000, 10.0)]:
        K = k_escalar(b, rho)
        xs, us = simular(b, K, ref, n=400)
        L.append(f'   {eje:6s} {rho:8.0f} {K:9.1f} Hz/{unid:2s} {1 - TS * b * K:7.4f} {ref:6.0f} {unid:2s} {t5(xs, ref):10.2f} '
                 f'{np.abs(us).max():11.0f}')
    K = k_escalar(bxy, 1000)
    L += ['', f'2. Carro 0 -> 100 mm con pérdida de pasos SUPUESTA ({PERDIDA * 100:.0f} % entre {ZONA[0]:.0f} y {ZONA[1]:.0f} mm), K = {K:.1f} Hz/mm',
          f'   {"x(k) medido con":28s} {"posición real final [mm]":>25s} {"error [mm]":>10s}']
    casos = {}
    for nombre, med in [('cuenta de pulsos (hoy)', 'cuenta'), ('encoder 0,01 mm (propuesta)', 'encoder')]:
        xs, us = simular(bxy, K, 100.0, medicion=med, perdida=True)
        casos[nombre] = (xs, us)
        L.append(f'   {nombre:28s} {xs[-1]:25.2f} {100 - xs[-1]:10.2f}')
    L += ['', '   Con la cuenta, el LQR frena suave pero no ve los pasos perdidos; con encoder llega a 100 mm.']
    texto = '\n'.join(L)
    print(texto)
    open(os.path.join(AQUI, 'salida_lqr_un_eje.txt'), 'w', encoding='utf-8').write(texto + '\n')

    t = np.arange(600) * TS
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
    for (nombre, (xs, us)), col in zip(casos.items(), ['tab:orange', 'tab:green']):
        ax[0].plot(t, xs, color=col, label=nombre)
        ax[1].plot(t, us, color=col, label=nombre)
    ax[0].axhspan(*ZONA, color='0.9', label='tramo con pérdida (SUPUESTO)')
    ax[0].set(xlabel='t [s]', ylabel='posición real [mm]', title='LQR de un carro: posición real (simulación)', xlim=(0, 8))
    ax[1].set(xlabel='t [s]', ylabel='u(k) [Hz]', title='Frecuencia del tren: frenado exponencial', xlim=(0, 8))
    for a in ax:
        a.grid(alpha=.3); a.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(AQUI, 'lqr_un_eje.png'), dpi=150)


if __name__ == '__main__':
    main()
