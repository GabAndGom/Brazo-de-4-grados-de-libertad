/* Navegación por vistas: cada opción del menú muestra solo sus secciones, en lugar de una página larga.
 * El enlace (#seccion) sigue funcionando: si apunta a una sección de otra vista, se cambia de vista y se lleva a ella.
 * Los enlaces #ver=ruta (visor) y #lab-N (laboratorio) siguen como antes. */
(function () {
  'use strict';
  const VISTAS = {
    inicio: ['inicio'],
    habilidades: ['habilidades'],
    laboratorios: ['laboratorios', 'subsistemas-seccion', 'documentos'],
    planta: ['planta', 'modelo3d'],
    programas: ['programas'],
    galeria: ['galeria'],
    repositorio: ['explorador', 'versiones', 'equipo']
  };
  const NOMBRES = { habilidades: 'Habilidades', laboratorios: 'Laboratorios', planta: 'Planta', programas: 'Programas',
    galeria: 'Galería', repositorio: 'Repositorio' };
  const CASA = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 11.5 12 4l9 7.5"/><path d="M5.5 10v9.5h13V10"/><path d="M10 19.5v-5h4v5"/></svg>';
  // Barra de ubicación (Inicio > vista) al comienzo de cada vista
  for (const [v, nombre] of Object.entries(NOMBRES)) {
    const enc = document.querySelector('#' + VISTAS[v][0] + ' > .encabezado');
    if (!enc || enc.querySelector('.miga')) continue;
    const nav = document.createElement('nav');
    nav.className = 'miga';
    nav.setAttribute('aria-label', 'Ubicación');
    nav.innerHTML = `<a href="#inicio">${CASA}<span>Inicio</span></a><span class="miga-sep" aria-hidden="true">/</span><span aria-current="page">${nombre}</span>`;
    enc.prepend(nav);
  }
  const vistaDe = {};
  for (const [v, ids] of Object.entries(VISTAS)) for (const id of ids) vistaDe[id] = v;
  const menu = document.getElementById('menu');
  const desplazarNativo = Element.prototype.scrollIntoView;
  const reducir = matchMedia('(prefers-reduced-motion: reduce)');
  let actual = null;

  function seccionDe(el) {
    let s = el && el.closest('section[id]');
    while (s && !vistaDe[s.id]) s = s.parentElement && s.parentElement.closest('section[id]');
    return s;
  }

  function mostrar(v) {
    if (v === actual) return false;
    actual = v;
    for (const id of Object.keys(vistaDe)) {
      const s = document.getElementById(id);
      if (s) s.classList.toggle('vista-oculta', vistaDe[id] !== v);
    }
    const destino = '#' + VISTAS[v][0];
    for (const a of menu.querySelectorAll('a')) {
      const si = a.getAttribute('href') === destino;
      a.classList.toggle('activo', si);
      if (si) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
    }
    document.body.dataset.seccion = v;
    menu.classList.remove('abierto');
    const boton = document.getElementById('abrir-menu');
    if (boton) boton.setAttribute('aria-expanded', 'false');
    const app = document.getElementById('app');
    if (!reducir.matches) { app.classList.remove('vista-entra'); void app.offsetWidth; app.classList.add('vista-entra'); }
    return true;
  }

  function ir(hash) {
    const id = (hash || '').slice(1);
    if (id.startsWith('ver=')) { if (!actual) mostrar('inicio'); return; }
    if (/^lab-\d+$/.test(id)) { mostrar('laboratorios'); window.scrollTo(0, 0); return; }
    const el = id && document.getElementById(id);
    const s = seccionDe(el);
    if (!s) { mostrar('inicio'); window.scrollTo(0, 0); return; }
    mostrar(vistaDe[s.id]);
    if (el === document.getElementById(VISTAS[vistaDe[s.id]][0])) window.scrollTo(0, 0);
    else desplazarNativo.call(el);
  }

  // Si el código de la página pide ir a una sección de otra vista (por ejemplo, de un laboratorio a una carpeta
  // del repositorio), primero se muestra esa vista.
  Element.prototype.scrollIntoView = function () {
    const s = seccionDe(this);
    if (s && vistaDe[s.id] !== actual) {
      mostrar(vistaDe[s.id]);
      history.replaceState(null, '', '#' + VISTAS[vistaDe[s.id]][0]);
    }
    return desplazarNativo.apply(this, arguments);
  };

  window.addEventListener('hashchange', () => ir(location.hash));
  // Volver a pulsar la opción del menú activa lleva al inicio de esa vista
  menu.addEventListener('click', e => {
    const a = e.target.closest('a[href^="#"]');
    if (a && a.getAttribute('href') === location.hash) { e.preventDefault(); ir(location.hash); }
  });
  // La marca de la barra lleva a Inicio
  document.querySelector('.marca').addEventListener('click', e => {
    if (location.hash === '#inicio' || !location.hash) { e.preventDefault(); ir('#inicio'); }
  });

  ir(location.hash || '#inicio');
})();
