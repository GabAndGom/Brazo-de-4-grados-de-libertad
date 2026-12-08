"""
Evaluación de la Fase II frente a las guías 4 y 5: cada objetivo y cada tarea, por asignatura, con lo hecho,
la evidencia, el estado y lo que falta. Fuente única para los informes (tablas LaTeX) y las diapositivas (JSON).

    python3 evaluacion_fase2.py
Estado al 05/12/2026 (ensayo escalón y medición de la garra hechos con la planta real).
"""
import json, os

AQUI = os.path.dirname(os.path.abspath(__file__))
FUENTES = os.path.join(AQUI, '..', 'fuentes', 'laboratorios')
FECHA = '05/12/2026'
C, P, F, N = 'cumplido', 'parcial', 'pendiente', 'no realizable'

LABS = {
    4: dict(
        carpeta='lab04_identificacion_y_ddl',
        objetivos=[
            ('ETN-902 / ETN-1034', 'Identificación experimental por caja negra (prueba escalón, función de transferencia continua)',
             'Ensayo escalón automatizado en la planta real (4 frecuencias, eje X): $K e^{-t_d s}/s$ con $f_{ef} = f$ ($\\pm0{,}3$~\\%), $t_d \\approx 0{,}46$~s y 0,64~s fijos por movimiento',
             P, '$\\tau$ no es medible sin sensor continuo; solo un eje ensayado', 85),
            ('ETN-902 / ETN-1034', 'Modelado analítico multivariable: ecuaciones y variables del espacio de estados',
             'Leyes del motor paso a paso, torque e inercia, $A = 0$, $B(\\kappa)$ conmutada, $C = J(q_0)$ de la cinemática completa (directa, inversa, jacobiano)',
             C, 'parámetros numéricos de inercia y fricción (no medidos)', 90),
            ('ETN-1000', 'Estructuración física de la base con herramienta CASE (DDL)',
             '\\codigo{brazo\\_4gdl.sql} (15 tablas) y modelo en pgModeler con DDL regenerado idéntico',
             C, '—', 100),
            ('ETN-1000', 'Diccionarios y restricciones (tipos, PK, FK, NOT NULL)',
             'tipos justificados, 18 FK con reglas, CHECK y UNIQUE; diccionario generado', C, '—', 100),
        ],
        tareas=[
            ('1', 'ETN-902', 'Prueba estímulo-respuesta (escalón)', 'prueba\\_escalon.py en la planta real', C),
            ('2', 'ETN-902', 'Captura de datos de planta en CSV', '4 CSV «planta real» + 26 movimientos del 28/11', C),
            ('3', 'ETN-902', 'Identificación clásica (Smith / Sundaresan)', 'integrador: no hay curva que se estabilice; $K$ y $t_d$ identificados', N),
            ('4', 'ETN-1034', 'Ecuaciones de estado analíticas', 'motor paso a paso, torque e inercia', C),
            ('5', 'ETN-1034', 'Matrices $\\dot x = Ax + Bu$ y significado de $x$', '$A$, $B(\\kappa)$, $C = J(q_0)$, $D$', C),
            ('6', 'ETN-1000', 'Script DDL de la estructura', 'brazo\\_4gdl.sql + pgModeler (CASE)', C),
            ('7', 'ETN-1000', 'Integridad referencial (FK, RESTRICT, CASCADE)', '18 FK verificadas en el catálogo', C),
            ('8', 'ETN-1000', 'Ejecución en la PC del laboratorio', 'ejecutado sin errores en la PC del laboratorio (PostgreSQL 16.2), donde corre la base real brazo4gdl', C),
            ('9--10', 'Auxiliar', 'Aprobación de la señal y soporte SQL', 'escalón dentro de 500--5000~Hz', C),
            ('11--12', 'Docente', 'Auditoría de modelos y del backend', 'pendiente de la revisión', F),
        ]),
    5: dict(
        carpeta='lab05_gemelo_y_triggers',
        objetivos=[
            ('ETN-902 / ETN-1034', 'Gemelo digital dinámico (Simulink) y su respuesta',
             '\\codigo{gemelo\\_brazo.slx} (99,4--99,9~\\% vs.\\ simulador), app del gemelo; frente a la planta: velocidad correcta, garra 82,3~\\%',
             P, 'fidelidad física $< 95$~\\%: corregir la cinemática del carro Y y volver a medir', 70),
            ('ETN-902 / ETN-1034', 'Discretización (plano Z) y elección de $T_s$ con Nyquist y compromiso dinámico',
             'ZOH: $G(z) = bT_s/(z-1)$, $G = I$, $H = T_sB$; $T_s$ = 25 / 155~ms con Nyquist y la regla aplicada al lazo cerrado',
             P, '$\\tau$ de la mecánica no medible', 80),
            ('ETN-1000', 'Programación del servidor (funciones y triggers PL/pgSQL)',
             '\\codigo{verificar\\_limites\\_variables()}, trigger y vistas con los nombres de la guía', C, 'procedimientos de uso, si se piden', 95),
            ('ETN-1000', 'Seguridad funcional por software (detectar y alertar)',
             'alerta UTC, planta en falso, dato desviado; 8/8 pruebas y 20 descartes reales', C, '—', 100),
        ],
        tareas=[
            ('16', 'ETN-902', 'Gemelo en Simulink con el CSV y contraste con la planta', 'slx generado; planta real: 82,3~\\% en la garra', P),
            ('17', 'ETN-902', 'Discretización analítica con ZOH', 'desarrollada a mano, Python y MATLAB', C),
            ('18', 'ETN-902', 'Selección de $T_s$ ($\\tau/10 \\le T_s \\le \\tau/4$)', 'límites reales + Nyquist; regla sobre $\\tau$ de lazo cerrado', P),
            ('19', 'ETN-1034', 'Simulación en espacio de estados (Simulink)', 'State-Space y Discrete State-Space', C),
            ('20', 'ETN-1034', 'Rangos de $M_C$ y $M_O$', 'ctrb/obsv: no apto para realimentación de estados', C),
            ('21', 'ETN-1000', 'Trigger \\codigo{verificar\\_limites\\_variables()}', 'BEFORE INSERT OR UPDATE + vista historico\\_telemetria', C),
            ('22', 'ETN-1000', 'Lógica del filtro (alerta UTC, planta en falso)', 'clock\\_timestamp(), RETURN NULL', C),
            ('23', 'ETN-1000', 'Pruebas de inyección', '8/8 + 18\\,000 muestras + 20 descartes reales', C),
            ('24--25', 'Auxiliar', 'Auditoría de fidelidad ($>95$~\\%) y triggers', 'garra 82,3~\\%: no cumple todavía; triggers ok', P),
            ('26--27', 'Docente', 'Revisión de $T_s$ y aprobación del gemelo (firma)', 'pendiente; la firma requiere $> 95$~\\%', F),
            ('28--30', 'Entregables', '.slx/.m, script PL/pgSQL, informe de cierre', '.slx y .sql cumplidos; informe con fidelidad 82,3~\\%', P),
        ]),
}

SELLO = {C: '\\cumple', P: '\\parcial', F: '\\falta', N: '\\textsf{\\small N/R}'}


def tex(n, lab):
    L = [f'% Generado por desarrollo/seguimiento/evaluacion_fase2.py ({FECHA}); no editar a mano',
         '\\begin{center}\\small', '\\begin{tabularx}{\\linewidth}{>{\\raggedright}p{2.2cm} >{\\raggedright}p{3.6cm} >{\\raggedright}X c c}',
         '\\toprule', '\\textbf{Asignatura} & \\textbf{Objetivo de la guía} & \\textbf{Logrado} & \\textbf{Estado} & \\textbf{\\%}\\\\', '\\midrule']
    for a, o, l, e, falta, pct in lab['objetivos']:
        extra = '' if falta == '—' else f' \\emph{{Falta: {falta}.}}'
        L.append(f'{a} & {o} & {l}.{extra} & {SELLO[e]} & {pct}\\\\')
    L += ['\\bottomrule', '\\end{tabularx}', '\\end{center}', '',
          '\\begin{center}\\small', '\\begin{tabularx}{\\linewidth}{c >{\\raggedright}p{1.7cm} >{\\raggedright}p{4.6cm} >{\\raggedright}X c}',
          '\\toprule', '\\textbf{Nº} & \\textbf{Quién} & \\textbf{Tarea de la guía} & \\textbf{Qué se hizo} & \\textbf{Estado}\\\\', '\\midrule']
    for num, quien, t, h, e in lab['tareas']:
        L.append(f'{num} & {quien} & {t} & {h} & {SELLO[e]}\\\\')
    L += ['\\bottomrule', '\\end{tabularx}', '\\end{center}']
    prom = sum(o[5] for o in lab['objetivos']) / len(lab['objetivos'])
    L.append(f'\\noindent Avance promedio de los objetivos: \\textbf{{{prom:.0f}~\\%}}. N/R: no realizable con la planta actual (justificado en el informe).')
    return '\n'.join(L) + '\n'


def plano(x):
    for a, b in (('\\codigo{', ''), ('\\_', '_'), ('\\%', '%'), ('~', ' '), ('$', ''), ('\\pm', '±'), ('\\tau', 'τ'),
                 ('\\kappa', 'κ'), ('\\le', '≤'), ('\\dot x', 'ẋ'), ('e^{-t_d s}', 'e^(−t_d s)'), ('_{ef}', '_ef'), ('q_0', 'q₀'),
                 ('\\approx', '≈'), ('\\,', ' '), ('\\emph{', ''), ('{,}', ','), ('--', '–'), ('\\ ', ' '), ('{', ''), ('}', ''), ('\\', '')):
        x = x.replace(a, b)
    return x


def main():
    datos = {}
    for n, lab in LABS.items():
        ruta = os.path.join(FUENTES, lab['carpeta'], f'evaluacion_lab0{n}.tex')
        open(ruta, 'w', encoding='utf-8').write(tex(n, lab))
        datos[n] = {'objetivos': [[plano(str(v)) for v in o] for o in lab['objetivos']],
                    'tareas': [[plano(v) for v in t] for t in lab['tareas']],
                    'promedio': round(sum(o[5] for o in lab['objetivos']) / len(lab['objetivos']))}
        print(ruta, 'promedio', datos[n]['promedio'])
    json.dump(datos, open(os.path.join(AQUI, 'evaluacion_fase2.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
