"""
Laboratorio 4: desarrollo numérico paso a paso de la cinemática directa, la inversa y el jacobiano en el punto
de operación q0 = (0°, 85 mm, 85 mm), con los parámetros y derivados del MISMO código del gemelo
(web/js/cinematica.js, por Node). Escribe las tablas del informe (desarrollo_cinematica_lab04_fk/_ik/_jac.tex) y
datos/desarrollo_cinematica.json.

    python3 desarrollo_cinematica.py
"""
import json, math, os, subprocess

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, '..', '..', '..', '..'))
JS = os.path.join(RAIZ, 'web', 'js', 'cinematica.js')
TEX = os.path.join(RAIZ, 'semestres', '2026_II', 'desarrollo', 'fuentes', 'laboratorios', 'lab04_identificacion_y_ddl',
                   'desarrollo_cinematica_lab04.tex')   # se escribe en tres partes: _fk, _ik y _jac
Q0 = dict(theta=0.0, sX=85.0, sY=85.0)

NODE = r"""
const K = require(process.argv[1]); const q = JSON.parse(process.argv[2]);
const fk = K.directa(q), jac = K.jacobiano(q);
const ik = K.inversa({X: fk.X, Y: fk.Y, Z: fk.Z}, {thetaActual: q.theta});
// gamma alrededor de phi para la derivada gamma' (diferencias centradas)
const h = 1e-4, fp = K.directa({theta: q.theta, sX: q.sX, sY: q.sY + h}), fm = K.directa({theta: q.theta, sX: q.sX, sY: q.sY - h});
console.log(JSON.stringify({p: K.parametros, d: K.derivados, fk, J: jac.J, det: jac.det, mu: jac.transmision,
  dphi: jac.dphi_dsY, dgamma: (fp.gamma - fm.gamma) / (2 * h), ik}));
"""


def main():
    o = json.loads(subprocess.run(['node', '-e', NODE, JS, json.dumps(Q0)], capture_output=True, text=True, check=True).stdout)
    p, d, fk = o['p'], o['d'], o['fk']
    rad = math.radians
    # ---------------------------------------------------------------- directa, paso a paso
    SY = d['carreraLibre'] - 2 * p['holgura']
    g = SY - Q0['sY']
    cx, ch = g + d['cu0'], d['ch']
    dist = math.hypot(cx, ch)
    cos_al = (p['a'] ** 2 + dist ** 2 - p['L12'] ** 2) / (2 * p['a'] * dist)
    al = math.acos(cos_al)
    psi = math.atan2(ch, cx) - al
    phi = psi - rad(p['beta'])
    wu, wh = -p['L9'] * math.cos(phi), p['L14'] - p['L9'] * math.sin(phi)
    w = math.hypot(wu, wh); v = math.hypot(p['uE2'], p['L14E'])
    k = (v * v + w * w - p['L13'] ** 2) / (2 * v * w)
    gam = math.atan2(wh, wu) - math.atan2(p['L14E'], p['uE2']) - math.acos(k)
    uA = d['u5_0'] + Q0['sX'] + p['uA']
    r = uA + p['L9'] * math.cos(phi) + p['dg'] * math.cos(gam)
    z = d['hA'] + p['L9'] * math.sin(phi) + p['dg'] * math.sin(gam)
    assert abs(r - fk['r']) < 1e-9 and abs(z - fk['z']) < 1e-9 and abs(math.degrees(phi) - fk['phi']) < 1e-9
    # ---------------------------------------------------------------- inversa, paso a paso (rama real)
    X, Y, Z = fk['X'], fk['Y'], fk['Z']
    r_i = math.hypot(X, Y); th_i = math.degrees(math.atan2(Y, X))
    sol = next(s for s in o['ik']['soluciones'] if s['rama'] == 'adelante')
    psi_i = phi + rad(p['beta'])
    bx, bz = p['a'] * math.cos(psi_i), p['a'] * math.sin(psi_i)
    disc = p['L12'] ** 2 - (ch - bz) ** 2
    g_mas, g_men = bx + math.sqrt(disc) - d['cu0'], bx - math.sqrt(disc) - d['cu0']
    sX_i = r_i - p['dg'] * math.cos(gam) - p['L9'] * math.cos(phi) - d['u5_0'] - p['uA']
    # ---------------------------------------------------------------- jacobiano
    J = o['J']; dphi = math.radians(o['dphi'])                  # rad/mm
    dgam = math.radians(o['dgamma']) / dphi                     # dγ/dφ (adimensional)
    rho = -p['L9'] * math.sin(phi) - p['dg'] * math.sin(gam) * dgam
    zeta = p['L9'] * math.cos(phi) + p['dg'] * math.cos(gam) * dgam
    res = dict(SY=SY, g=g, cx=cx, ch=ch, d=dist, alpha=math.degrees(al), psi=math.degrees(psi), phi=math.degrees(phi),
               wu=wu, wh=wh, w=w, v=v, gamma=math.degrees(gam), uA=uA, r=r, z=z, r_i=r_i, th_i=th_i,
               bx=bx, bz=bz, disc=disc, g_mas=g_mas, g_men=g_men, sY_mas=SY - g_mas, sY_men=SY - g_men,
               sX_i=sX_i, sol=sol['q'], dphi=dphi, dgam=dgam, rho=rho, zeta=zeta, J=J, det=o['det'], mu=o['mu'],
               u5_0=d['u5_0'], hA=d['hA'], cu0=d['cu0'])
    os.makedirs(os.path.join(AQUI, 'datos'), exist_ok=True)
    json.dump(res, open(os.path.join(AQUI, 'datos', 'desarrollo_cinematica.json'), 'w'), indent=1)

    c = lambda x, n=2: f'{x:.{n}f}'.replace('.', '{,}').replace('-', '$-$')
    T = ['% Generado por laboratorios/lab04_identificacion_y_ddl/desarrollo_cinematica.py (no editar a mano)',
         '\\begin{table}[H]\\centering\\small', '\\begin{tabular}{@{}rlll@{}}\\toprule',
         'Paso & Cálculo & Fórmula & Valor\\\\\\midrule',
         f"1 & posición del bloque 1 & $g = S_Y - s_Y = {c(SY,0)} - 85$ & {c(g,1)} mm\\\\",
         f"  & $C - A$ & $(g + c_{{u0}},\\ c_h)$ & ({c(cx,1)}; {c(ch,1)}) mm\\\\",
         f"2 & distancia $A$--$C$ & $d = \\sqrt{{(g+c_{{u0}})^2 + c_h^2}}$ & {c(dist)} mm\\\\",
         f"  & ángulo en $A$ (cosenos) & $\\alpha = \\arccos\\frac{{a^2+d^2-L_{{12}}^2}}{{2ad}}$ & {c(math.degrees(al))}°\\\\",
         f"  & ángulo de $A$--$B$ & $\\psi = \\operatorname{{atan2}}(c_h, g+c_{{u0}}) - \\alpha$ & {c(math.degrees(psi))}°\\\\",
         f"3 & ángulo del brazo & $\\varphi = \\psi - \\beta = \\psi - {c(p['beta'],1)}°$ & {c(math.degrees(phi))}°\\\\",
         f"4 & $\\mathbf{{w}} = A' - E$ & $(-L_9\\cos\\varphi,\\ L_{{14}} - L_9\\sin\\varphi)$ & ({c(wu,1)}; {c(wh,1)}) mm\\\\",
         f"  & inclinación de la pinza & ec.\\ de $\\gamma$ (cierre de la varilla 13) & {c(math.degrees(gam))}°\\\\",
         f"5 & pivote $A$ en el bastidor & $u_{{50}} + s_X + u_A = {c(d['u5_0'],2)} + 85 + {c(p['uA'],1)}$ & {c(uA)} mm\\\\",
         f"  & alcance de la garra & $r = u_A^{{abs}} + L_9\\cos\\varphi + d_g\\cos\\gamma$ & {c(r)} mm\\\\",
         f"  & altura de la garra & $z = h_A + L_9\\sin\\varphi + d_g\\sin\\gamma$ & {c(z)} mm\\\\",
         '\\bottomrule\\end{tabular}',
         '\\caption{Cinemática directa paso a paso en $q_0 = (0°, 85, 85)$. Con $\\theta = 0$: $X = r$, $Y = 0$, $Z = z$.}',
         '\\label{tab:fk_pasos}\\end{table}', '',
         '\\begin{table}[H]\\centering\\small', '\\begin{tabular}{@{}rlll@{}}\\toprule',
         'Paso & Cálculo & Fórmula & Valor\\\\\\midrule',
         f"1 & base & $r = \\sqrt{{X^2+Y^2}}$, $\\theta = \\operatorname{{atan2}}(Y, X)$ & $r$ = {c(r_i)} mm, $\\theta$ = {c(th_i,1)}°\\\\",
         f"2 & ángulo del brazo & bisección de $z(\\varphi) = Z$ en $[-90°, 90°]$ & $\\varphi$ = {c(math.degrees(phi))}°, $\\gamma$ = {c(math.degrees(gam))}°\\\\",
         f"3 & carro X & $s_X = r - d_g\\cos\\gamma - L_9\\cos\\varphi - u_{{50}} - u_A$ & {c(sX_i)} mm\\\\",
         f"4 & punto $B$ & $\\psi = \\varphi + \\beta$; $(a\\cos\\psi,\\ a\\sin\\psi)$ & ({c(bx,1)}; {c(bz,1)}) mm\\\\",
         f"  & discriminante & $L_{{12}}^2 - (c_h - a\\sin\\psi)^2$ & {c(disc,0)} mm²\\\\",
         f"  & dos soluciones de $g$ & $a\\cos\\psi \\pm\\sqrt{{\\cdot}} - c_{{u0}}$ & {c(g_mas,1)} / {c(g_men,1)} mm\\\\",
         f"  & carro Y & $s_Y = S_Y - g$ & {c(SY-g_mas,1)} / {c(SY-g_men,1)} mm\\\\",
         f"5 & selección & rama de montaje real (repite $\\psi$) y $0 \\le s_Y \\le 170$ & $s_Y$ = {c(sol['q']['sY'],2)} mm\\\\",
         '\\bottomrule\\end{tabular}',
         '\\caption{Cinemática inversa paso a paso desde la posición de la tabla~\\ref{tab:fk_pasos}: recupera $q_0$.}',
         '\\label{tab:ik_pasos}\\end{table}', '',
         '\\begin{table}[H]\\centering\\small', '\\begin{tabular}{@{}lll@{}}\\toprule',
         'Magnitud & Expresión & Valor en $q_0$\\\\\\midrule',
         f"$\\varphi' = d\\varphi/ds_Y$ & cierre de la biela 12 (derivada implícita) & {c(dphi*1000,3)}$\\cdot10^{{-3}}$ rad/mm ({c(math.degrees(dphi),3)} °/mm)\\\\",
         f"$\\gamma' = d\\gamma/d\\varphi$ & cierre de la varilla 13 & {c(dgam,4)}\\\\",
         f"$\\rho = \\partial r/\\partial\\varphi$ & $-L_9\\sin\\varphi - d_g\\sin\\gamma\\,\\gamma'$ & {c(rho)} mm/rad\\\\",
         f"$\\zeta = \\partial z/\\partial\\varphi$ & $L_9\\cos\\varphi + d_g\\cos\\gamma\\,\\gamma'$ & {c(zeta)} mm/rad\\\\",
         f"$J_{{13}} = \\cos\\theta\\,\\rho\\,\\varphi'$ & alcance por mm de carro Y & {c(rho*dphi,3)} (código: {c(J[0][2],3)})\\\\",
         f"$J_{{33}} = \\zeta\\,\\varphi'$ & altura por mm de carro Y & {c(zeta*dphi,3)} (código: {c(J[2][2],3)})\\\\",
         f"$J_{{21}} = r\\cos\\theta$ & desplazamiento lateral por rad de base & {c(r,1)} (código: {c(J[1][0],1)})\\\\",
         f"$|\\det J| = r\\,\\zeta\\,\\varphi'$ & & {c(abs(r*zeta*dphi),0)} mm²/rad (código: {c(abs(o['det']),0)})\\\\",
         f"ángulo de transmisión $\\mu$ & entre la biela 12 y $A$--$B$ & {c(o['mu'],1)}°\\\\",
         '\\bottomrule\\end{tabular}',
         '\\caption{Jacobiano en $q_0$: los valores analíticos coinciden con las diferencias centradas del código.}',
         '\\label{tab:jac_pasos}\\end{table}']
    partes = '\n'.join(T[1:]).split('\n\n')          # tres tablas: directa, inversa, jacobiano
    for sufijo, texto in zip(('fk', 'ik', 'jac'), partes):
        open(TEX.replace('.tex', f'_{sufijo}.tex'), 'w').write(T[0] + '\n' + texto.strip() + '\n')
    print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in res.items() if k not in ('J', 'sol')}, indent=0))
    print('sol', res['sol'], 'J', res['J'])


if __name__ == '__main__':
    main()
