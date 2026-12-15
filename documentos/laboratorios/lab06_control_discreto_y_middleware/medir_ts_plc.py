"""Ts medio de la interrupción del PI sin osciloscopio (lab 6, tarea 38, parcial).

Pone la rutina INT0 en modo continuo (VB1332 = 2) con error cero y cuenta cuántas interrupciones ejecuta el PLC
(contador VW1334) en una ventana de tiempo medida en la PC. Ts = ventana / interrupciones. La ventana larga hace
despreciable la latencia de lectura por PPI (~0,1 s). El jitter de cada período NO se puede medir así: necesita el
osciloscopio en Q1.0. El PI no mueve el brazo: u(k) solo se publica en VD1316. Al final deja el modo en 0.

    python3 medir_ts_plc.py --puerto /dev/ttyUSB0 --segundos 60
"""
import argparse
import os
import struct
import sys
import time

APP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'programas', 'gemelo-digital', 'app')
V_R, V_Y, V_MODO, V_K = 1300, 1304, 1332, 1334


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--puerto', default='/dev/ttyUSB0')
    ap.add_argument('--segundos', type=float, default=60)
    a = ap.parse_args()
    sys.path.insert(0, os.path.abspath(APP))
    from ppi import ClientePPI, buscar_plc
    r = buscar_plc(a.puerto)
    if not r:
        raise SystemExit(f'no responde ningún PLC en {a.puerto}')
    c = ClientePPI(a.puerto, plc=r[0], baudios=r[1], zonas_escritura=[('V', 1300, 1337)])
    c.abrir()
    time.sleep(0.5)
    k = lambda: struct.unpack('>H', c.leer('V', V_K, 2))[0]
    try:
        c.escribir('V', V_R, struct.pack('>f', 0.0))
        c.escribir('V', V_Y, struct.pack('>f', 0.0))
        c.escribir('V', V_MODO, bytes([2]))
        time.sleep(1)
        muestras = []
        t_fin = time.time() + a.segundos
        while time.time() < t_fin:
            t0 = time.time(); n = k(); t1 = time.time()
            muestras.append(((t0 + t1) / 2, n))
            time.sleep(5)
    finally:
        c.escribir('V', V_MODO, bytes([0]))
        c.cerrar()
    total, dt = 0, 0.0
    for (ta, na), (tb, nb) in zip(muestras, muestras[1:]):
        total += (nb - na) % 65536
        dt += tb - ta
    print(f'{total} interrupciones en {dt:.2f} s -> Ts medio = {1000 * dt / total:.3f} ms (programado 25 ms)')
    for (ta, na), (tb, nb) in zip(muestras, muestras[1:]):
        print(f'  tramo {tb - ta:6.2f} s: {(nb - na) % 65536:4d} interrupciones -> {1000 * (tb - ta) / ((nb - na) % 65536):.3f} ms')


if __name__ == '__main__':
    main()
