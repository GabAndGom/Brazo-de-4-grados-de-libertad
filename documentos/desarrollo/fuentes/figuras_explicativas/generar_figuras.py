#!/usr/bin/env python3
"""Figuras explicativas de los informes: cuadros clave de las animaciones y la cinemática anotada.

    python3 generar_figuras.py         -> png/*.png

Las animaciones (graficos_explicativos.py y graficos_gemelo.py) reciben u en [0, 1]; aquí se exporta el cuadro u que
mejor resume cada una. Datos: datos/ (barrido de la cinemática, ensayo de escalón real y medición con calibre).
"""
import os
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import graficos_explicativos as GX   # noqa: E402
import graficos_gemelo as GG         # noqa: E402

G = dict(GX.GRAFICOS, **GG.GRAFICOS)
# nombre del PNG: (función, u, argumentos)
CUADROS = {
    'arquitectura_capas': ('arquitectura', 1.0, {'fase': 3}),
    'mecanismo_arco': ('mecanismo', 0.55, {}),
    'mecanismo_carro_x': ('mecanismo', 1.0, {}),
    'estimada_vs_contada': ('estimada_vs_contada', 1.0, {}),
    'ajuste_T': ('ajuste_T', 1.0, {}),
    'zoh_escalera': ('zoh', 1.0, {}),
    'fidelidad_11_poses': ('fidelidad', 1.0, {'fase': 2}),
    'plano_z_pi': ('plano_z', 1.0, {}),
    'carreras_rho': ('carreras', 0.6, {}),
    'decaimiento_polo': ('decaimiento', 1.0, {}),
    'dos_carros_problema': ('dos_carros', 1.0, {'fase': 1}),
    'dos_carros_un_tren': ('dos_carros', 1.0, {'fase': 3}),
    'ppi_intercambio': ('ppi_intercambio', 1.0, {}),
    'buzon_orden': ('buzon', 1.0, {'fase': 1}),
    'buzon_estado': ('buzon', 1.0, {'fase': 2}),
    'inversa_pasos': ('inversa', 1.0, {}),
    'bucle_ida': ('bucle_gemelo', 1.0, {'fase': 1}),
    'bucle_vuelta': ('bucle_gemelo', 1.0, {'fase': 2}),
    'inventor_a_glb': ('inventor_glb', 1.0, {}),
    'rho_barrido': ('rho_barrido', 0.5, {'rho': 1000}),
    'trigger_rango': ('trigger', 1.0, {}),
    'hilos_app': ('hilos', 1.0, {}),
}

if __name__ == '__main__':
    os.makedirs(os.path.join(AQUI, 'png'), exist_ok=True)
    pedidos = sys.argv[1:] or list(CUADROS)
    for nombre in pedidos:
        fn, u, args = CUADROS[nombre]
        G[fn](u, args).save(os.path.join(AQUI, 'png', nombre + '.png'), optimize=True)
        print('png/' + nombre + '.png')
    if not sys.argv[1:]:
        subprocess.run([sys.executable, os.path.join(AQUI, 'graficos_cinematica.py')], check=True)
