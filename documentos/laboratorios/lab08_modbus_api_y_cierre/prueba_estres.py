#!/usr/bin/env python3
"""Prueba de estrés del brazo con setpoints aleatorios (guía 8, tarea 61).

Usa la app del gemelo abierta en esta PC (modo Operación local, o Simulación para ensayarla sin planta):

    python3 prueba_estres.py --movimientos 20                     -> salida_estres_<fecha>.txt y .csv
    python3 prueba_estres.py --movimientos 20 --modbus 127.0.0.1:5020   además lee la pasarela Modbus TCP
                                                                        (app abierta con --modbus) durante toda la prueba

Cada movimiento pide una pose aleatoria (base, carro X y carro Y) a una frecuencia aleatoria, espera a que el PLC
termine y registra: si la orden se aceptó, la duración, la posición que informa el PLC al terminar, errores del PLC
y pérdidas de comunicación. Sin sensor de posición no se puede detectar una pérdida de pasos: la posición que se
registra es la cuenta de pulsos del PLC. Para verla, medir a mano la garra en una pose antes y después de la prueba.

Límites conservadores (dentro del rango probado sin pérdida de pasos): base ±60°, carros 10–160 mm,
frecuencias 1000–4000 Hz. La semilla queda en el registro para repetir la misma secuencia.
Seguridad: dos personas, una junto a la seta de emergencia. Ctrl+C detiene la prueba y manda «detener».
"""
import argparse
import csv
import os
import random
import socket
import struct
import threading
import time
import urllib.error

import sys
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, '..', 'lab04_identificacion_y_ddl'))
from prueba_escalon import App            # noqa: E402  (mismo cliente HTTP de la app)

LIM = {'theta': (-60.0, 60.0), 'sX': (10.0, 160.0), 'sY': (10.0, 160.0)}
FREC = (1000, 4000)


class LectorModbus(threading.Thread):
    """Lee 40001-40015 por Modbus TCP en bucle y cuenta respuestas correctas, sin respuesta y con error."""

    def __init__(self, destino, periodo=0.2):
        super().__init__(daemon=True)
        h, p = destino.rsplit(':', 1)
        self.destino, self.periodo, self.seguir = (h, int(p)), periodo, True
        self.ok = self.sin_respuesta = self.error = 0
        self.tiempos = []

    def run(self):
        tid = 0
        while self.seguir:
            tid = (tid + 1) & 0xFFFF
            pdu = struct.pack('>BHH', 3, 0, 15)
            trama = struct.pack('>HHHB', tid, 0, len(pdu) + 1, 1) + pdu
            t = time.perf_counter()
            try:
                with socket.create_connection(self.destino, timeout=1) as s:
                    s.sendall(trama)
                    r = s.recv(256)
                if len(r) >= 9 and r[7] == 3 and r[8] == 30 and struct.unpack('>H', r[:2])[0] == tid:
                    self.ok += 1
                    self.tiempos.append((time.perf_counter() - t) * 1000)
                else:
                    self.error += 1
            except OSError:
                self.sin_respuesta += 1
            time.sleep(self.periodo)


def main():
    ap = argparse.ArgumentParser(description='Prueba de estrés con setpoints aleatorios (guía 8, tarea 61)')
    ap.add_argument('--url', default='http://localhost:8050')
    ap.add_argument('--movimientos', type=int, default=20)
    ap.add_argument('--semilla', type=int, default=None)
    ap.add_argument('--modbus', metavar='HOST:PUERTO', help='leer también la pasarela Modbus TCP durante la prueba')
    a = ap.parse_args()
    semilla = a.semilla if a.semilla is not None else random.randrange(1_000_000)
    rnd = random.Random(semilla)

    app = App(a.url)
    e = app.estado()
    if not e.get('conectado'):
        raise SystemExit('la app no está conectada al PLC')
    simulado = bool(app._pedir('/api/info').get('simulado'))
    app.mando()
    if not e.get('referenciado'):
        print('Homing inicial...')
        app.orden('homing')
        app.esperar_reposo(150)

    lector = LectorModbus(a.modbus) if a.modbus else None
    if lector:
        lector.start()
    filas, perdidas_com, t_inicio = [], 0, time.time()
    try:
        for i in range(1, a.movimientos + 1):
            meta = {k: round(rnd.uniform(*LIM[k]), 1) for k in LIM}
            f = rnd.choice(range(FREC[0], FREC[1] + 1, 500))
            app.orden('velocidad', hz=f)
            t = time.time()
            try:
                r = app._pedir('/api/orden/mover', meta)
                aceptada = bool(r.get('ok', True))
            except urllib.error.HTTPError:
                aceptada = False
            desconexiones = 0
            while time.time() - t < 120:
                time.sleep(0.15)
                e = app.estado()
                desconexiones += not e.get('conectado')
                if not e.get('en_movimiento') and time.time() - t > 0.5:
                    break
            perdidas_com += desconexiones
            fila = {'n': i, 'theta_meta': meta['theta'], 'sX_meta': meta['sX'], 'sY_meta': meta['sY'], 'f_hz': f,
                    'aceptada': int(aceptada), 'duracion_s': round(time.time() - t, 2),
                    'theta_plc': round(e.get('theta_deg', float('nan')), 2), 'sX_plc': round(e.get('sX_mm', float('nan')), 2),
                    'sY_plc': round(e.get('sY_mm', float('nan')), 2), 'error_plc': (e.get('plc') or {}).get('error', ''),
                    'lecturas_sin_conexion': desconexiones}
            filas.append(fila)
            print(f'{i:3d}  {meta}  {f} Hz  {"aceptada" if aceptada else "RECHAZADA"}  {fila["duracion_s"]} s  '
                  f'error PLC: {fila["error_plc"] or "—"}')
    except KeyboardInterrupt:
        print('\nInterrumpida: se manda detener')
        app.orden('detener')
    finally:
        if lector:
            lector.seguir = False

    sello = time.strftime('%Y%m%d_%H%M%S')
    base = os.path.join(AQUI, f'salida_estres{"_SIMULADO" if simulado else ""}_{sello}')
    with open(base + '.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]) if filas else ['n'])
        w.writeheader()
        w.writerows(filas)
    acept = sum(r['aceptada'] for r in filas)
    con_error = sum(1 for r in filas if r['error_plc'])
    lineas = [
        f'# Prueba de estrés con setpoints aleatorios ({"PLC SIMULADO" if simulado else "planta real"}), semilla {semilla}',
        f'movimientos: {len(filas)}   aceptados: {acept}   con error del PLC: {con_error}   '
        f'lecturas sin conexión: {perdidas_com}   duración total: {time.time() - t_inicio:.0f} s',
        f'límites: base {LIM["theta"]} °, carros {LIM["sX"]} mm, frecuencias {FREC} Hz',
    ]
    if lector:
        tot = lector.ok + lector.sin_respuesta + lector.error
        med = sorted(lector.tiempos)[len(lector.tiempos) // 2] if lector.tiempos else float('nan')
        lineas.append(f'Modbus TCP durante la prueba: {tot} lecturas, {lector.ok} correctas, {lector.sin_respuesta} sin respuesta, '
                      f'{lector.error} con error ({100 * (tot - lector.ok) / max(tot, 1):.2f} %), mediana {med:.1f} ms')
    with open(base + '.txt', 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(lineas) + '\n')
    print('\n'.join(lineas))
    print('Guardado:', os.path.relpath(base + '.txt', AQUI), 'y .csv')


if __name__ == '__main__':
    main()
