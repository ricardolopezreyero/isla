// RLR · Isla La Encantada — Ricardo López Reyero
// Panel de ajustes en vivo (?panel=1). Sólo para trabajar: se descarga únicamente cuando se pide. Aquí se busca el valor que
// se ve bien; «Copiar ajustes» deja en el portapapeles lo que cambió, para pasarlo al archivo que le toca (lo dice cada grupo).
import { escribiendo } from '../social/caja.js';
import GUI from 'three/addons/libs/lil-gui.module.min.js';
import { material } from '../materiales/materiales.js';
import { HORNO } from '../luz/horneada.js';
import { NUBES } from '../luz/nubes.js';

export function montaPanel(mundo) {
  const { amb, renderer, montador, jugador, raiz } = mundo, gui = new GUI({ title: 'Isla · ajustes', width: 300 }), cambios = {};
  const anota = (donde, k, v) => { (cambios[donde] ||= {})[k] = typeof v === 'number' ? +v.toFixed(4) : v; };
  const copia = t => navigator.clipboard?.writeText(t).catch(() => {}).finally(() => console.info(t));

  // ── Contadores ──
  const n = { cuadros: 0, ms: 0, llamadas: 0, triangulos: '', geometrias: 0, texturas: 0, programas: 0 }, medidor = gui.addFolder('Cuánto pesa');
  for (const [k, v] of Object.entries({ cuadros: 'cuadros por segundo', ms: 'ms de cálculo', llamadas: 'veces que dibuja', triangulos: 'triángulos', geometrias: 'geometrías', texturas: 'texturas', programas: 'sombreadores' })) medidor.add(n, k).name(v).listen().disable();
  let cuenta = 0, t0 = performance.now(), gasto = 0; const paso = mundo.paso;
  // el ciclo llama a la función original; aquí se mide con un cuadro propio del navegador
  const mide = () => { cuenta++; const t = performance.now(); if (t - t0 > 500) { n.cuadros = Math.round(cuenta * 1000 / (t - t0)); const i = renderer.info; n.llamadas = i.render.calls; n.triangulos = (i.render.triangles / 1e6).toFixed(2) + ' M'; n.geometrias = i.memory.geometries; n.texturas = i.memory.textures; n.programas = i.programs.length; n.ms = +(gasto / cuenta).toFixed(1); cuenta = 0; gasto = 0; t0 = t; } requestAnimationFrame(mide); };
  mundo.corre(false); let antes = performance.now();
  const vuelta = t => { const dt = Math.min(0.1, Math.max(0, (t - antes) / 1000)); antes = t; if (!estado.pausa) { const a = performance.now(); paso(dt * estado.tiempo); gasto += performance.now() - a; } };
  const estado = { pausa: false, tiempo: 1, hora: amb.hora };
  renderer.setAnimationLoop(vuelta); requestAnimationFrame(mide);

  // ── Hora y luz (js/luz/cielo.js) ──
  const luz = gui.addFolder('Hora y luz → js/luz/cielo.js');
  luz.add(estado, 'hora', 0, 24, 0.05).name('hora').onChange(v => { amb.fijaHora(v); aplica(); });
  luz.add(estado, 'pausa').name('pausar'); luz.add(estado, 'tiempo', 0, 4, 0.1).name('rapidez del tiempo');
  const mult = { sol: 1, cielo: 1, reflejos: 1, niebla: 1, exposicion: 1, halo: 1, saturacion: 1, contraste: 1 };
  const aplica = () => {                                                    // multiplicadores sobre lo que dicta la hora
    amb.sol.intensity *= mult.sol; amb.hemi.intensity *= mult.cielo; raiz.fog.density *= mult.niebla; renderer.toneMappingExposure *= mult.exposicion;
    Object.assign(amb.revelado, { exposicion: amb.revelado.exposicion * mult.exposicion, halo: amb.revelado.halo * mult.halo, sat: amb.revelado.sat * mult.saturacion, punch: amb.revelado.punch * mult.contraste });
  };
  for (const k of Object.keys(mult)) luz.add(mult, k, 0, 3, 0.01).name('× ' + k).onChange(v => { anota('js/luz/cielo.js (multiplica)', k, v); amb.fijaHora(estado.hora); aplica(); if (k === 'reflejos') setTimeout(() => { raiz.environmentIntensity *= v; }, 80); });

  const adentro = { penumbra: HORNO.ajuste[0], lamparas: HORNO.ajuste[1] };    // interiores con luz horneada
  luz.add(adentro, 'penumbra', 0.3, 1.5, 0.01).name('interiores: penumbra').onChange(v => { HORNO.ajuste[0] = v; anota('js/luz/horneada.js (HORNO.ajuste)', 'penumbra', v); });
  luz.add(adentro, 'lamparas', 0, 30, 0.1).name('interiores: lámparas').onChange(v => { HORNO.ajuste[1] = v; anota('js/luz/horneada.js (HORNO.ajuste)', 'lámparas', v); });

  // ── Nubes (js/luz/nubes.js) ──
  if (amb.nubes) {
    const f = gui.addFolder('Nubes → js/luz/nubes.js').close(), cambia = k => v => { anota('js/luz/nubes.js (NUBES)', k, v); amb.fijaHora(estado.hora); aplica(); };
    for (const [k, n] of Object.entries({ cumulos: 'cúmulos', torres: 'torres', cirros: 'cirros', corona: 'corona del volcán' })) f.add(NUBES.multiplica, k, 0, 2, 0.05).name('× ' + n).onFinishChange(cambia('multiplica.' + k));
    for (const [k, a, b, p, n] of [['base', 600, 2000, 20, 'altura (m)'], ['celda', 1200, 5000, 50, 'separación (m)'], ['densidad', 0.005, 0.05, 0.001, 'densidad'], ['sombra', 0, 1, 0.02, 'sombra en el suelo'], ['isla', 0, 0.6, 0.02, 'claro sobre la isla']]) f.add(NUBES, k, a, b, p).name(n).onFinishChange(cambia(k));
  }

  // ── Capas ──
  const caja = gui.addFolder('Capas → js/capas.js').close();
  for (const f of montador.fichas) {
    const o = { ver: montador.vivas.get(f.nombre)?.grupo.visible ?? false, async recarga() { await montador.recarga(f.nombre); console.info(`[panel] ${f.nombre} de nuevo en ${montador.vivas.get(f.nombre).ms | 0} ms`); } };
    caja.add(o, 'ver').name(f.nombre).onChange(v => montador.prende(f.nombre, v)); caja.add(o, 'recarga').name(`   ↻ volver a leer ${f.nombre}`);
  }

  // ── Materiales ──
  const mats = gui.addFolder('Materiales → js/materiales/materiales.js').close(), sel = { nombre: 'teca' }; let hijos = [];
  const nombres = [...new Set((() => { const l = []; raiz.traverse(o => { for (const m of [o.material].flat()) if (m?.name) l.push(m.name); }); return l; })())].sort();
  const muestra = () => {
    hijos.forEach(h => h.destroy()); let m = null; raiz.traverse(o => { for (const x of [o.material].flat()) if (x?.name === sel.nombre) m ||= x; }); m ||= material(sel.nombre);
    const guarda = k => v => { anota('materiales.js · ' + sel.nombre, k, k === 'color' ? m.color.toArray().map(c => +c.toFixed(3)) : v); };
    hijos = [m.color && mats.addColor(m, 'color').onChange(guarda('color')), ...[['roughness', 0, 1.5], ['metalness', 0, 1], ['envMapIntensity', 0, 4], ['emissiveIntensity', 0, 6], ['opacity', 0, 1], ['bumpScale', 0, 4]].filter(([k]) => typeof m[k] === 'number').map(([k, a, b]) => mats.add(m, k, a, b, 0.005).onChange(guarda(k)))].filter(Boolean);
  };
  mats.add(sel, 'nombre', nombres).onChange(muestra); muestra();

  // ── Dónde estoy ──
  const donde = gui.addFolder('Dónde estoy');
  const o = {
    posicion() { const p = jugador.mapa; copia(`{"e": ${p.e.toFixed(2)}, "n": ${p.n.toFixed(2)}, "mira": ${(((p.rumbo % 360) + 360) % 360).toFixed(1)}}`); },
    vista() { const p = jugador.pos, g = 180 / Math.PI; copia(`&cam=${p.x.toFixed(1)},${(-p.z).toFixed(1)},${p.y.toFixed(1)},${(jugador.rumbo * g).toFixed(0)},${(jugador.incl * g).toFixed(0)},${mundo.camara.fov.toFixed(0)}`); },
    ajustes() { copia(JSON.stringify(cambios, null, 1)); },
  };
  donde.add(o, 'posicion').name('Copiar posición (para data/mundo.json)'); donde.add(o, 'vista').name('Copiar esta vista (&cam=…)'); gui.add(o, 'ajustes').name('Copiar ajustes');
  addEventListener('keydown', e => { if (e.code === 'KeyP' && !escribiendo(e)) gui.domElement.style.display = gui.domElement.style.display === 'none' ? '' : 'none'; });
  mundo.panel = gui;
}
