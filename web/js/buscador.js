/* Buscador de documentos: busca en los títulos del catálogo y dentro del texto de los PDF, los informes y el código.
 *
 * - Se abre con el botón de la lupa de la cabecera, con la tecla «/» o desde el buscador de la sección Documentos.
 * - El índice de texto (web/busqueda/indice.js, generado por scripts/build-busqueda.js) se descarga recién al abrirlo.
 * - Cada resultado abre el archivo en el visor de la página; en los PDF, directamente en la página encontrada.
 */
(function () {
  'use strict';
  const C = window.CATALOGO;
  if (!C) return;
  const INDICE_URL = 'web/busqueda/indice.js';
  const MAX_RESULTADOS = 40;
  const $ = (s, r = document) => r.querySelector(s);
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
  // Normaliza carácter por carácter (minúsculas, sin tildes) para que las posiciones coincidan con el texto original
  const normChar = c => { const n = c.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase(); return n.length === 1 ? n : c.toLowerCase(); };
  const norm = t => Array.from(String(t || ''), normChar).join('');
  // Letras griegas: «rho» encuentra también ρ, «theta» θ, etc. Cada término es una lista de variantes
  const GRIEGAS = { alfa: 'α', alpha: 'α', beta: 'β', gamma: 'γ', delta: 'δ', theta: 'θ', tita: 'θ', mu: 'μ', pi: 'π', rho: 'ρ', ro: 'ρ',
    sigma: 'σ', tau: 'τ', phi: 'φ', fi: 'φ', psi: 'ψ', omega: 'ω', eta: 'η', kappa: 'κ', lambda: 'λ', zeta: 'ζ' };
  const variantes = p => (GRIEGAS[p] ? [p, GRIEGAS[p], p === 'phi' || p === 'fi' ? 'ϕ' : null].filter(Boolean) : [p]);
  const incluye = (t, v) => v.some(x => t.includes(x));

  const porRuta = new Map(C.archivos.filter(a => !a.oculto || /readme\.md$/i.test(a.ruta)).map(a => [a.ruta, a]));
  const TIPOS = {
    '': 'Todo',
    doc: 'Informes, guías y manuales',
    codigo: 'Programas y scripts',
    datos: 'Datos y resultados',
    imagen: 'Imágenes y planos'
  };
  function tipoDe(a, ext) {
    if (['informe', 'guia', 'manual', 'presentacion', 'normativa', 'datasheet', 'plantilla'].includes(a.categoria) || ext === 'pdf' || ext === 'md') return 'doc';
    if (['programa', 'basedatos'].includes(a.categoria) || ['py', 'js', 'awl', 'm', 'sql', 'mwp', 'sh', 'bat'].includes(ext)) return 'codigo';
    if (a.vista === 'imagen' || ['dwg', 'dxf', 'glb', 'stl', 'ipt', 'iam'].includes(ext)) return 'imagen';
    return 'datos';
  }

  // ------------------------------------------------------------------ interfaz
  const panel = document.createElement('div');
  panel.className = 'buscador';
  panel.id = 'buscador';
  panel.hidden = true;
  panel.innerHTML = `
    <div class="buscador-fondo" data-cerrar-busqueda></div>
    <div class="buscador-caja" role="dialog" aria-modal="true" aria-labelledby="buscador-titulo">
      <div class="buscador-cabecera">
        <h3 id="buscador-titulo">Buscar en los documentos</h3>
        <button class="boton-icono" type="button" data-cerrar-busqueda aria-label="Cerrar">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg>
        </button>
      </div>
      <div class="buscador-campo">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>
        <input type="search" id="buscador-q" autocomplete="off" spellcheck="false"
          placeholder="Palabras a buscar, por ejemplo: watchdog, trigger, jacobiano, PPI, LQR" aria-label="Palabras a buscar">
      </div>
      <div class="buscador-tipos" role="radiogroup" aria-label="Tipo de archivo">
        ${Object.entries(TIPOS).map(([k, t]) => `<button type="button" class="chip" role="radio" data-tipo="${k}" aria-checked="${k === '' ? 'true' : 'false'}">${t}</button>`).join('')}
      </div>
      <p class="buscador-estado" id="buscador-estado" role="status" aria-live="polite"></p>
      <ol class="buscador-resultados" id="buscador-resultados"></ol>
    </div>`;
  document.body.appendChild(panel);
  const campo = $('#buscador-q');
  const lista = $('#buscador-resultados');
  const estado = $('#buscador-estado');
  let tipo = '';
  let foco = null;

  // Botón de la cabecera
  const acciones = $('.barra-acciones');
  if (acciones && !$('#abrir-buscador')) {
    const b = document.createElement('button');
    b.className = 'boton-icono';
    b.id = 'abrir-buscador';
    b.type = 'button';
    b.title = 'Buscar en los documentos ( / )';
    b.setAttribute('aria-label', 'Buscar en los documentos');
    b.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>';
    acciones.prepend(b);
    b.addEventListener('click', () => abrir());
  }
  // En la sección Documentos: buscar también dentro del contenido
  const docs = $('#buscar-docs');
  if (docs) {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'boton boton-chico buscar-dentro';
    b.textContent = 'Buscar dentro de los documentos';
    docs.insertAdjacentElement('afterend', b);
    b.addEventListener('click', () => abrir(docs.value));
    docs.addEventListener('keydown', e => { if (e.key === 'Enter' && docs.value.trim()) abrir(docs.value); });
  }

  function abrir(texto) {
    foco = document.activeElement;
    panel.hidden = false;
    document.body.style.overflow = 'hidden';
    if (texto != null) campo.value = texto;
    campo.focus();
    campo.select();
    cargarIndice().then(buscar);
    buscar();
  }
  function cerrar() {
    panel.hidden = true;
    document.body.style.overflow = '';
    if (foco && foco.focus) foco.focus();
  }
  panel.addEventListener('click', e => {
    if (e.target.closest('[data-cerrar-busqueda]')) return cerrar();
    const t = e.target.closest('[data-tipo]');
    if (t) {
      tipo = t.dataset.tipo;
      panel.querySelectorAll('[data-tipo]').forEach(x => x.setAttribute('aria-checked', String(x === t)));
      buscar();
      return;
    }
    const r = e.target.closest('a[data-ruta]');
    if (r) {
      e.preventDefault();
      cerrar();
      location.hash = '#ver=' + encodeURIComponent(r.dataset.ruta) + (r.dataset.pagina ? '&p=' + r.dataset.pagina : '');
    }
  });
  document.addEventListener('keydown', e => {
    if (!panel.hidden && e.key === 'Escape') { e.preventDefault(); cerrar(); return; }
    const escribiendo = e.target.closest && e.target.closest('input, textarea, select, [contenteditable="true"]');
    if (panel.hidden && e.key === '/' && !escribiendo && !e.ctrlKey && !e.metaKey && !e.altKey) { e.preventDefault(); abrir(); }
    if (!panel.hidden && (e.key === 'ArrowDown' || e.key === 'ArrowUp')) {
      const enlaces = [...lista.querySelectorAll('a[data-ruta]')];
      if (!enlaces.length) return;
      const i = enlaces.indexOf(document.activeElement);
      const j = e.key === 'ArrowDown' ? Math.min(enlaces.length - 1, i + 1) : Math.max(-1, i - 1);
      e.preventDefault();
      (j < 0 ? campo : enlaces[j]).focus();
    }
  });
  let espera = null;
  campo.addEventListener('input', () => { clearTimeout(espera); espera = setTimeout(buscar, 140); });

  // ------------------------------------------------------------------ índice
  let docsTexto = null;       // [{ruta, a, paginas:[{t, n}], esTexto}]
  let cargando = null;
  function cargarIndice() {
    if (docsTexto) return Promise.resolve();
    if (cargando) return cargando;
    estado.textContent = 'Cargando el índice de texto…';
    cargando = new Promise(resolve => {
      const s = document.createElement('script');
      s.src = INDICE_URL;
      s.onload = () => {
        const ind = window.INDICE_BUSQUEDA || { docs: [] };
        docsTexto = ind.docs.filter(d => porRuta.has(d.r)).map(d => ({
          ruta: d.r, a: porRuta.get(d.r), esTexto: !!d.t,
          paginas: d.p.map(t => ({ t, n: norm(t) }))
        }));
        resolve();
      };
      s.onerror = () => { docsTexto = []; resolve(); };
      document.head.appendChild(s);
    });
    return cargando;
  }

  // ------------------------------------------------------------------ búsqueda
  function contar(texto, v) {
    let n = 0;
    for (const p of v) {
      let i = texto.indexOf(p);
      while (i !== -1 && n < 50) { n++; i = texto.indexOf(p, i + p.length); }
    }
    return n;
  }
  function fragmento(pag, terminos) {
    const i = Math.max(0, ...terminos[0].map(p => pag.n.indexOf(p)).filter(k => k >= 0).slice(0, 1), 0);
    const ini = Math.max(0, i - 90), fin = Math.min(pag.t.length, i + 150);
    let base = pag.t.slice(ini, fin), baseN = pag.n.slice(ini, fin);
    // marcas de los términos sobre el texto original (mismas posiciones que el normalizado)
    const marcas = [];
    for (const p of terminos.flat()) {
      let k = baseN.indexOf(p);
      while (k !== -1) { marcas.push([k, k + p.length]); k = baseN.indexOf(p, k + p.length); }
    }
    marcas.sort((a, b) => a[0] - b[0]);
    let html = '', pos = 0;
    for (const [a, b] of marcas) {
      if (a < pos) continue;
      html += esc(base.slice(pos, a)) + '<mark>' + esc(base.slice(a, b)) + '</mark>';
      pos = b;
    }
    html += esc(base.slice(pos));
    return (ini > 0 ? '… ' : '') + html.replace(/\n/g, ' ') + (fin < pag.t.length ? ' …' : '');
  }

  function buscar() {
    const q = campo.value.trim();
    const terminos = norm(q).split(/\s+/).filter(p => p.length >= 2).map(variantes);
    if (!terminos.length) {
      lista.innerHTML = '';
      estado.textContent = docsTexto
        ? `Escriba al menos dos letras. Se busca en ${porRuta.size} archivos y dentro del texto de ${docsTexto.length} documentos.`
        : 'Escriba al menos dos letras.';
      return;
    }
    const resultados = [];
    const vistos = new Set();
    const evaluar = (a, d) => {
      const ext = a.ext || '';
      if (tipo && tipoDe(a, ext) !== tipo) return;
      const meta = norm([a.titulo, a.descripcion, a.nombre, a.ruta, C.categorias[a.categoria]].join(' '));
      let puntaje = 0;
      const paginas = [];
      for (const p of terminos) {
        const enMeta = incluye(meta, p);
        const enTitulo = incluye(norm(a.titulo), p);
        let enTexto = 0;
        if (d) for (const pg of d.paginas) enTexto += contar(pg.n, p);
        if (!enMeta && !enTexto) return;
        puntaje += (enTitulo ? 12 : 0) + (enMeta ? 4 : 0) + Math.min(enTexto, 25);
      }
      if (d) {
        d.paginas.forEach((pg, i) => {
          const todos = terminos.every(p => incluye(pg.n, p));
          const alguno = todos || terminos.some(p => incluye(pg.n, p));
          if (alguno) paginas.push({ i, todos, peso: terminos.reduce((s, p) => s + contar(pg.n, p), 0) });
        });
        paginas.sort((x, y) => (y.todos - x.todos) || (y.peso - x.peso) || (x.i - y.i));
      }
      if (/^(informe|manual)/.test(a.nombre) || a.categoria === 'informe') puntaje += 3;
      resultados.push({ a, d, puntaje, paginas: paginas.slice(0, 3), total: paginas.length });
    };
    for (const d of docsTexto || []) { vistos.add(d.ruta); evaluar(d.a, d); }
    for (const a of porRuta.values()) if (!vistos.has(a.ruta)) evaluar(a, null);
    resultados.sort((x, y) => y.puntaje - x.puntaje);

    const mostrados = resultados.slice(0, MAX_RESULTADOS);
    estado.textContent = resultados.length
      ? `${resultados.length} ${resultados.length === 1 ? 'archivo' : 'archivos'}${resultados.length > MAX_RESULTADOS ? `; se muestran los ${MAX_RESULTADOS} más relevantes` : ''}.` +
        (docsTexto ? '' : ' Cargando el texto de los documentos…')
      : 'No se encontró nada con esas palabras.';
    lista.innerHTML = mostrados.map(({ a, d, paginas, total }) => {
      const esPdf = a.ext === 'pdf';
      const hits = paginas.map(p => {
        const etiqueta = esPdf ? `p. ${p.i + 1}` : (d && d.paginas.length > 1 ? `parte ${p.i + 1}` : '');
        return `<li><a href="#ver=${esc(encodeURIComponent(a.ruta))}" data-ruta="${esc(a.ruta)}"${esPdf ? ` data-pagina="${p.i + 1}"` : ''}>
          ${etiqueta ? `<span class="buscador-pagina">${etiqueta}</span>` : ''}<span class="buscador-fragmento">${fragmento(d.paginas[p.i], terminos)}</span></a></li>`;
      }).join('');
      const mas = total > paginas.length ? `<li class="buscador-mas">y ${total - paginas.length} ${esPdf ? 'páginas' : 'partes'} más</li>` : '';
      return `<li class="buscador-item">
        <a class="buscador-doc" href="#ver=${esc(encodeURIComponent(a.ruta))}" data-ruta="${esc(a.ruta)}">
          <span class="ext ${esc(a.ext)}">${esc(a.ext || '?')}</span>
          <span class="buscador-titulo"><strong>${esc(a.titulo)}</strong><small>${esc(a.ruta)}</small></span>
        </a>
        ${hits || mas ? `<ul class="buscador-hits">${hits}${mas}</ul>` : ''}
      </li>`;
    }).join('');
  }
})();
