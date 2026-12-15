#!/usr/bin/env python3
"""Arma la interfaz de la app (carpeta ui/) con lo justo del repositorio y, si se pide,
exporta la app autónoma a otra carpeta y a un .zip.

    python3 empaquetar.py                                  # actualiza ui/ desde el repo
    python3 empaquetar.py --destino ~/gemelo_brazo_app     # además copia la app allí (+ .zip)

La app exportada lleva también documentos/ (manuales) y plc/ (programas del PLC).

Copia: web/js/cinematica.js, web/js/conexion-plc.js, web/js/modelo3d.js, web/css/estilos.css,
planta/modelo-3d/brazo_xk-js1-1.glb, parametros.json y el script de la base (base_datos/). La sección "Modelo 3D" de index.html
se inserta en plantilla.html: así la ventana de la app y la página usan los mismos controles.
"""
import argparse
import hashlib
import os
import re
import shutil
import zipfile

APP = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(APP, '..', '..', '..'))
UI = os.path.join(APP, 'ui')

COPIAS = {
    'web/js/cinematica.js': 'ui/js/cinematica.js',
    'web/js/conexion-plc.js': 'ui/js/conexion-plc.js',
    'web/js/modelo3d.js': 'ui/js/modelo3d.js',
    'web/css/estilos.css': 'ui/css/estilos.css',
    'planta/modelo-3d/brazo_xk-js1-1.glb': 'ui/modelo/brazo_xk-js1-1.glb',
    'web/img/favicon.svg': 'ui/icono.svg',
    'planta/modelo-3d/cinematica/parametros.json': 'parametros.json',
    'documentos/database/scripts/brazo_4gdl.sql': 'base_datos/brazo_4gdl.sql',
}
# Se conservan al volver a exportar (y nunca se copian desde el repositorio)
DATOS_PLANTA = ['calibracion.json', 'registro_gemelo.log', 'usuarios.json', 'tls_certificado.pem', 'tls_clave.pem',
                'base_datos.json']
CARPETAS_PLANTA = ['telemetria']           # CSV de telemetría de esta PC: se conservan al volver a exportar
EXCLUIR = {'__pycache__', '_prueba_calibracion.json', 'perfil_ventana'} | set(DATOS_PLANTA) | set(CARPETAS_PLANTA)
# Documentos que acompañan a la app exportada (carpeta documentos/)
DOCUMENTOS = ['manual_linux.pdf', 'manual_windows.pdf', 'guia_completa_brazo.pdf', 'arquitectura_gemelo_digital.pdf']


def actualizar_ui():
    for origen, destino in COPIAS.items():
        d = os.path.join(APP, destino)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copy2(os.path.join(REPO, origen), d)
    with open(os.path.join(REPO, 'index.html'), encoding='utf-8') as f:
        html = f.read()
    # La sección va desde su comentario hasta el cierre de su <section> (las secciones no se anidan)
    m = re.search(r'    <!-- MODELO 3D -->\n(    <section id="modelo3d".*?\n    </section>)', html, re.S)
    if not m:
        raise SystemExit('no se encontró la sección Modelo 3D en index.html')
    seccion = m.group(1)
    # En la app no hay menú de la página: sin data-menu ni la subnavegación de la sección Planta
    seccion = re.sub(r' data-menu="[^"]*"', '', seccion)
    seccion = re.sub(r'\n\s*<nav class="subnav".*?</nav>', '', seccion, flags=re.S)
    seccion = seccion.replace('<h2>La planta · modelo 3D</h2>', '<h2>Modelo 3D</h2>') + '\n'
    # Los botones que abren documentos del repositorio no existen en la app
    seccion = re.sub(r'\s*<button class="enlace-boton" data-ver="[^"]*">[^<]*</button>', '', seccion)
    # En la app el modo por defecto es el brazo real
    seccion = seccion.replace('<option value="simulacion">Simulación</option>\n                  <option value="planta">',
                              '<option value="simulacion">Simulación (sin PLC)</option>\n                  <option value="planta" selected>')
    with open(os.path.join(APP, 'plantilla.html'), encoding='utf-8') as f:
        plantilla = f.read()
    # El modelo 3D se pide con una versión según su contenido (…glb?v=huella): la ventana de la app (WebKit)
    # guarda en caché el archivo y, si el enlace no cambia, puede seguir mostrando un modelo viejo.
    with open(os.path.join(UI, 'modelo', 'brazo_xk-js1-1.glb'), 'rb') as f:
        huella = hashlib.md5(f.read()).hexdigest()[:10]
    plantilla = plantilla.replace("'modelo/brazo_xk-js1-1.glb'", f"'modelo/brazo_xk-js1-1.glb?v={huella}'")
    with open(os.path.join(UI, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(plantilla.replace('{{MODELO3D}}', seccion))
    print('ui/ actualizada desde', REPO)


def exportar(destino):
    destino = os.path.abspath(os.path.expanduser(destino))
    guardados = {}
    for n in DATOS_PLANTA:
        p = os.path.join(destino, n)
        if os.path.exists(p):
            with open(p, 'rb') as f:
                guardados[n] = f.read()
    carpetas = os.path.join(os.path.dirname(destino), '.' + os.path.basename(destino) + '_datos')
    for n in CARPETAS_PLANTA:
        if os.path.isdir(os.path.join(destino, n)):
            shutil.copytree(os.path.join(destino, n), os.path.join(carpetas, n), dirs_exist_ok=True)
    if os.path.exists(destino):
        shutil.rmtree(destino)
    shutil.copytree(APP, destino, ignore=lambda d, nombres: [n for n in nombres if n in EXCLUIR])
    for n, contenido in guardados.items():
        with open(os.path.join(destino, n), 'wb') as f:
            f.write(contenido)
    if os.path.isdir(carpetas):
        shutil.copytree(carpetas, destino, dirs_exist_ok=True)
        shutil.rmtree(carpetas)
    docs = os.path.join(destino, 'documentos')
    os.makedirs(docs, exist_ok=True)
    for n in DOCUMENTOS:
        origen = os.path.join(APP, '..', 'manual', n)
        if os.path.exists(origen):
            shutil.copy2(origen, docs)
    # Programas del PLC (para cargarlos con Micro/WIN): el del gemelo, el que lleva el PI y el respaldo
    plc = os.path.join(APP, '..', 'plc')
    if os.path.isdir(plc):
        shutil.copytree(plc, os.path.join(destino, 'plc'), dirs_exist_ok=True)
    # El .zip lleva solo la app: nunca los datos de esta PC (usuarios, clave TLS, registro, telemetría)
    archivo = destino + '.zip'
    base = os.path.dirname(destino)
    with zipfile.ZipFile(archivo, 'w', zipfile.ZIP_DEFLATED) as z:
        for raiz, dirs, archivos in os.walk(destino):
            dirs[:] = [d for d in dirs if d not in EXCLUIR]
            for n in archivos:
                if n not in EXCLUIR:
                    ruta = os.path.join(raiz, n)
                    z.write(ruta, os.path.relpath(ruta, base))
    print('app exportada en', destino, 'y', archivo)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--destino', help='carpeta donde dejar la app autónoma (se reemplaza)')
    a = ap.parse_args()
    actualizar_ui()
    if a.destino:
        exportar(a.destino)
