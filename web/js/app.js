/* Brazo 4 GDL - lógica del sitio. Los datos vienen de web/data/catalogo.js */
(function () {
  'use strict';

  const C = window.CATALOGO;
  const $ = (sel, raiz = document) => raiz.querySelector(sel);

  if (!C) {
    $('#app').innerHTML = '<div class="vacio" style="margin-top:40px">No se encontró <span class="codigo-inline">web/data/catalogo.js</span>. ' +
      'Ejecute <span class="codigo-inline">node scripts/build-catalog.js</span> en la carpeta del repositorio.</div>';
    return;
  }

  // ---------------------------------------------------------------- utilidades
  const LIBS = {
    marked: 'https://cdn.jsdelivr.net/npm/marked@12.0.2/marked.min.js',
    purify: 'https://cdnjs.cloudflare.com/ajax/libs/dompurify/3.1.6/purify.min.js',
    katex: 'https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.js',
    katexCss: 'https://cdn.jsdelivr.net/npm/katex@0.16.9/dist/katex.min.css'
  };
  const cargados = {};
  function cargar(src) {
    if (!cargados[src]) {
      cargados[src] = new Promise((ok, mal) => {
        const s = document.createElement('script');
        s.src = src; s.onload = ok; s.onerror = () => mal(new Error('No se pudo cargar ' + src));
        document.head.appendChild(s);
      });
    }
    return cargados[src];
  }

  function cargarCss(href) {
    if (!document.querySelector(`link[href="${href}"]`)) {
      const l = document.createElement('link');
      l.rel = 'stylesheet'; l.href = href;
      document.head.appendChild(l);
    }
  }

  // Ecuaciones $$...$$ (bloque) y $...$ (en línea) con KaTeX. Se apartan antes de
  // pasar el texto por marked para que no altere los _ y \ de LaTeX.
  async function markdownAHtml(texto, base) {
    const formulas = [];
    const conMate = /\$/.test(texto);
    if (conMate) {
      texto = texto
        .replace(/\$\$([\s\S]+?)\$\$/g, (m, f) => `\n\nKATEXFORMULA${formulas.push({ f, bloque: true }) - 1}FIN\n\n`)
        .replace(/(^|[^\\$])\$([^$\n]+?)\$/g, (m, pre, f) => `${pre}KATEXFORMULA${formulas.push({ f, bloque: false }) - 1}FIN`);
    }
    const libs = [cargar(LIBS.marked), cargar(LIBS.purify)];
    if (formulas.length) { libs.push(cargar(LIBS.katex)); cargarCss(LIBS.katexCss); }
    await Promise.all(libs);
    let html = window.DOMPurify.sanitize(window.marked.parse(texto));
    if (formulas.length) {
      html = html.replace(/(<p>)?KATEXFORMULA(\d+)FIN(<\/p>)?/g, (m, a, i, b) => {
        const { f, bloque } = formulas[Number(i)];
        const r = window.katex.renderToString(f, { displayMode: bloque, throwOnError: false, output: 'html' });
        return bloque ? `<div class="formula">${r}</div>` : (a || '') + r + (b || '');
      });
    }
    const div = document.createElement('div');
    div.innerHTML = html;
    // Rutas relativas de imágenes y enlaces dentro del README
    div.querySelectorAll('img[src], a[href]').forEach(el => {
      const attr = el.tagName === 'IMG' ? 'src' : 'href';
      const v = el.getAttribute(attr);
      if (v && !/^([a-z]+:|#|\/)/i.test(v)) el.setAttribute(attr, (base ? base + '/' : '') + v);
      if (el.tagName === 'A' && /^https?:/.test(el.getAttribute('href'))) { el.target = '_blank'; el.rel = 'noopener'; }
    });
    return div.innerHTML;
  }

  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const norm = s => String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
  const urlDe = ruta => ruta.split('/').map(encodeURIComponent).join('/');
  const urlArchivo = a => a.github || urlDe(a.ruta);
  const carpetaDe = ruta => ruta.includes('/') ? ruta.slice(0, ruta.lastIndexOf('/')) : '';
  const nombreCarpeta = n => C.carpetas[n] || n.replace(/[_-]+/g, ' ').replace(/^./, c => c.toUpperCase());

  function tamano(b) {
    if (b < 1024) return b + ' B';
    if (b < 1048576) return Math.round(b / 1024) + ' KB';
    return (b / 1048576).toFixed(1) + ' MB';
  }

  const etiquetaSem = id => {
    if (id === 'global') return 'General';
    const s = C.semestres.find(x => x.id === id);
    return s ? s.etiqueta : id;
  };
  const subsistema = id => C.subsistemas.find(s => s.id === id);

  const ICONO = {
    carpeta: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M3 6a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/></svg>',
    archivo: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="M14 3H6a1 1 0 0 0-1 1v16a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V8z"/><path d="M14 3v5h5"/></svg>'
  };

  // Programa con el que se abre cada formato que la página no puede mostrar
  const PROGRAMA_PARA = {
    dwg: 'AutoCAD o DWG TrueView', dxf: 'AutoCAD o LibreCAD',
    mwp: 'STEP 7-Micro/WIN', mwl: 'STEP 7-Micro/WIN',
    pptx: 'PowerPoint o LibreOffice Impress', ppt: 'PowerPoint o LibreOffice Impress',
    docx: 'Word o LibreOffice Writer', doc: 'Word o LibreOffice Writer',
    xlsx: 'Excel o LibreOffice Calc', xls: 'Excel o LibreOffice Calc',
    slx: 'MATLAB / Simulink', mlx: 'MATLAB'
  };

  const visibles = C.archivos.filter(a => !a.oculto);
  const CAT_NO_DOC = new Set(['programa', 'basedatos', 'imagen', 'video']);
  const todosDocumentos = visibles.filter(a => !CAT_NO_DOC.has(a.categoria));
  // «Documentos» muestra el semestre en curso y los generales de la planta; los anteriores van en «Repositorio»
  const documentos = todosDocumentos.filter(a => a.semestre === C.actual || a.semestre === 'global');
  const programas = visibles.filter(a => a.categoria === 'programa' || a.categoria === 'basedatos');
  const imagenes = visibles.filter(a => a.categoria === 'imagen' || a.categoria === 'video');

  const ordenSem = id => id === 'global' ? '0' : id;
  function ordenar(lista) {
    return lista.slice().sort((a, b) =>
      (a.orden ?? 999) - (b.orden ?? 999) ||
      ordenSem(b.semestre).localeCompare(ordenSem(a.semestre)) ||
      a.titulo.localeCompare(b.titulo, 'es', { numeric: true }));
  }

  function coincide(a, q) {
    if (!q) return true;
    const texto = norm([a.titulo, a.descripcion, a.nombre, a.ruta, C.categorias[a.categoria], a.lenguaje].join(' '));
    return norm(q).split(/\s+/).every(p => texto.includes(p));
  }

  // ---------------------------------------------------------------- cifras
  function renderCifras() {
    const datos = [
      [C.semestres.length, 'Semestres'],
      [visibles.length, 'Archivos'],
      [programas.length, 'Programas'],
      [visibles.filter(a => a.categoria === 'datasheet' || a.categoria === 'manual').length, 'Datasheets y manuales']
    ];
    $('#cifras').innerHTML = datos.map(([n, t]) => `<div class="cifra"><strong>${n}</strong><span>${t}</span></div>`).join('');
  }

  // ---------------------------------------------------------------- planta
  function renderHardware() {
    const fotos = ordenar(visibles.filter(a => a.ruta.startsWith('galeria/') && a.categoria === 'imagen'));
    $('#planta').hidden = !fotos.length;
    $('#hardware').innerHTML = fotos.map((a, i) => `
      <button class="hardware" data-ver="${esc(a.ruta)}">
        <div class="hardware-img"><img src="${esc(urlArchivo(a))}" alt="${esc(a.titulo)}" loading="lazy"></div>
        <div class="hardware-texto">
          <span>${String(i + 1).padStart(2, '0')}</span>
          <h3>${esc(a.titulo)}</h3>
          ${a.descripcion ? `<p>${esc(a.descripcion)}</p>` : ''}
        </div>
      </button>`).join('');
  }

  // ---------------------------------------------------------------- subsistemas
  function renderSubsistemas() {
    $('#subsistemas').innerHTML = C.subsistemas.map(s => {
      const n = visibles.filter(a => a.subsistemas.includes(s.id)).length;
      const activa = filtros.subsistema === String(s.id) ? ' activa' : '';
      return `<button class="tarjeta${activa}" data-subsistema="${s.id}">
        <span class="tarjeta-num">${s.id}</span>
        <h3>${esc(s.nombre)}</h3>
        <p>${esc(s.detalle)}</p>
        <span class="conteo">${n} archivo${n === 1 ? '' : 's'}</span>
      </button>`;
    }).join('');
  }

  // ---------------------------------------------------------------- semestres
  const pasados = C.semestres.filter(s => s.id !== C.actual);
  let semestrePasado = pasados.length ? pasados[0].id : '';

  function renderSemestres() {
    $('#semestres').innerHTML = pasados.length ? pasados.map(s => `
      <div class="semestre">
        <div class="semestre-id">${esc(s.etiqueta)}</div>
        <p>${esc(s.resumen || 'Sin resumen. Agréguelo en config/semestres.json.')}</p>
        <div class="semestre-acciones">
          <span>${s.archivos} archivos</span>
          <button class="boton boton-chico${s.id === semestrePasado ? ' boton-primario' : ''}" data-ver-semestre="${esc(s.id)}">Documentos</button>
          <button class="boton boton-chico" data-ir-carpeta="${esc(s.carpeta || 'repositorio/' + s.id)}">Carpeta</button>
        </div>
      </div>`).join('') : '<div class="vacio">Todavía no hay semestres anteriores.</div>';
  }

  function renderPasados() {
    if (!semestrePasado) { $('#docs-pasados').innerHTML = ''; return; }
    const lista = visibles.filter(a => a.semestre === semestrePasado && a.categoria !== 'imagen' && a.categoria !== 'video');
    const grupos = Object.keys(C.categorias).map(k => [k, ordenar(lista.filter(a => a.categoria === k))]).filter(([, l]) => l.length);
    $('#docs-pasados').innerHTML = `<h3 class="subtitulo">Documentos de ${esc(etiquetaSem(semestrePasado))}</h3>` + (grupos.length ? grupos.map(([k, l]) => `
      <div class="grupo">
        <div class="grupo-titulo">${esc(C.categorias[k])} <span>${l.length}</span></div>
        <div class="archivos">${l.map(tarjetaArchivo).join('')}</div>
      </div>`).join('') : '<div class="vacio">Ese semestre no tiene documentos publicados.</div>');
  }

  function verSemestre(id) {
    if (id === C.actual) { filtrarDocumentos({ semestre: id }); return; }
    semestrePasado = semestrePasado === id ? '' : id;
    renderSemestres(); renderPasados();
    $('#explorador').scrollIntoView();
  }

  // ---------------------------------------------------------------- tarjetas de archivo
  function tarjetaArchivo(a) {
    const subs = a.subsistemas.map(id => subsistema(id)).filter(Boolean).map(s => s.nombre);
    const verBtn = a.vista
      ? `<button class="boton boton-chico boton-primario" data-ver="${esc(a.ruta)}">Ver</button>`
      : `<button class="boton boton-chico" data-ver="${esc(a.ruta)}">Detalles</button>`;
    return `<div class="archivo">
      <div class="ext ${esc(a.ext)}">${esc(a.ext || '?')}</div>
      <div class="archivo-info">
        <h4>${esc(a.titulo)}</h4>
        ${a.descripcion ? `<p>${esc(a.descripcion)}</p>` : ''}
        <div class="meta">
          <span class="sem">${esc(etiquetaSem(a.semestre))}</span>
          ${a.lenguaje ? `<span>${esc(a.lenguaje)}</span>` : ''}
          <span>${tamano(a.tam)}</span>
          ${subs.length && subs.length < C.subsistemas.length - 1 ? `<span>${esc(subs.join(' · '))}</span>` : ''}
        </div>
      </div>
      <div class="archivo-acciones">
        ${verBtn}
        <a class="boton boton-chico" href="${esc(urlArchivo(a))}" download="${esc(a.nombre)}">Descargar</a>
      </div>
    </div>`;
  }

  // ---------------------------------------------------------------- documentos
  const filtros = { q: '', semestre: '', categoria: '', subsistema: '' };

  function llenarSelect(sel, opciones, todas) {
    sel.innerHTML = `<option value="">${todas}</option>` +
      opciones.map(([v, t]) => `<option value="${esc(v)}">${esc(t)}</option>`).join('');
  }

  function prepararFiltrosDocs() {
    const sems = [...new Set(documentos.map(a => a.semestre))].sort((a, b) => ordenSem(b).localeCompare(ordenSem(a)));
    llenarSelect($('#filtro-semestre'), sems.map(s => [s, s === 'global' ? 'General (planta)' : etiquetaSem(s)]), `${etiquetaSem(C.actual)} y generales`);
    $('#titulo-documentos').textContent = `Documentos · ${etiquetaSem(C.actual)}`;
    filtros.semestre = C.actual;
    sincronizarSelects();
    const cats = Object.keys(C.categorias).filter(k => documentos.some(a => a.categoria === k));
    llenarSelect($('#filtro-categoria'), cats.map(k => [k, C.categorias[k]]), 'Todas las categorías');
    llenarSelect($('#filtro-subsistema'), C.subsistemas.map(s => [String(s.id), s.nombre]), 'Todos los subsistemas');

    $('#buscar-docs').addEventListener('input', e => { filtros.q = e.target.value; renderDocumentos(); });
    [['#filtro-semestre', 'semestre'], ['#filtro-categoria', 'categoria'], ['#filtro-subsistema', 'subsistema']].forEach(([sel, k]) =>
      $(sel).addEventListener('change', e => { filtros[k] = e.target.value; renderDocumentos(); renderSubsistemas(); }));
  }

  function sincronizarSelects() {
    $('#buscar-docs').value = filtros.q;
    $('#filtro-semestre').value = filtros.semestre;
    $('#filtro-categoria').value = filtros.categoria;
    $('#filtro-subsistema').value = filtros.subsistema;
  }

  // Listas largas: se muestran las primeras y un botón para ver el resto (la página no crece sin fin)
  const LIMITE_LISTA = 6;
  const listasAbiertas = new Set();
  function listaLimitada(clave, items, todo) {
    const ver = todo || listasAbiertas.has(clave) ? items : items.slice(0, LIMITE_LISTA);
    const resto = items.length - ver.length;
    return `<div class="archivos">${ver.map(tarjetaArchivo).join('')}</div>` + (resto > 0
      ? `<button type="button" class="boton mas" data-mas="${esc(clave)}">Ver ${resto === 1 ? 'el que falta' : `los ${resto} restantes`}</button>` : '');
  }

  function renderDocumentos() {
    const lista = documentos.filter(a =>
      (!filtros.semestre || a.semestre === filtros.semestre) &&
      (!filtros.categoria || a.categoria === filtros.categoria) &&
      (!filtros.subsistema || a.subsistemas.includes(Number(filtros.subsistema))) &&
      coincide(a, filtros.q));

    const chips = [];
    if (filtros.semestre) chips.push(['semestre', filtros.semestre === 'global' ? 'General (planta)' : etiquetaSem(filtros.semestre)]);
    if (filtros.categoria) chips.push(['categoria', C.categorias[filtros.categoria]]);
    if (filtros.subsistema) chips.push(['subsistema', subsistema(Number(filtros.subsistema)).nombre]);
    if (filtros.q) chips.push(['q', `“${filtros.q}”`]);
    $('#filtros-activos').innerHTML = chips.map(([k, t]) => `<button class="chip" data-quitar="${k}">${esc(t)} ✕</button>`).join('') +
      (chips.length > 1 ? '<button class="chip" data-quitar="todo">Quitar filtros</button>' : '');

    if (!lista.length) {
      $('#lista-documentos').innerHTML = '<div class="vacio">No hay documentos con esos filtros.</div>';
      return;
    }
    const grupos = Object.keys(C.categorias)
      .map(k => [k, ordenar(lista.filter(a => a.categoria === k))])
      .filter(([, l]) => l.length);
    $('#lista-documentos').innerHTML = grupos.map(([k, l]) => `
      <div class="grupo">
        <div class="grupo-titulo">${esc(C.categorias[k])} <span>${l.length}</span></div>
        ${listaLimitada('doc-' + k, l, !!filtros.q || grupos.length === 1)}
      </div>`).join('');
  }

  function filtrarDocumentos(cambios) {
    Object.assign(filtros, { q: '', semestre: '', categoria: '', subsistema: '' }, cambios);
    sincronizarSelects();
    renderDocumentos();
    renderSubsistemas();
    $('#documentos').scrollIntoView();
  }

  // ---------------------------------------------------------------- programas
  const filtrosProg = { q: '', lenguaje: '' };

  function prepararProgramas() {
    const lenguajes = [...new Set(programas.map(a => a.lenguaje))].sort();
    llenarSelect($('#filtro-lenguaje'), lenguajes.map(l => [l, l]), 'Todos los lenguajes');
    $('#buscar-prog').addEventListener('input', e => { filtrosProg.q = e.target.value; renderProgramas(); });
    $('#filtro-lenguaje').addEventListener('change', e => { filtrosProg.lenguaje = e.target.value; renderProgramas(); });
  }

  function renderProgramas() {
    const lista = ordenar(programas.filter(a =>
      (!filtrosProg.lenguaje || a.lenguaje === filtrosProg.lenguaje) && coincide(a, filtrosProg.q)));
    $('#lista-programas').innerHTML = lista.length
      ? listaLimitada('prog', lista, !!filtrosProg.q)
      : `<div class="vacio">${programas.length ? 'No hay programas con esos filtros.' :
        'Todavía no hay programas. Súbalos a <span class="codigo-inline">programas/</span>.'}</div>`;
  }

  // ---------------------------------------------------------------- galería
  let pestanaGaleria = 'todo';

  function idYoutube(url) {
    const m = /(?:youtu\.be\/|v=|embed\/|shorts\/)([\w-]{11})/.exec(url);
    return m ? m[1] : null;
  }

  function renderGaleria() {
    const carpetas = [...new Set(imagenes.map(a => carpetaDe(a.ruta).split('/').pop()))];
    const pestanas = [['todo', 'Todo']].concat(carpetas.map(c => [c, nombreCarpeta(c)]));
    if (C.videos.length) pestanas.push(['videos', 'Videos']);
    $('#pestanas-galeria').innerHTML = pestanas.map(([k, t]) =>
      `<button class="pestana" role="tab" aria-selected="${k === pestanaGaleria}" data-pestana="${esc(k)}">${esc(t)}</button>`).join('');

    const fotos = pestanaGaleria === 'videos' ? [] : imagenes.filter(a =>
      pestanaGaleria === 'todo' || carpetaDe(a.ruta).split('/').pop() === pestanaGaleria);
    const videos = pestanaGaleria === 'todo' || pestanaGaleria === 'videos' ? C.videos : [];

    const html = ordenar(fotos).map(a => `
      <button class="foto" data-ver="${esc(a.ruta)}">
        <div class="foto-img${a.categoria === 'video' ? ' video' : ''}">
          ${a.categoria === 'video' ? '▶' : `<img src="${esc(urlArchivo(a))}" alt="${esc(a.titulo)}" loading="lazy">`}
        </div>
        <div class="pie-foto">${esc(a.titulo)}<small>${esc(etiquetaSem(a.semestre))}</small></div>
      </button>`).concat(videos.map((v, i) => {
        const id = idYoutube(v.url);
        return `<button class="foto" data-video="${i}">
          <div class="foto-img video">${id ? `<img src="https://i.ytimg.com/vi/${id}/hqdefault.jpg" alt="" loading="lazy">` : '▶'}</div>
          <div class="pie-foto">${esc(v.titulo)}<small>${esc(etiquetaSem(v.semestre))} · YouTube</small></div>
        </button>`;
      })).join('');
    $('#lista-galeria').innerHTML = html || '<div class="vacio">No hay imágenes todavía.</div>';
  }

  // ---------------------------------------------------------------- explorador
  let carpetaActual = '';

  function contenidoDe(dir) {
    const prefijo = dir ? dir + '/' : '';
    const carpetas = new Map();
    const archivos = [];
    for (const a of C.archivos) {
      if (!a.ruta.startsWith(prefijo)) continue;
      const resto = a.ruta.slice(prefijo.length);
      if (resto.includes('/')) {
        const c = resto.split('/')[0];
        carpetas.set(c, (carpetas.get(c) || 0) + 1);
      } else archivos.push(a);
    }
    return { carpetas, archivos };
  }

  async function renderExplorador() {
    const partes = carpetaActual ? carpetaActual.split('/') : [];
    $('#ruta-explorador').innerHTML = '<button data-ir-carpeta="">raíz</button>' + partes.map((p, i) =>
      `<span>/</span><button data-ir-carpeta="${esc(partes.slice(0, i + 1).join('/'))}">${esc(p)}</button>`).join('');

    const { carpetas, archivos } = contenidoDe(carpetaActual);
    const prefijo = carpetaActual ? carpetaActual + '/' : '';
    const filas = [];
    if (carpetaActual) {
      filas.push(`<li class="carpeta"><button data-ir-carpeta="${esc(carpetaDe(carpetaActual))}">${ICONO.carpeta}<span>..</span><small></small></button></li>`);
    }
    // En la raíz, las carpetas van en el orden del menú de la página
    const ORDEN_RAIZ = ['planta', 'documentos', 'programas', 'galeria', 'repositorio', 'equipo', 'versiones'];
    const posRaiz = c => { const i = ORDEN_RAIZ.indexOf(c); return carpetaActual || i < 0 ? 99 : i; };
    [...carpetas.keys()].sort((x, y) => posRaiz(x) - posRaiz(y) || x.localeCompare(y)).forEach(c => {
      const etiqueta = C.carpetas[c] ? ` <small>· ${esc(C.carpetas[c])}</small>` : '';
      filas.push(`<li class="carpeta"><button data-ir-carpeta="${esc(prefijo + c)}">${ICONO.carpeta}<span>${esc(c)}${etiqueta}</span><small>${carpetas.get(c)}</small></button></li>`);
    });
    archivos.sort((a, b) => a.nombre.localeCompare(b.nombre, 'es', { numeric: true })).forEach(a => {
      filas.push(`<li><button data-ver="${esc(a.ruta)}">${ICONO.archivo}<span>${esc(a.nombre)}</span><small>${tamano(a.tam)}</small></button></li>`);
    });
    $('#arbol').innerHTML = filas.join('') || '<li class="vacio">Carpeta vacía</li>';

    // README de la carpeta (en la raíz, el README.md del repositorio)
    const leeme = $('#leeme');
    const rutaLeeme = carpetaActual ? (archivos.find(a => a.nombre.toLowerCase() === 'readme.md') || {}).ruta : 'README.md';
    leeme.hidden = true;
    if (!rutaLeeme) return;
    const pedida = carpetaActual;
    try {
      const r = await fetch(urlDe(rutaLeeme));
      if (!r.ok) return;
      const html = await markdownAHtml(await r.text(), carpetaDe(rutaLeeme));
      if (pedida !== carpetaActual) return;
      leeme.innerHTML = `<div class="markdown">${html}</div>`;
      leeme.hidden = false;
      // Un README largo se muestra recortado; el botón lo despliega entero
      leeme.classList.toggle('corto', leeme.scrollHeight > 700);
      if (leeme.classList.contains('corto')) {
        leeme.insertAdjacentHTML('beforeend', '<button type="button" class="boton mas" data-leer-todo>Leer todo el README</button>');
      }
    } catch (e) { /* sin README */ }
  }

  function irACarpeta(dir, desplazar) {
    carpetaActual = dir;
    renderExplorador();
    if (desplazar) $('#explorador').scrollIntoView();
  }

  // ---------------------------------------------------------------- laboratorios (avance progresivo)
  const LABS = C.laboratorios || [];
  const PESO = { cumplido: 1, parcial: 0.5, pendiente: 0 };
  const avanceLab = l => l.entregables.length
    ? Math.round(100 * l.entregables.reduce((s, e) => s + (PESO[e.estado] ?? 0), 0) / l.entregables.length) : 0;
  const claseEstado = s => ({ entregado: 'ok', 'en curso': 'curso', avance: 'avance' }[s] || 'avance');
  const ICONO_ENT = { cumplido: '✔', parcial: '◐', pendiente: '○' };
  let labActual = 0, figActual = 0;

  // Una evidencia es un archivo (se abre en el visor) o una carpeta (se abre en el explorador)
  const botonRuta = (ruta, texto, primario) => ruta.endsWith('/')
    ? `<button class="boton boton-chico" data-ir-carpeta="${esc(ruta.replace(/\/$/, ''))}">${esc(texto)} ↗</button>`
    : `<button class="boton boton-chico${primario ? ' boton-primario' : ''}" data-ver="${esc(ruta)}">${esc(texto)}</button>`;

  function anillo(pct, tam = 44) {
    const r = tam / 2 - 4, c = 2 * Math.PI * r;
    return `<svg class="anillo" viewBox="0 0 ${tam} ${tam}" width="${tam}" height="${tam}" aria-hidden="true">
      <circle cx="${tam / 2}" cy="${tam / 2}" r="${r}" class="anillo-fondo"/>
      <circle cx="${tam / 2}" cy="${tam / 2}" r="${r}" class="anillo-valor" stroke-dasharray="${(c * pct / 100).toFixed(1)} ${c.toFixed(1)}"
        transform="rotate(-90 ${tam / 2} ${tam / 2})"/></svg>`;
  }

  function renderAvanceGeneral() {
    if (!LABS.length) { $('#laboratorios').hidden = true; $('#avance-inicio').hidden = true; return; }
    const total = Math.round(LABS.reduce((s, l) => s + avanceLab(l), 0) / LABS.length);
    const ent = LABS.flatMap(l => l.entregables);
    const n = k => ent.filter(e => e.estado === k).length;
    const fases = [...new Set(LABS.map(l => l.fase))];
    $('#lab-progreso').innerHTML = `
      <div class="lab-total">
        <div><strong>${total} %</strong><span>de los entregables de las 8 guías</span></div>
        <div class="barra-avance" role="progressbar" aria-valuenow="${total}" aria-valuemin="0" aria-valuemax="100">
          ${fases.map(f => { const ls = LABS.filter(l => l.fase === f);
            return `<div class="barra-fase" style="flex:${ls.length}"><span>${esc(f)}</span><div class="barra-pista">${ls.map(l =>
              `<i class="${claseEstado(l.estado)}" style="--pct:${avanceLab(l)}%"></i>`).join('')}</div></div>`; }).join('')}
        </div>
        <ul class="lab-leyenda">
          <li><b class="cumplido">${ICONO_ENT.cumplido}</b> ${n('cumplido')} cumplidos</li>
          <li><b class="parcial">${ICONO_ENT.parcial}</b> ${n('parcial')} parciales</li>
          <li><b class="pendiente">${ICONO_ENT.pendiente}</b> ${n('pendiente')} pendientes</li>
        </ul>
      </div>`;
    // Resumen en Inicio: un chip por laboratorio que lleva a su detalle
    $('#avance-inicio').innerHTML = `<h3 class="subtitulo">Avance de II-2026</h3><div class="chips-labs">${LABS.map((l, i) => `
      <button class="chip-lab ${claseEstado(l.estado)}" data-lab="${i}" title="${esc(l.titulo)}">
        ${anillo(avanceLab(l), 38)}<span><b>Lab ${l.n}</b><small>${esc(l.estado)}</small></span>
      </button>`).join('')}</div>`;
  }

  function renderLineaLabs() {
    $('#lab-linea').innerHTML = LABS.map((l, i) => `
      <li><button class="lab-nodo ${claseEstado(l.estado)}${i === labActual ? ' activo' : ''}" data-lab="${i}" role="tab"
          aria-selected="${i === labActual}" aria-controls="lab-detalle">
        <span class="lab-anillo">${anillo(avanceLab(l))}<b>${l.n}</b></span>
        <span class="lab-nodo-texto"><small>${esc(l.fase)}</small>${esc(l.titulo)}</span>
        <span class="lab-pct">${avanceLab(l)} %</span>
      </button></li>`).join('');
  }

  function renderDetalleLab() {
    const l = LABS[labActual];
    if (!l) return;
    const figs = l.figuras;
    if (figActual >= figs.length) figActual = 0;
    const fig = figs[figActual];
    const urlFig = r => { const a = C.archivos.find(x => x.ruta === r); return a ? urlArchivo(a) : urlDe(r); };
    $('#lab-detalle').innerHTML = `
      <div class="lab-cabecera">
        <div>
          <span class="etiqueta">Laboratorio ${l.n} · ${esc(l.fase)}</span>
          <h3>${esc(l.titulo)}</h3>
          <p>${esc(l.resumen || '')}</p>
        </div>
        <div class="lab-cabecera-acciones">
          <span class="estado ${claseEstado(l.estado)}">${esc(l.estado)}</span>
          <div class="lab-flechas">
            <button class="boton-icono" data-lab="${(labActual + LABS.length - 1) % LABS.length}" aria-label="Laboratorio anterior">‹</button>
            <button class="boton-icono" data-lab="${(labActual + 1) % LABS.length}" aria-label="Laboratorio siguiente">›</button>
          </div>
        </div>
      </div>

      <div class="lab-resultados">${l.resultados.map(r => `
        <div class="resultado${r.alerta ? ' alerta' : ''}">
          <strong>${esc(r.valor)}</strong>
          <p>${esc(r.texto)}</p>
          ${r.nota ? `<small>${esc(r.nota)}</small>` : ''}
        </div>`).join('')}
      </div>

      <div class="lab-cuerpo">
        <div class="lab-figuras">${fig ? `
          <button class="lab-figura" data-ver="${esc(fig.ruta)}" aria-label="Ampliar: ${esc(fig.titulo)}">
            <img src="${esc(urlFig(fig.ruta))}" alt="${esc(fig.titulo)}" loading="lazy">
          </button>
          <div class="lab-figura-pie"><span>${esc(fig.titulo)}</span>${figs.length > 1 ? `<span class="mono">${figActual + 1} / ${figs.length}</span>` : ''}</div>
          ${figs.length > 1 ? `<div class="lab-miniaturas">${figs.map((f, i) => `
            <button class="${i === figActual ? 'activa' : ''}" data-fig="${i}" aria-label="${esc(f.titulo)}">
              <img src="${esc(urlFig(f.ruta))}" alt="" loading="lazy"></button>`).join('')}</div>` : ''}`
          : '<div class="vacio">Sin figuras todavía.</div>'}
        </div>

        <div class="lab-lado">
          <h4>Entregables de la guía ${l.n} <span class="mono">${avanceLab(l)} %</span></h4>
          <ul class="entregables">${l.entregables.map(e => `
            <li class="${esc(e.estado)}"><b>${ICONO_ENT[e.estado] || '·'}</b>
              <span>${esc(e.texto)}${e.nota ? `<small>${esc(e.nota)}</small>` : ''}</span>
              <em>${esc(e.estado)}</em></li>`).join('')}
          </ul>
          <h4>Evidencias</h4>
          <div class="evidencias">${l.evidencias.map(e => botonRuta(e.ruta, e.titulo)).join('')}</div>
          <div class="lab-enlaces">
            ${l.informe ? botonRuta(l.informe, 'Informe completo', true) : ''}
            ${l.guia ? botonRuta(l.guia, 'Guía del docente') : ''}
            ${l.carpeta ? botonRuta(l.carpeta, 'Carpeta del laboratorio') : ''}
          </div>
        </div>
      </div>`;
  }

  function irALab(i, desplazar) {
    labActual = (Number(i) + LABS.length) % LABS.length; figActual = 0;
    renderLineaLabs(); renderDetalleLab();
    if (desplazar) $('#laboratorios').scrollIntoView();
    history.replaceState(null, '', '#lab-' + LABS[labActual].n);
  }

  // ---------------------------------------------------------------- equipo
  function renderEquipo() {
    const conEquipo = C.semestres.filter(s => s.equipo.length).sort((a, b) => (b.id === C.actual) - (a.id === C.actual));
    $('#equipo').hidden = !conEquipo.length;
    $('#lista-equipo').innerHTML = conEquipo.map(s => `
      <div class="equipo">
        <h3>${esc(s.etiqueta)}</h3>
        ${s.docente ? `<p class="docente">Docente: ${esc(s.docente)}</p>` : ''}
        ${s.equipo.map(g => `<h4>${esc(g.grupo)}</h4><ul>${g.integrantes.map(n => `<li>${esc(n)}</li>`).join('')}</ul>`).join('')}
      </div>`).join('');
  }

  // ---------------------------------------------------------------- versiones
  const fechaCorta = f => new Date(f).toLocaleDateString('es-BO', { day: 'numeric', month: 'short', year: 'numeric' });
  const urlGit = r => `https://github.com/${C.repo}/${r}`;

  function pintarVersiones(v) {
    const prs = v.merges.filter(m => m.pr);
    $('#cifras-versiones').innerHTML = [[v.total ?? '—', 'Commits en main'], [prs.length, 'Pull requests fusionados'],
      [new Set(v.commits.map(c => c.autor)).size, 'Autores recientes']]
      .map(([n, t]) => `<div class="cifra"><strong>${esc(n)}</strong><span>${esc(t)}</span></div>`).join('');
    $('#lista-merges').innerHTML = prs.length ? `<div class="merges">${prs.map(m => `
      <div class="merge">
        <a class="merge-num" href="${esc(urlGit('pull/' + m.pr))}" target="_blank" rel="noopener">#${m.pr}</a>
        <div>
          <h4>${esc(m.detalle || m.titulo)}</h4>
          <p><span class="rama">${esc(m.rama || '')}</span> → main · revisado y fusionado por ${esc(m.autor)}</p>
        </div>
        <span class="fecha">${esc(fechaCorta(m.fecha))}</span>
      </div>`).join('')}</div>` : '<div class="vacio">Todavía no hay pull requests fusionados.</div>';
    $('#lista-commits').innerHTML = v.commits.slice(0, 30).map(c => `
      <li><a class="sha" href="${esc(urlGit('commit/' + c.sha))}" target="_blank" rel="noopener">${esc(c.sha)}</a>
        <span class="titulo" title="${esc(c.titulo)}">${esc(c.titulo)}</span>
        <span class="autor">${esc(c.autor)} · ${esc(fechaCorta(c.fecha))}</span></li>`).join('');
  }

  async function renderVersiones() {
    if (C.versiones) { pintarVersiones(C.versiones); return; }
    // Sin historial en la compilación (clon superficial): se pide a la API pública de GitHub
    $('#lista-merges').innerHTML = '<div class="vacio">Cargando el historial desde GitHub…</div>';
    try {
      const api = r => fetch(`https://api.github.com/repos/${C.repo}/${r}`).then(x => { if (!x.ok) throw new Error(x.status); return x.json(); });
      const [pulls, commits] = await Promise.all([api('pulls?state=closed&per_page=50'), api('commits?per_page=40')]);
      pintarVersiones({
        total: null,
        merges: pulls.filter(p => p.merged_at).map(p => ({ pr: p.number, rama: p.head && p.head.ref, detalle: p.title,
          autor: (p.merged_by && p.merged_by.login) || (p.user && p.user.login) || '', fecha: p.merged_at })),
        commits: commits.filter(c => c.parents.length < 2).map(c => ({ sha: c.sha.slice(0, 7), titulo: c.commit.message.split('\n')[0],
          autor: c.commit.author.name, fecha: c.commit.author.date }))
      });
    } catch (e) {
      $('#lista-merges').innerHTML = `<div class="vacio">No se pudo leer el historial. Véalo en <a href="${esc(urlGit('pulls?q=is%3Apr+is%3Amerged'))}" target="_blank" rel="noopener">GitHub</a>.</div>`;
    }
  }

  // ---------------------------------------------------------------- visor
  const visor = $('#visor');
  let foco = null;

  function abrirVisor(titulo, ruta, url, html) {
    foco = document.activeElement;
    $('#visor-titulo').textContent = titulo;
    $('#visor-ruta').textContent = ruta;
    const desc = $('#visor-descargar');
    const abrir = $('#visor-abrir');
    desc.hidden = !url; abrir.hidden = !url;
    if (url) {
      desc.href = url; desc.setAttribute('download', ruta.split('/').pop());
      abrir.href = url;
    }
    $('#visor-cuerpo').innerHTML = html;
    visor.hidden = false;
    document.body.style.overflow = 'hidden';
    $('[data-cerrar].boton-icono', visor).focus();
  }

  function cerrarVisor() {
    visor.hidden = true;
    $('#visor-cuerpo').innerHTML = '';
    document.body.style.overflow = '';
    if (location.hash.startsWith('#ver=')) history.replaceState(null, '', location.pathname + location.search);
    if (foco) foco.focus();
  }

  // #ver=ruta o #ver=ruta&p=N (página de un PDF, la usa el buscador)
  function leerVer(hash) {
    const [r, p] = hash.slice(5).split('&p=');
    return [decodeURIComponent(r), parseInt(p, 10) || 0];
  }

  async function verArchivo(ruta, pagina) {
    const a = C.archivos.find(x => x.ruta === ruta);
    if (!a) return;
    const url = urlArchivo(a);
    history.replaceState(null, '', '#ver=' + encodeURIComponent(ruta) + (pagina ? '&p=' + pagina : ''));

    const cargando = '<div class="centrado">Cargando…</div>';
    switch (a.vista) {
      case 'pdf':
        abrirVisor(a.titulo, a.ruta, url, `<iframe src="${esc(url)}#${pagina ? 'page=' + pagina + '&' : ''}view=FitH" title="${esc(a.titulo)}"></iframe>`);
        return;
      case 'imagen':
        abrirVisor(a.titulo, a.ruta, url, `<div class="centrado"><img src="${esc(url)}" alt="${esc(a.titulo)}"></div>`);
        return;
      case 'video':
        abrirVisor(a.titulo, a.ruta, url, `<div class="centrado"><video src="${esc(url)}" controls></video></div>`);
        return;
      case 'md':
      case 'texto': {
        abrirVisor(a.titulo, a.ruta, url, cargando);
        try {
          const r = await fetch(url);
          if (!r.ok) throw new Error(r.status);
          const texto = await r.text();
          $('#visor-cuerpo').innerHTML = a.vista === 'md'
            ? `<div class="markdown">${await markdownAHtml(texto, carpetaDe(a.ruta))}</div>`
            : `<pre>${esc(texto)}</pre>`;
        } catch (e) {
          $('#visor-cuerpo').innerHTML = '<div class="centrado">No se pudo cargar el archivo. Use “Descargar”.</div>';
        }
        return;
      }
      default: {
        const programa = PROGRAMA_PARA[a.ext];
        abrirVisor(a.titulo, a.ruta, url, `<div class="centrado"><div class="sin-vista">
          <div class="ext ${esc(a.ext)}">${esc(a.ext || '?')}</div>
          ${a.descripcion ? `<p>${esc(a.descripcion)}</p>` : ''}
          <p>Este formato no se puede mostrar en el navegador${programa ? `; se abre con <strong>${esc(programa)}</strong>` : ''}.</p>
          <a class="boton boton-primario" href="${esc(url)}" download="${esc(a.nombre)}">Descargar (${tamano(a.tam)})</a>
        </div></div>`);
      }
    }
  }

  function verVideo(i) {
    const v = C.videos[i];
    const id = idYoutube(v.url);
    abrirVisor(v.titulo, v.descripcion || etiquetaSem(v.semestre), null, id
      ? `<iframe src="https://www.youtube-nocookie.com/embed/${id}" title="${esc(v.titulo)}" allow="accelerometer; encrypted-media; picture-in-picture" allowfullscreen></iframe>`
      : `<div class="centrado"><a class="boton boton-primario" href="${esc(v.url)}" target="_blank" rel="noopener">Abrir video ↗</a></div>`);
  }

  // ---------------------------------------------------------------- eventos
  document.addEventListener('click', e => {
    const mas = e.target.closest('[data-mas]');
    if (mas) {
      listasAbiertas.add(mas.dataset.mas);
      if (mas.dataset.mas === 'prog') renderProgramas(); else renderDocumentos();
      return;
    }
    const leer = e.target.closest('[data-leer-todo]');
    if (leer) { $('#leeme').classList.remove('corto'); leer.remove(); return; }
    const el = e.target.closest('[data-ver], [data-video], [data-subsistema], [data-ver-semestre], [data-ir-carpeta], [data-quitar], [data-pestana], [data-cerrar], [data-lab], [data-fig]');
    if (!el) return;
    const d = el.dataset;
    if (d.lab != null) irALab(d.lab, !el.closest('#laboratorios'));
    else if (d.fig != null) { figActual = Number(d.fig); renderDetalleLab(); }
    else if (d.ver != null) verArchivo(d.ver);
    else if (d.video != null) verVideo(Number(d.video));
    else if (d.subsistema) filtrarDocumentos(filtros.subsistema === d.subsistema ? {} : { subsistema: d.subsistema });
    else if (d.verSemestre) verSemestre(d.verSemestre);
    else if (d.irCarpeta != null) irACarpeta(d.irCarpeta, !el.closest('#explorador'));
    else if (d.pestana) { pestanaGaleria = d.pestana; renderGaleria(); }
    else if (d.cerrar != null) cerrarVisor();
    else if (d.quitar) {
      if (d.quitar === 'todo') Object.assign(filtros, { q: '', semestre: '', categoria: '', subsistema: '' });
      else filtros[d.quitar] = '';
      sincronizarSelects(); renderDocumentos(); renderSubsistemas();
    }
  });

  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && !visor.hidden) cerrarVisor();
    // Flechas: cambiar de laboratorio cuando el foco está en la línea de laboratorios
    if (visor.hidden && (e.key === 'ArrowRight' || e.key === 'ArrowLeft') && e.target.closest && e.target.closest('#lab-linea')) {
      irALab(labActual + (e.key === 'ArrowRight' ? 1 : -1), false);
      const b = $(`#lab-linea [data-lab="${labActual}"]`); if (b) b.focus();
      e.preventDefault();
    }
  });

  // Enlaces #ver=... pegados en la barra de direcciones, y menú con el visor abierto
  window.addEventListener('hashchange', () => {
    if (location.hash.startsWith('#ver=')) verArchivo(...leerVer(location.hash));
    else if (!visor.hidden) cerrarVisor();
  });

  $('#cambiar-tema').addEventListener('click', () => {
    const oscuro = document.documentElement.dataset.theme
      ? document.documentElement.dataset.theme === 'dark'
      : matchMedia('(prefers-color-scheme: dark)').matches;
    const nuevo = oscuro ? 'light' : 'dark';
    document.documentElement.dataset.theme = nuevo;
    try { localStorage.setItem('tema', nuevo); } catch (err) { /* sin almacenamiento */ }
  });

  const menu = $('#menu');
  $('#abrir-menu').addEventListener('click', () => {
    const abierto = menu.classList.toggle('abierto');
    $('#abrir-menu').setAttribute('aria-expanded', abierto);
  });
  menu.addEventListener('click', e => { if (e.target.closest('a')) menu.classList.remove('abierto'); });

  // Resalta en el menú la sección visible
  const enlaces = [...menu.querySelectorAll('a')];
  const observador = new IntersectionObserver(entradas => {
    entradas.forEach(en => {
      const destino = en.target.dataset.menu || '#' + en.target.id;
      if (en.isIntersecting) enlaces.forEach(a => a.classList.toggle('activo', a.getAttribute('href') === destino));
    });
  }, { rootMargin: '-40% 0px -55% 0px' });
  enlaces.forEach(a => { const s = $(a.getAttribute('href')); if (s) observador.observe(s); });
  document.querySelectorAll('section[data-menu]').forEach(s => observador.observe(s));

  // ---------------------------------------------------------------- inicio
  $('#enlace-github').href = `https://github.com/${C.repo}`;
  $('#pie-meta').innerHTML = `<a href="https://github.com/${esc(C.repo)}" target="_blank" rel="noopener">github.com/${esc(C.repo)}</a><br>` +
    `Actualizado: ${new Date(C.generado).toLocaleDateString('es-BO', { day: 'numeric', month: 'long', year: 'numeric' })}`;

  renderCifras();
  renderAvanceGeneral();
  const pedidoLab = /^#lab-(\d+)$/.exec(location.hash);
  if (pedidoLab) labActual = Math.max(0, LABS.findIndex(l => String(l.n) === pedidoLab[1]));
  else { const enCurso = LABS.findIndex(l => l.estado !== 'entregado'); labActual = enCurso >= 0 ? enCurso : LABS.length - 1; }
  renderLineaLabs();
  renderDetalleLab();
  if (pedidoLab) setTimeout(() => $('#laboratorios').scrollIntoView(), 0);
  renderHardware();
  renderSubsistemas();
  renderSemestres();
  renderPasados();
  prepararFiltrosDocs();
  renderDocumentos();
  prepararProgramas();
  renderProgramas();
  renderGaleria();
  renderExplorador();
  renderEquipo();
  renderVersiones();

  if (location.hash.startsWith('#ver=')) verArchivo(...leerVer(location.hash));
})();
