/* Sección «Habilidades»: listado del equipo y una pestaña por integrante, con la evidencia de cada habilidad.
 * Datos: web/js/habilidades-datos.js. Las evidencias que están en el catálogo de la página se abren en el visor
 * (#ver=ruta); las demás, en GitHub. */
(function () {
  'use strict';
  const H = window.HABILIDADES;
  const raiz = document.getElementById('habilidades');
  if (!H || !raiz) return;

  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const porId = Object.fromEntries(H.habilidades.map(h => [h.id, h]));
  const persona = Object.fromEntries(H.integrantes.map(p => [p.id, p]));
  const enCatalogo = new Set(((window.CATALOGO || {}).archivos || []).map(a => a.ruta));

  // Quién desarrolló cada habilidad del equipo: sale de las listas de cada integrante
  const autores = {};
  for (const [id, lista] of Object.entries(H.porIntegrante)) {
    for (const s of lista) {
      for (const ref of [s.ref].concat(s.tambien || [])) (autores[ref] = autores[ref] || new Set()).add(id);
    }
  }

  const ICONOS = {
    ing: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3.2"/><path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3M5.3 5.3l2.1 2.1M16.6 16.6l2.1 2.1M5.3 18.7l2.1-2.1M16.6 7.4l2.1-2.1"/></svg>',
    met: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 4V3h6v1M8.5 12.5l2.2 2.2 4.8-4.8"/></svg>',
    ins: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14.7 6.3a4 4 0 0 0-5.4 5.1L3.5 17.2a1.8 1.8 0 0 0 2.5 2.5l5.8-5.8a4 4 0 0 0 5.1-5.4l-2.6 2.6-2.4-.6-.6-2.4z"/></svg>'
  };
  const TIPOS = {
    pdf: 'PDF', sql: 'SQL', py: 'Python', m: 'MATLAB', slx: 'Simulink', awl: 'PLC', dwg: 'AutoCAD', csv: 'Datos',
    txt: 'Resultado', md: 'Informe', png: 'Figura', jpg: 'Foto', html: 'Interfaz', dbm: 'pgModeler', js: 'Código', sh: 'Script'
  };
  function tipo(e) {
    if (e.u) return 'GitHub';
    const ext = e.r.split('.').pop().toLowerCase();
    return TIPOS[ext] || ext.toUpperCase();
  }
  function urlDe(e) {
    return e.u || `https://github.com/${H.repo}/blob/main/${e.r.split('/').map(encodeURIComponent).join('/')}`;
  }

  function evidencias(lista) {
    return `<ul class="hab-evidencias">${lista.map(e => {
      const interna = e.r && enCatalogo.has(e.r);
      return `<li><a class="hab-evidencia" href="${esc(urlDe(e))}" ${interna ? `data-ruta="${esc(e.r)}"` : 'target="_blank" rel="noopener"'}>
        <span class="hab-tipo">${esc(tipo(e))}</span><span class="hab-ev-texto">${esc(e.t)}</span></a></li>`;
    }).join('')}</ul>`;
  }

  function insignias(ids) {
    return ids.map(id => {
      const p = persona[id];
      return `<button type="button" class="hab-persona" data-ir="${esc(id)}" title="Ver las habilidades de ${esc(p.nombre)}">
        <span class="hab-iniciales" aria-hidden="true">${esc(p.iniciales)}</span>${esc(p.corto)}</button>`;
    }).join('');
  }

  // ------------------------------------------------------------ vista del equipo
  function vistaEquipo() {
    return H.grupos.map(g => {
      const lista = H.habilidades.filter(h => h.grupo === g.id);
      return `<section class="hab-grupo hab-grupo-${g.id}" aria-labelledby="hab-g-${g.id}">
        <header class="hab-grupo-cabecera"><span class="hab-icono" aria-hidden="true">${ICONOS[g.id]}</span><h3 id="hab-g-${g.id}">${esc(g.titulo)}</h3><p>${esc(g.texto)}</p></header>
        <div class="hab-lista">${lista.map(h => {
          const ids = H.integrantes.map(p => p.id).filter(id => autores[h.id] && autores[h.id].has(id));
          return `<article class="hab" id="hab-${h.id}">
            <div class="hab-cuerpo">
              <h4>${esc(h.titulo)}</h4>
              <p>${esc(h.texto)}</p>
              <div class="hab-autores" aria-label="Desarrollada por">${insignias(ids)}</div>
            </div>
            <details class="hab-detalle">
              <summary>Evidencia <span class="hab-n">${h.ev.length}</span></summary>
              ${evidencias(h.ev)}
            </details>
          </article>`;
        }).join('')}</div>
      </section>`;
    }).join('');
  }

  // ------------------------------------------------------------ vista de un integrante
  function vistaPersona(id) {
    const p = persona[id];
    const lista = H.porIntegrante[id] || [];
    const grupos = H.grupos.map(g => ({ g, items: lista.filter(s => porId[s.ref].grupo === g.id) })).filter(x => x.items.length);
    return `<header class="hab-ficha">
        <span class="hab-iniciales hab-iniciales-grande" aria-hidden="true">${esc(p.iniciales)}</span>
        <div><h3>${esc(p.nombre)}</h3><p>${esc(p.mencion)}</p><p class="hab-cuenta">${lista.length} habilidades, cada una con su evidencia en el repositorio</p></div>
      </header>
      ${grupos.map(({ g, items }) => `<section class="hab-grupo hab-grupo-${g.id}">
        <header class="hab-grupo-cabecera"><span class="hab-icono" aria-hidden="true">${ICONOS[g.id]}</span><h3>${esc(g.titulo)}</h3><p>${items.length} ${items.length === 1 ? 'habilidad' : 'habilidades'}</p></header>
        <div class="hab-lista">${items.map(s => {
          const base = porId[s.ref];
          const ev = s.ev && s.ev.length ? s.ev : base.ev;
          return `<article class="hab">
            <div class="hab-cuerpo">
              <h4>${esc(s.texto)}</h4>
              <p class="hab-vinculo">Parte de la habilidad del equipo <button type="button" class="enlace-boton" data-hab="${esc(base.id)}">${esc(base.titulo)}</button></p>
            </div>
            <details class="hab-detalle">
              <summary>Evidencia <span class="hab-n">${ev.length}</span></summary>
              ${evidencias(ev)}
            </details>
          </article>`;
        }).join('')}</div>
      </section>`).join('')}`;
  }

  // ------------------------------------------------------------ pestañas
  const pestanas = [{ id: 'equipo', nombre: 'Todo el equipo' }].concat(H.integrantes.map(p => ({ id: p.id, nombre: p.corto })));
  const barra = raiz.querySelector('#hab-pestanas');
  const panel = raiz.querySelector('#hab-panel');
  barra.innerHTML = pestanas.map(t => `<button type="button" role="tab" class="hab-pestana" id="hab-tab-${t.id}"
    aria-controls="hab-panel" data-tab="${t.id}">${esc(t.nombre)}</button>`).join('');

  function mostrar(id, enfocar) {
    for (const b of barra.querySelectorAll('[role="tab"]')) {
      const si = b.dataset.tab === id;
      b.setAttribute('aria-selected', si);
      b.tabIndex = si ? 0 : -1;
      if (si && enfocar) b.focus();
    }
    panel.setAttribute('aria-labelledby', 'hab-tab-' + id);
    panel.innerHTML = id === 'equipo' ? vistaEquipo() : vistaPersona(id);
    try { sessionStorage.setItem('hab-tab', id); } catch (e) { /* sin almacenamiento */ }
  }

  barra.addEventListener('click', e => { const b = e.target.closest('[data-tab]'); if (b) mostrar(b.dataset.tab); });
  barra.addEventListener('keydown', e => {
    if (!['ArrowRight', 'ArrowLeft', 'Home', 'End'].includes(e.key)) return;
    const ids = pestanas.map(t => t.id);
    const i = ids.indexOf(barra.querySelector('[aria-selected="true"]').dataset.tab);
    const j = e.key === 'Home' ? 0 : e.key === 'End' ? ids.length - 1 : (i + (e.key === 'ArrowRight' ? 1 : -1) + ids.length) % ids.length;
    mostrar(ids[j], true);
    e.preventDefault();
  });

  panel.addEventListener('click', e => {
    const ir = e.target.closest('[data-ir]');
    if (ir) { mostrar(ir.dataset.ir); barra.scrollIntoView({ block: 'nearest' }); return; }
    const hab = e.target.closest('[data-hab]');
    if (hab) {
      mostrar('equipo');
      const art = document.getElementById('hab-' + hab.dataset.hab);
      if (art) { art.querySelector('details').open = true; art.scrollIntoView({ block: 'center' }); art.classList.add('hab-resaltada'); setTimeout(() => art.classList.remove('hab-resaltada'), 1600); }
      return;
    }
    const ev = e.target.closest('a[data-ruta]');
    if (ev && !e.ctrlKey && !e.metaKey && !e.shiftKey) { e.preventDefault(); location.hash = '#ver=' + encodeURIComponent(ev.dataset.ruta); }
  });

  let inicial = 'equipo';
  try { inicial = sessionStorage.getItem('hab-tab') || 'equipo'; } catch (e) { /* sin almacenamiento */ }
  mostrar(pestanas.some(t => t.id === inicial) ? inicial : 'equipo');
})();
