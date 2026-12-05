"""
Figuras de la guía de toma de datos (TOMA_DE_DATOS_PENDIENTES.md): fotos anotadas de la planta y esquemas
dibujados con la cinemática del gemelo (web/js/cinematica.js, por Node).

    python3 generar_figuras.py        -> f1..f6 en esta carpeta
"""
import json, math, os, subprocess
from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle, Wedge

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, '..', '..', '..', '..'))
FOTOS = os.path.join(RAIZ, 'global', 'fotos-planta')
JS = os.path.join(RAIZ, 'web', 'js', 'cinematica.js')
TEAL, NAR, ROJO, GRIS, TXT = '#0B7A73', '#C2620C', '#B42318', '#64748B', '#1F2937'
FUENTE = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


def fuente(t):
    return ImageFont.truetype(FUENTE, t)


def etiqueta(d, xy_txt, xy_punta, texto, color, tam=34, num=None):
    """Flecha desde un rótulo con fondo blanco hasta un punto de la foto."""
    d.line([xy_txt, xy_punta], fill=color, width=6)
    x, y = xy_punta
    d.ellipse([x - 13, y - 13, x + 13, y + 13], outline=color, width=6)
    f = fuente(tam)
    texto = (f'{num}  ' if num else '') + texto
    l, t, r, b = d.textbbox(xy_txt, texto, font=f, anchor='mm')
    d.rounded_rectangle([l - 16, t - 10, r + 16, b + 10], 12, fill='white', outline=color, width=5)
    d.text(xy_txt, texto, font=f, fill=color, anchor='mm')


def foto_partes():
    im = Image.open(os.path.join(FOTOS, 'brazo_vista_general.jpg')).convert('RGB')
    d = ImageDraw.Draw(im)
    etiqueta(d, (330, 960), (520, 880), 'Base giratoria (θ)', TEAL)
    etiqueta(d, (250, 470), (330, 610), 'Carros X e Y (husillos)', TEAL)
    etiqueta(d, (780, 110), (720, 300), 'Brazo (sube y baja con el carro Y)', TEAL)
    etiqueta(d, (1360, 470), (1450, 265), 'Garra: aquí está el TCP', ROJO)
    etiqueta(d, (1120, 880), (1150, 700), 'Mesa: referencia de altura z = 0', NAR)
    im.save(os.path.join(AQUI, 'f1_partes_del_brazo.jpg'), quality=88)


def foto_botonera():
    im = Image.open(os.path.join(FOTOS, 'botonera.jpg')).convert('RGB')
    d = ImageDraw.Draw(im)
    etiqueta(d, (300, 120), (152, 455), 'QS: seta de emergencia', ROJO, 32)
    etiqueta(d, (700, 300), (440, 440), 'QA: selector en AUTO (I0.5)', TEAL, 32)
    im.save(os.path.join(AQUI, 'f2_botonera.jpg'), quality=88)


def foto_tcp():
    im = Image.open(os.path.join(FOTOS, 'garra_solenoide.jpg')).convert('RGB')
    d = ImageDraw.Draw(im)
    x, y = 905, 395
    d.line([(x - 40, y), (x + 40, y)], fill=ROJO, width=7); d.line([(x, y - 40), (x, y + 40)], fill=ROJO, width=7)
    d.ellipse([x - 22, y - 22, x + 22, y + 22], outline=ROJO, width=6)
    etiqueta(d, (600, 760), (x, y + 10), 'TCP: centro entre las mordazas', ROJO, 34)
    im.save(os.path.join(AQUI, 'f3_tcp_garra.jpg'), quality=88)


def cinematica(poses):
    code = ("const K=require(process.argv[1]);const q=JSON.parse(process.argv[2]);"
            "console.log(JSON.stringify(q.map(p=>K.directa({theta:p[0],sX:p[1],sY:p[2]}))))")
    return json.loads(subprocess.run(['node', '-e', code, JS, json.dumps(poses)], capture_output=True, text=True, check=True).stdout)


def dibujar_brazo(ax, fk, color=TEAL, alfa=1.0, lw=4):
    P = fk['puntos']; T = (fk['r'], fk['z'])
    u = lambda k: (P[k]['u'], P[k]['h'])
    ax.add_patch(Rectangle((-60, 0), 120, 25, color=GRIS, alpha=.5 * alfa))                 # base giratoria
    ax.plot([0, 0], [25, 230], color=GRIS, lw=10, alpha=.6 * alfa, solid_capstyle='butt')   # columna
    ax.plot([-20, P['A']['u'] + 40], [250, 250], color=GRIS, lw=7, alpha=.6 * alfa)          # carros / bastidor
    for a, b in (('C', 'B'), ('A', 'E'), ('A2', 'E2')):
        ax.plot(*zip(u(a), u(b)), color=color, lw=lw, alpha=alfa, solid_capstyle='round')
    ax.plot(*zip(u('A'), u('B')), color=color, lw=lw, alpha=alfa)
    ax.plot(*zip(u('E'), T), color=color, lw=lw + 2, alpha=alfa)                             # pinza
    for k in ('A', 'B', 'C', 'E'):
        ax.add_patch(Circle(u(k), 7, color='white', ec=color, lw=2, alpha=alfa, zorder=3))
    return T


def esquema_lateral():
    fk = cinematica([[0, 85, 85]])[0]
    fig, ax = plt.subplots(figsize=(11, 6.6))
    ax.axhline(0, color=NAR, lw=3); ax.text(700, -22, 'MESA (z = 0)', color=NAR, ha='right', fontweight='bold')
    ax.axvline(0, color=TXT, lw=1.5, ls=(0, (8, 5)))
    ax.text(8, 560, 'EJE DE GIRO\nde la base\n(marcar con cinta)', color=TXT, fontsize=10, fontweight='bold', va='top')
    T = dibujar_brazo(ax, fk)
    ax.plot(*T, marker='+', ms=26, mew=4, color=ROJO, zorder=5); ax.add_patch(Circle(T, 12, fill=False, ec=ROJO, lw=3, zorder=5))
    ax.text(T[0] + 18, T[1] + 22, 'TCP', color=ROJO, fontweight='bold', fontsize=13)
    # plomada / escuadra desde el TCP a la mesa
    ax.plot([T[0], T[0]], [0, T[1]], color=ROJO, lw=1.5, ls=':')
    ax.add_patch(Circle((T[0], 0), 9, color=ROJO, zorder=5))
    ax.text(T[0] - 14, 14, 'marca en la mesa\nbajo el TCP (escuadra)', color=ROJO, fontsize=9.5, ha='right')
    # cotas
    ax.add_patch(FancyArrowPatch((0, -70), (T[0], -70), arrowstyle='<|-|>', mutation_scale=22, color=TEAL, lw=3))
    ax.text(T[0] / 2, -100, 'r = distancia HORIZONTAL del eje de giro al TCP', color=TEAL, ha='center', fontsize=12, fontweight='bold')
    ax.add_patch(FancyArrowPatch((T[0] + 95, 0), (T[0] + 95, T[1]), arrowstyle='<|-|>', mutation_scale=22, color=TEAL, lw=3))
    ax.text(T[0] + 112, T[1] / 2, 'z = ALTURA\ndel TCP\nsobre la mesa', color=TEAL, fontsize=12, fontweight='bold', va='center')
    ax.set_xlim(-90, 820); ax.set_ylim(-130, 580); ax.set_aspect('equal'); ax.axis('off')
    ax.set_title('Qué medir en cada pose (vista lateral, pose θ = 0°, s_X = 85, s_Y = 85)', fontsize=13, color=TXT, loc='left')
    fig.tight_layout(); fig.savefig(os.path.join(AQUI, 'f4_que_medir_r_z.png'), dpi=130); plt.close(fig)


def vista_superior():
    fig, ax = plt.subplots(figsize=(8, 7))
    ax.add_patch(Circle((0, 0), 70, color=GRIS, alpha=.45)); ax.plot(0, 0, '+', ms=20, mew=3, color=TXT)
    ax.text(0, 95, 'eje de giro', ha='center', color=TXT, fontweight='bold')
    r = 578
    for th, col, et in ((0, TEAL, 'θ = 0°'), (45, NAR, 'θ = +45°'), (-45, NAR, 'θ = −45°')):
        t = math.radians(th); x, y = r * math.cos(t), r * math.sin(t)
        ax.plot([0, x], [0, y], color=col, lw=5 if th == 0 else 3, alpha=1 if th == 0 else .8, solid_capstyle='round')
        ax.plot(x, y, marker='+', ms=20, mew=3, color=ROJO); ax.text(x + 34, y, et, color=col, fontweight='bold', va='center')
    ax.add_patch(Wedge((0, 0), 200, -45, 45, width=4, color=NAR))
    ax.annotate('', xy=(r, -70), xytext=(0, -70), arrowprops=dict(arrowstyle='<|-|>', color=TEAL, lw=2.5))
    ax.text(r / 2 + 40, -110, 'r: siempre en línea recta desde el eje de giro', ha='center', color=TEAL, fontweight='bold', bbox=dict(fc='white', ec='none', pad=2), zorder=6)
    ax.text(r + 30, 70, 'hacia el sensor\ninductivo (θ = 0°)', color=GRIS, fontsize=9.5)
    ax.set_xlim(-120, 760); ax.set_ylim(-520, 520); ax.set_aspect('equal'); ax.axis('off')
    ax.set_title('Vista superior: las poses con la base girada (filas 10 y 11)', loc='left', color=TXT)
    fig.tight_layout(); fig.savefig(os.path.join(AQUI, 'f5_vista_superior.png'), dpi=130); plt.close(fig)


def poses():
    P = [[0, 0, 0], [0, 85, 0], [0, 170, 0], [0, 0, 85], [0, 85, 85], [0, 170, 85], [0, 0, 170], [0, 85, 170], [0, 170, 170]]
    fks = cinematica(P)
    fig, axs = plt.subplots(3, 3, figsize=(12, 11))
    for k, (ax, p, fk) in enumerate(zip(axs.flat, P, fks)):
        ax.axhline(0, color=NAR, lw=2); ax.axvline(0, color=TXT, lw=1, ls=(0, (6, 4)))
        T = dibujar_brazo(ax, fk, lw=3)
        ax.plot(*T, marker='+', ms=16, mew=3, color=ROJO, zorder=5)
        ax.set_xlim(-170, 720); ax.set_ylim(-20, 600); ax.set_aspect('equal'); ax.axis('off')
        ax.set_title(f'Fila {k + 1}:  θ = 0°,  s_X = {p[1]},  s_Y = {p[2]}', fontsize=11, color=TXT)
    fig.suptitle('Cómo se ve cada pose (vista lateral). Las filas 10 y 11 son la pose 5 con la base a +45° y −45°.',
                 fontsize=12.5, color=TXT, x=0.02, ha='left')
    fig.text(0.02, 0.01, 's_X adelanta la garra; s_Y la sube. Si el brazo real no se ve así, detenerse y revisar antes de medir.',
             fontsize=10.5, color=GRIS)
    fig.tight_layout(rect=(0, 0.03, 1, 0.96)); fig.subplots_adjust(hspace=0.28); fig.savefig(os.path.join(AQUI, 'f6_las_11_poses.png'), dpi=110); plt.close(fig)


if __name__ == '__main__':
    foto_partes(); foto_botonera(); foto_tcp(); esquema_lateral(); vista_superior(); poses()
    print('\n'.join(sorted(f for f in os.listdir(AQUI) if f.startswith('f'))))
