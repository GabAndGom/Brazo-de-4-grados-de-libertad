/*
 * Genera web/busqueda/indice.js: el texto de los documentos publicados, para el buscador de la página.
 *
 *   node scripts/build-busqueda.js
 *
 * Recorre las mismas carpetas que build-catalog.js (sin las de desarrollo). De cada PDF guarda el texto de cada
 * página (con pdftotext, de poppler-utils); de los archivos de texto y de código, su contenido. Si pdftotext no
 * está instalado no sobrescribe el índice que ya exista: el índice queda en el repositorio y la página lo usa igual.
 * Sin dependencias de npm.
 */
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const ROOT = path.resolve(__dirname, '..');
const SALIDA = path.join(ROOT, 'web', 'busqueda', 'indice.js');
const CARPETAS = ['planta', 'documentos', 'programas', 'galeria', 'repositorio', 'equipo', 'versiones'];
const IGNORAR = new Set(['.git', 'node_modules', '.DS_Store', 'Thumbs.db', 'desktop.ini', '.gitignore', '.gitkeep']);
const NO_PUBLICAR = new Set(['desarrollo', 'lib']);
const TEXTO = new Set(['md', 'txt', 'py', 'js', 'm', 'awl', 'sql', 'json', 'html', 'tex', 'sh', 'bat', 'st', 'c', 'h', 'ino']);
const MAX_PAGINA = 3500;        // caracteres guardados por página (o por bloque de un archivo de texto)
const MAX_DOC = 160000;         // caracteres por documento
const MAX_TEXTO_BYTES = 400000; // archivos de texto más grandes no se indexan (datos generados)

function tienePdftotext() {
  try { execFileSync('pdftotext', ['-v'], { stdio: 'ignore' }); return true; } catch (e) { return false; }
}

function recorrer(dirRel, lista) {
  const abs = path.join(ROOT, dirRel);
  if (!fs.existsSync(abs)) return;
  for (const e of fs.readdirSync(abs, { withFileTypes: true })) {
    if (IGNORAR.has(e.name) || e.name.startsWith('~$')) continue;
    if (e.isDirectory() && NO_PUBLICAR.has(e.name)) continue;
    const rel = `${dirRel}/${e.name}`;
    if (e.isDirectory()) recorrer(rel, lista);
    else if (e.isFile()) lista.push(rel);
  }
}

const limpiar = t => t.replace(/\u0000/g, '').replace(/[ \t\r\f\v]+/g, ' ').replace(/\s*\n\s*/g, '\n').replace(/\n{2,}/g, '\n').trim();

function textoPdf(rel) {
  const salida = execFileSync('pdftotext', ['-enc', 'UTF-8', path.join(ROOT, rel), '-'],
    { maxBuffer: 64 * 1024 * 1024, stdio: ['ignore', 'pipe', 'ignore'] }).toString('utf8');
  return salida.split('\f').map(limpiar);
}

function textoPlano(rel) {
  const abs = path.join(ROOT, rel);
  if (fs.statSync(abs).size > MAX_TEXTO_BYTES) return null;
  const t = limpiar(fs.readFileSync(abs, 'utf8'));
  const bloques = [];
  for (let i = 0; i < t.length && i < MAX_DOC; i += MAX_PAGINA) bloques.push(t.slice(i, i + MAX_PAGINA));
  return bloques;
}

function main() {
  const conPdf = tienePdftotext();
  if (!conPdf && fs.existsSync(SALIDA)) {
    console.log('Búsqueda: pdftotext no está instalado; se conserva el índice existente.');
    return;
  }
  const lista = [];
  for (const c of CARPETAS) recorrer(c, lista);
  const docs = [];
  let caracteres = 0, errores = 0;
  for (const rel of lista.sort()) {
    const ext = rel.includes('.') ? rel.split('.').pop().toLowerCase() : '';
    let paginas = null;
    try {
      if (ext === 'pdf' && conPdf) paginas = textoPdf(rel);
      else if (TEXTO.has(ext)) paginas = textoPlano(rel);
    } catch (e) { errores++; }
    if (!paginas) continue;
    let total = 0;
    const p = paginas.map(x => {
      const recorte = x.slice(0, Math.max(0, Math.min(MAX_PAGINA, MAX_DOC - total)));
      total += recorte.length;
      return recorte;
    });
    while (p.length && !p[p.length - 1]) p.pop();
    if (!p.some(Boolean)) continue;
    caracteres += total;
    docs.push(ext === 'pdf' ? { r: rel, p } : { r: rel, t: 1, p });
  }
  fs.mkdirSync(path.dirname(SALIDA), { recursive: true });
  fs.writeFileSync(SALIDA, '// Generado por scripts/build-busqueda.js. No editar a mano.\n' +
    `window.INDICE_BUSQUEDA = ${JSON.stringify({ generado: new Date().toISOString(), docs })};\n`);
  console.log(`Búsqueda: ${docs.length} documentos, ${(caracteres / 1e6).toFixed(2)} millones de caracteres` +
    (errores ? `, ${errores} sin texto` : '') + (conPdf ? '' : ' (sin pdftotext: solo archivos de texto)') + '.');
}

main();
