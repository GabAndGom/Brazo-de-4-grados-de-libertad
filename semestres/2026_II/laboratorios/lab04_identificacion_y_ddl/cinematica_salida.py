"""
Laboratorio 4 (ETN-1034): ecuación de salida del modelo en espacio de estados.

La salida y = p = (X, Y, Z) de la garra es la cinemática directa p = f(x) del estado x = (θ, sX, sY).
Este script usa el MISMO código que la página y el gemelo (web/js/cinematica.js, por Node) para:

  1. Evaluar la cinemática directa en puntos de prueba.
  2. Resolver la inversa de cada uno y medir el error de ida y vuelta.
  3. Obtener C = J(q0) en el centro del espacio de trabajo q0 = (0°, 85 mm, 85 mm).
  4. Medir el error de la salida linealizada  p ≈ p0 + C (x − x0)  frente a la directa no lineal
     al alejarse de q0 (hasta dónde vale el modelo lineal).
  5. Recorrer todo el rango y comprobar que no hay singularidades (|det J| > 0).

Salidas:
  datos/cinematica_salida.json                      (todos los números)
  datos/linealizacion_salida.png                    (figura del punto 4)
  desarrollo/fuentes/.../tabla_cinematica_lab04.tex (tablas para el informe)

  python3 cinematica_salida.py
"""
import json, math, os, subprocess
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, '..', '..', '..', '..'))
JS = os.path.join(RAIZ, 'web', 'js', 'cinematica.js')
TEX = os.path.join(RAIZ, 'semestres', '2026_II', 'desarrollo', 'fuentes', 'laboratorios',
                   'lab04_identificacion_y_ddl', 'tabla_cinematica_lab04.tex')

NODE = r"""
const K = require(process.argv[1]);
const p = K.parametros;
const q0 = {theta: 0, sX: 85, sY: 85};
const out = {q0};
// 1 y 2: directa e inversa en puntos de prueba
const prueba = [[0,0,0],[0,85,85],[0,170,170],[30,100,20],[-90,40,150],[120,170,0]];
out.puntos = prueba.map(([theta,sX,sY]) => {
  const fk = K.directa({theta,sX,sY});
  const ik = K.inversa({X: fk.X, Y: fk.Y, Z: fk.Z}, {thetaActual: theta});
  const s = ik.soluciones.find(s => s.rama === 'adelante' && Math.abs(s.q.theta - theta) < 1e-6);
  const err = s ? Math.max(Math.abs(s.q.theta-theta), Math.abs(s.q.sX-sX), Math.abs(s.q.sY-sY)) : null;
  return {q: {theta,sX,sY}, X: fk.X, Y: fk.Y, Z: fk.Z, phi: fk.phi, ik: s ? s.q : null, err};
});
// 3: jacobiano en q0 (θ en rad)
const j0 = K.jacobiano(q0); out.J0 = j0.J; out.det0 = j0.det; out.p0 = (({X,Y,Z}) => ({X,Y,Z}))(K.directa(q0));
// 4: barridos alrededor de q0
out.barrido = {};
for (const [eje, lo, hi] of [['sX',0,170],['sY',0,170],['theta',-60,60]]) {
  const r = [];
  for (let i = 0; i <= 68; i++) {
    const v = lo + (hi - lo) * i / 68, q = Object.assign({}, q0); q[eje] = v;
    const fk = K.directa(q); r.push({v, X: fk.X, Y: fk.Y, Z: fk.Z});
  }
  out.barrido[eje] = r;
}
// 5: rango completo
let detMin = 1e99, detMax = 0, muMin = 1e99, muMax = 0, n = 0;
for (let i = 0; i <= 34; i++) for (let j = 0; j <= 34; j++) {
  const jj = K.jacobiano({theta: 0, sX: 170*i/34, sY: 170*j/34});
  const d = Math.abs(jj.det); detMin = Math.min(detMin, d); detMax = Math.max(detMax, d);
  muMin = Math.min(muMin, jj.transmision); muMax = Math.max(muMax, jj.transmision); n++;
}
out.rango = {n, detMin, detMax, muMin, muMax};
console.log(JSON.stringify(out));
"""


def main():
    d = json.loads(subprocess.run(['node', '-e', NODE, JS], capture_output=True, text=True, check=True).stdout)
    os.makedirs(os.path.join(AQUI, 'datos'), exist_ok=True)
    J = np.array(d['J0']); p0 = d['p0']; q0 = d['q0']

    # 4. error de la salida linealizada
    fig, ax = plt.subplots(1, 3, figsize=(13, 3.8))
    eje_info = {'sX': ('carro X  $s_X$ [mm]', 1, 1.0), 'sY': ('carro Y  $s_Y$ [mm]', 2, 1.0),
                'theta': ('base  $\\theta$ [°]', 0, math.pi / 180)}
    d['error_lineal'] = {}
    for k, (eje, (rot, col, esc)) in enumerate(eje_info.items()):
        b = d['barrido'][eje]; v = np.array([r['v'] for r in b])
        real = np.array([[r['X'], r['Y'], r['Z']] for r in b])
        dx = (v - q0[eje]) * esc
        lin = np.array([p0['X'], p0['Y'], p0['Z']]) + np.outer(dx, J[:, col])
        err = np.linalg.norm(real - lin, axis=1)
        a = ax[k]
        for i, (nom, c) in enumerate(zip('XYZ', ['#0B7A73', '#C2620C', '#334155'])):
            if np.ptp(real[:, i]) < 1e-6 and np.ptp(lin[:, i]) < 1e-6: continue
            a.plot(v, real[:, i], color=c, lw=2, label=f'{nom} no lineal')
            a.plot(v, lin[:, i], color=c, lw=1.4, ls='--', label=f'{nom} con $C=J(q_0)$')
        a.axvline(q0[eje], color='#94A3B8', lw=1, ls=':')
        a.set_xlabel(rot); a.set_ylabel('posición de la garra [mm]'); a.grid(alpha=.3)
        a2 = a.twinx(); a2.fill_between(v, err, color='#B42318', alpha=.12); a2.set_ylabel('error [mm]', color='#B42318')
        a2.tick_params(axis='y', colors='#B42318')
        a.legend(fontsize=7, loc='upper left')
        # rango en el que el error es menor que 1 mm y 5 mm
        def rango(tol):
            ok = v[err < tol]; return [float(ok.min()), float(ok.max())] if len(ok) else None
        d['error_lineal'][eje] = {'max': float(err.max()), '1mm': rango(1.0), '5mm': rango(5.0)}
    fig.suptitle('Salida linealizada $p \\approx p_0 + C\\,(x - x_0)$ frente a la cinemática directa (q0 = 0°, 85, 85)',
                 fontsize=11)
    fig.tight_layout(); fig.savefig(os.path.join(AQUI, 'datos', 'linealizacion_salida.png'), dpi=150)

    with open(os.path.join(AQUI, 'datos', 'cinematica_salida.json'), 'w') as f:
        json.dump(d, f, indent=1)

    # Tablas LaTeX
    c = lambda x, n=1: f'{x:.{n}f}'.replace('.', '{,}').replace('-', '$-$')
    L = ['% Generado por laboratorios/lab04_identificacion_y_ddl/cinematica_salida.py (no editar a mano)',
         '\\begin{table}[H]\\centering\\small',
         '\\begin{tabular}{@{}rrr|rrrr|r@{}}\\toprule',
         '$\\theta$ [°] & $s_X$ [mm] & $s_Y$ [mm] & $X$ [mm] & $Y$ [mm] & $Z$ [mm] & $\\varphi$ [°] & error inversa\\\\\\midrule']
    for r in d['puntos']:
        q = r['q']
        m, ex = f"{r['err']:.0e}".split('e')
        L.append(f"{c(q['theta'],0)} & {c(q['sX'],0)} & {c(q['sY'],0)} & {c(r['X'])} & {c(r['Y'])} & {c(r['Z'])} & "
                 f"{c(r['phi'])} & ${m}\\cdot10^{{{int(ex)}}}$\\\\")
    L += ['\\bottomrule\\end{tabular}',
          '\\caption{Cinemática directa en puntos de prueba y error de ida y vuelta directa $\\rightarrow$ inversa '
          '(máximo de $|\\Delta\\theta|$ [°], $|\\Delta s_X|$, $|\\Delta s_Y|$ [mm]). Calculado con '
          '\\codigo{web/js/cinematica.js}.}', '\\label{tab:fk_ik}\\end{table}', '']
    e = d['error_lineal']; rg = d['rango']
    fmt_r = lambda x, u: (f'{c(x[0],0)} a {c(x[1],0)} {u}' if x else '---')
    L += ['\\begin{table}[H]\\centering\\small',
          '\\begin{tabular}{@{}lccc@{}}\\toprule',
          'Variable que se aleja de $q_0$ & error máximo en todo el recorrido & error $<1$ mm & error $<5$ mm\\\\\\midrule',
          f"Base $\\theta$ ($-60$° a 60°) & {c(e['theta']['max'])} mm & {fmt_r(e['theta']['1mm'], '°')} & {fmt_r(e['theta']['5mm'], '°')}\\\\",
          f"Carro X $s_X$ (0 a 170 mm) & {c(e['sX']['max'], 3)} mm & {fmt_r(e['sX']['1mm'], 'mm')} & {fmt_r(e['sX']['5mm'], 'mm')}\\\\",
          f"Carro Y $s_Y$ (0 a 170 mm) & {c(e['sY']['max'])} mm & {fmt_r(e['sY']['1mm'], 'mm')} & {fmt_r(e['sY']['5mm'], 'mm')}\\\\",
          '\\bottomrule\\end{tabular}',
          '\\caption{Error de la ecuación de salida linealizada frente a la cinemática directa, moviendo una '
          'variable de estado por vez desde $q_0 = (0°, 85, 85)$.}', '\\label{tab:error_lineal}\\end{table}', '']
    texto = '\n'.join(L[1:]).strip().split('\n\n')       # tabla de ida y vuelta | tabla del error lineal
    open(TEX, 'w').write(L[0] + '\n' + texto[0].strip() + '\n')
    open(TEX.replace('tabla_cinematica', 'tabla_error_lineal'), 'w').write(L[0] + '\n' + texto[1].strip() + '\n')
    print('J(q0) =\n', np.array2string(J, precision=3, suppress_small=True), '\n|det| =', round(abs(d['det0']), 1))
    print('error lineal:', json.dumps(e))
    print('rango:', json.dumps(rg))
    print('ida y vuelta máx:', max(r['err'] for r in d['puntos']))


if __name__ == '__main__':
    main()
