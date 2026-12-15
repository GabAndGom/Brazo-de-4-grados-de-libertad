"""Registro del corte del tren de pulsos (lab 6, tarea 35): solo LEE el estado de la app, no manda órdenes.

Lee http://localhost:8050/api/estado cada 0,1 s y guarda en lab06/corte_tren_<prueba>_<fecha>.csv el tiempo,
los pulsos de cada eje, las frecuencias, las entradas del panel (I0.0-I0.7), el estado y el error del PLC.
Al terminar (Ctrl+C o --segundos) resume: cuándo empezó el movimiento, cuándo cambió una entrada del panel o se
perdió la comunicación, cuándo dejó de cambiar la cuenta de pulsos y cuántos pulsos se contaron entre ambos.

    python3 registro_corte_tren.py stop --segundos 40
"""
import argparse
import csv
import datetime as dt
import json
import os
import time
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
ENTRADAS = [f'I0.{i}' for i in range(8)]


def leer(url):
    try:
        with urllib.request.urlopen(url, timeout=1.5) as r:
            return json.load(r)
    except Exception as ex:                       # la app no responde: también es un dato
        return {'_error': str(ex)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('prueba', help='nombre corto: stop, seta, selector, cable')
    ap.add_argument('--segundos', type=float, default=60)
    ap.add_argument('--url', default='http://localhost:8050/api/estado')
    a = ap.parse_args()
    ruta = os.path.join(AQUI, f'corte_tren_{a.prueba}_{dt.datetime.now():%Y%m%d_%H%M}.csv')
    filas, t0 = [], time.monotonic()
    print(f'registrando {a.prueba} en {os.path.basename(ruta)} (Ctrl+C para terminar)', flush=True)
    try:
        while time.monotonic() - t0 < a.segundos:
            t = time.monotonic() - t0
            e = leer(a.url)
            if '_error' in e:
                filas.append({'t_s': round(t, 2), 'app': 'sin respuesta'})
            else:
                p, f, ent, plc = e.get('pulsos', {}), e.get('f_hz', {}), e.get('entradas', {}), e.get('plc', {})
                filas.append({'t_s': round(t, 2), 'app': 'ok', 'conectado': e.get('conectado'),
                              'pulsos_Z': p.get('Z'), 'pulsos_X': p.get('X'), 'pulsos_Y': p.get('Y'),
                              'sX_mm': e.get('sX_mm'), 'f_base_hz': f.get('base'), 'f_xy_hz': f.get('xy'),
                              'en_movimiento': e.get('en_movimiento'), 'plc_estado': plc.get('estado'),
                              'plc_error': plc.get('error'), 'watchdog': plc.get('watchdog'),
                              'error_app': e.get('error'),
                              **{k: int(bool(ent.get(k))) for k in ENTRADAS}})
            time.sleep(0.1)
    except KeyboardInterrupt:
        pass
    campos = ['t_s', 'app', 'conectado', 'pulsos_Z', 'pulsos_X', 'pulsos_Y', 'sX_mm', 'f_base_hz', 'f_xy_hz',
              'en_movimiento', 'plc_estado', 'plc_error', 'watchdog', 'error_app'] + ENTRADAS
    with open(ruta, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, campos)
        w.writeheader()
        w.writerows(filas)
    resumir(filas, ruta)


def resumir(filas, ruta):
    ok = [r for r in filas if r.get('app') == 'ok']
    if not ok:
        print('sin datos de la app')
        return
    pulsos = [r['pulsos_X'] for r in ok]
    t_ini = next((r['t_s'] for r, q in zip(ok[1:], ok) if r['pulsos_X'] != q['pulsos_X']), None)
    t_fin = None
    for r, q in zip(ok[1:], ok):
        if r['pulsos_X'] != q['pulsos_X']:
            t_fin = r['t_s']
    cambios = []
    for r, q in zip(filas[1:], filas):
        if r.get('app') != q.get('app'):
            cambios.append((r['t_s'], f'app: {q.get("app")} → {r.get("app")}'))
        for k in ENTRADAS:
            if r.get('app') == q.get('app') == 'ok' and r[k] != q[k]:
                cambios.append((r['t_s'], f'{k}: {q[k]} → {r[k]}'))
        for k in ('plc_estado', 'plc_error', 'watchdog', 'conectado'):
            if r.get('app') == q.get('app') == 'ok' and r[k] != q[k]:
                cambios.append((r['t_s'], f'{k}: {q[k]!r} → {r[k]!r}'))
    print(f'\n{len(filas)} lecturas; pulsos X de {pulsos[0]} a {pulsos[-1]}')
    print(f'movimiento: empieza {t_ini} s, último cambio de cuenta {t_fin} s')
    for t, c in cambios:
        n = next((r['pulsos_X'] for r in ok if r['t_s'] >= t), None)
        print(f'  {t:7.2f} s  {c}   (pulsos X {n})')
    print(f'guardado {ruta}')


if __name__ == '__main__':
    main()
