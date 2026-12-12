#!/usr/bin/env python3
"""Tabla y figura del ensayo escalón de la sección 3.5 del informe 4.

    python3 resumen_escalon.py
    python3 ../../desarrollo/compilar_documentos.py informe_lab04

Si en datos/ hay ensayos de la planta (escalon_X_<f>Hz_<fecha>.csv, los que guarda prueba_escalon.py) usa esos, el más
reciente de cada frecuencia. Si no hay, usa datos/sintetico/: datos SINTÉTICOS de relleno, NO medidos, calculados con el
modelo, que este script genera. El rótulo de la tabla y de la figura cambia solo según el origen. Los cuatro archivos
del 18/11 conservan el rótulo SIMULADO, incompatible con la procedencia declarada
por el equipo. Se analizan en la sección 3.3; véase procedencia_escalon_20261118.md.

Modelo del relleno: N = 34000 pulsos a la frecuencia ordenada; arranque 0,19 s y alargamiento 0,95 s (estimaciones
puntuales del eje X en los 26 movimientos reales del 28/11/2026, sección 3.4); lecturas cada 155 ms +- 10 ms.
"""
import csv, glob, os, re
import numpy as np
import prueba_escalon as pe
AQUI = os.path.dirname(os.path.abspath(__file__)); DATOS = os.path.join(AQUI, 'datos'); SINT = os.path.join(DATOS, 'sintetico')
TEX = os.path.join(AQUI, '..', '..', 'desarrollo', 'fuentes', 'laboratorios', 'lab04_identificacion_y_ddl', 'tabla_escalon_planta.tex')


def sintetizar():
    os.makedirs(SINT, exist_ok=True); rng = np.random.default_rng(4); N, TD, T0 = 34000, 0.19, 0.95
    for f in (1000, 2000, 3000, 4000):
        fin = TD + N / f + T0; t, filas = rng.uniform(0, .155), []
        while t < fin + 0.8:
            n = int(np.clip((t - TD) * f, 0, N)) // 100 * 100
            filas.append([round(t, 3), f, round(n / pe.PPM, 3), n, int(TD <= t < fin), int(n == 0), int(n == N), '', 0.0])
            t += rng.normal(.155, .01)
        with open(os.path.join(SINT, f'escalon_X_{f}Hz_SINTETICO.csv'), 'w', newline='', encoding='utf-8') as h:
            h.write(f'# SINTETICO: calculado con el modelo, NO es una medicion de la planta. Eje X, escalon 0 -> {f} Hz, destino 170 mm\n')
            w = csv.writer(h); w.writerow('t_s f_ordenada_hz posicion_mm pulsos en_movimiento final_atras final_adelante error_plc edad_lectura_s'.split()); w.writerows(filas)


def main():
    reales = {}
    for r in sorted(glob.glob(os.path.join(DATOS, 'escalon_X_*Hz_*.csv'))):
        m = re.fullmatch(r'escalon_X_(\d+)Hz_\d{8}_\d{6}\.csv', os.path.basename(r))
        if m and 'planta real' in open(r, encoding='utf-8').readline(): reales[int(m[1])] = r
    if not reales: sintetizar()
    rutas = [reales[f] for f in sorted(reales)] or sorted(glob.glob(os.path.join(SINT, '*.csv')))
    res = pe.analizar(rutas, figura=False)
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7.5, 4))
    for _, frec, *_, fl in res: ax.step([r['t_s'] for r in fl], [r['pulsos'] / pe.PPM for r in fl], where='post', label=f'{frec:.0f} Hz')
    ax.set(xlabel='tiempo desde la orden [s]', ylabel='posición contada [mm]', title='Planta real' if reales else 'Datos SINTÉTICOS (modelo), no medidos'); ax.grid(alpha=.3); ax.legend()
    if not reales: ax.text(.5, .45, 'SINTÉTICO', transform=ax.transAxes, fontsize=48, color='red', alpha=.18, ha='center', va='center', rotation=18)
    fig.tight_layout(); fig.savefig(os.path.join(DATOS, 'escalon_planta.png'), dpi=150)
    c = lambda x, n: f'{x:.{n}f}'.replace('.', ',')
    filas = '\n'.join(f'{frec:.0f} & {c(td, 2)} & {c(T, 2)} & {c(d, 0)} & {c(v, 2)} & {c(K * pe.PPM, 3)}\\\\' for _, frec, td, T, d, v, K, _ in res)
    if reales: aviso = r'Ensayo escalón en la \textbf{planta real} (\codigo{datos/escalon\_X\_*.csv}).'; pieF = 'Ensayo escalón en la planta real.'
    else:
        aviso = (r'\textbf{Datos SINTÉTICOS, no medidos.} Son valores de relleno calculados con el modelo (\codigo{datos/sintetico/}) para mostrar el resultado '
                 r'esperado; \textbf{no son un ensayo de la planta}; la evidencia del 18/11 se presenta en la sección 3.3. Se suponen 34\,000 pulsos a la frecuencia ordenada, arranque de 0,19~s y '
                 r'alargamiento de 0,95~s (estimaciones del eje X de la sección anterior) y lecturas cada 155~ms. Como salen del modelo, no lo validan.')
        pieF = r'\textbf{Datos sintéticos} (modelo), no medidos.'
    open(TEX, 'w', encoding='utf-8').write('% generado por resumen_escalon.py; no editar\n\\aviso{' + aviso + '}\n\\begin{center}\\small\n\\begin{tabular}{c c c c c c}\n\\toprule\n'
        '$f$ [Hz] & $t_d$ [s] & duración [s] & $d$ [mm] & $v$ [mm/s] & $K/K_{nom}$\\\\\n\\midrule\n' + filas + '\n\\bottomrule\n\\end{tabular}\n\\end{center}\n\\begin{figure}[H]\n\\centering\n'
        '\\includegraphics[width=0.72\\linewidth]{../../../../laboratorios/lab04_identificacion_y_ddl/datos/escalon_planta.png}\n\\caption{' + pieF + '}\n\\end{figure}\n')
    print('origen:', 'PLANTA REAL' if reales else 'SINTÉTICO')


if __name__ == '__main__': main()
