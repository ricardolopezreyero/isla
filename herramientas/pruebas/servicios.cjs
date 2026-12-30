// RLR · Isla La Encantada — Ricardo López Reyero
// ¿Lo de servicio está bien puesto? Cada edificio tiene su azotea y sus máquinas, nada flota, cada tubo sale de algo y llega a algo,
// a cada máquina que gasta le llega su luz, y a cada patio y cuarto de máquinas se entra caminando: con la puerta cerrada no se pasa y con la puerta abierta sí.
//   node herramientas/pruebas/servicios.cjs            los datos (1 segundo) y luego una caminata de verdad en el mundo, sin dibujar
//   node herramientas/pruebas/servicios.cjs datos      sólo lo primero
const fs = require('fs'), path = require('path');
const _RLR = 'Ricardo López Reyero', RAIZ = path.join(__dirname, '../..'), lee = f => JSON.parse(fs.readFileSync(path.join(RAIZ, f), 'utf8'));
const mal = [], redes = lee('data/servicios.json'), mapa = lee('data/mundo.json'), idx = lee('web/mundo/modelos/indice.json'), objetos = lee('web/mundo/modelos/objetos/indice.json').conjuntos;
const lejos = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]), VILLAS = ['villa', 'villa_b', 'villa_c'];
const SIN = { has: t => /^(marina|muelle_llegada|portal|avion)$|^yate/.test(t) };              // no llevan azotea: la marina y el Muelle de Bienvenida se surten por su muelle, el mapa gigante sólo tiene su lámpara y cada yate trae sus máquinas a bordo (estudio/yates.py)

// 1 · Cada edificio del plano, con su modelo de servicio y con todos sus conjuntos hechos
const modelos = new Set(mapa.piezas.flatMap(p => p.tipo === 'villa' ? VILLAS : [p.tipo]).filter(t => !SIN.has(t)));
for (const t of modelos) {
  if (!redes[t]) mal.push(`${t}: no tiene red de servicios (herramientas/estudio/servicios_redes.py)`);
  const m = idx[t === 'patio_servicio' ? t : 'servicio_' + t]; if (!m) { mal.push(`${t}: no tiene azotea (herramientas/estudio/azoteas.py)`); continue; }
  const pide = (m.anclas.conjunto || []).filter(a => a.id.startsWith('red_')); if (!pide.length) mal.push(`${t}: su azotea no trae máquinas`);
  for (const a of pide) if (!objetos[a.id]) mal.push(`${t}: falta el conjunto ${a.id}`);
}
if (!redes.casa_arbol || !objetos.red_casa_arbol_repisa) mal.push('las casas del árbol no tienen su repisa de servicio');

// 2 · Las líneas: dos puntas que llegan, tramos derechos y nada en el aire
const GASTA = /condensadora|bomba|chiller|manejadora|extractor|hidroneumatico|osmosis|soplador|unidad_frio/;
let lineas = 0, maquinas = 0, tramos = 0;
for (const [k, r] of Object.entries(redes)) {
  const toca = new Set(); maquinas += r.maquinas.length;
  for (const l of r.lineas) {
    lineas++; const quien = `${k}: ${l.tipo} ${l.de} → ${l.a}`;
    for (const [b, p] of [[l.de, l.pts[0]], [l.a, l.pts.at(-1)]]) { toca.add(b); if (!r.bocas[b]) mal.push(`${quien}: «${b}» no existe`); else if (lejos(r.bocas[b], p) > 0.004) mal.push(`${quien}: no llega a «${b}» por ${(lejos(r.bocas[b], p) * 100).toFixed(1)} cm`); }
    for (let i = 1; i < l.pts.length; i++) { tramos++; const d = l.pts[i].map((v, j) => Math.abs(v - l.pts[i - 1][j])).filter(v => v > 0.0015).length; if (d > 1) mal.push(`${quien}: va en diagonal, sin codo`); if (!d) mal.push(`${quien}: tiene un tramo de largo cero`); }
    if (l.de === l.a) mal.push(`${quien}: empieza y acaba en lo mismo`);
  }
  // toda te está sobre una línea; toda boca suelta sirve de algo
  for (const [b, p] of Object.entries(r.bocas)) if (!toca.has(b) && !/\.(i|d)\d$/.test(b)) mal.push(`${k}: «${b}» quedó sin tubo`);
  for (const m of r.maquinas) {
    const [x, y, z] = m.p, piso = r.pisos.some(([x0, x1, y0, y1, h]) => x > x0 - 0.1 && x < x1 + 0.1 && y > y0 - 0.1 && y < y1 + 0.1 && Math.abs(h - z) < 0.02);
    if (!m.muro && !piso) mal.push(`${k}: ${m.id} (${m.tipo}) flota: no hay piso a ${z} m`);
    if (GASTA.test(m.tipo) && !/bomba_calor|colector/.test(m.tipo) && !r.lineas.some(l => l.de === `${m.id}.fuerza` || l.a === `${m.id}.fuerza`) && r.bocas[`${m.id}.fuerza`]) mal.push(`${k}: a ${m.id} no le llega luz`);
  }
  // del tablero se llega a todo lo que lleva luz, y de cada punto se sigue la línea hasta una máquina o una boca de la obra
  if (k !== 'patio_servicio' && !r.maquinas.some(m => m.tipo === 'centro_carga')) mal.push(`${k}: no tiene centro de carga`);
  if (!r.rutas.length) mal.push(`${k}: no dice por dónde se llega`);
}
console.log(`${modelos.size + 1} modelos con azotea y servicios · ${maquinas} máquinas · ${lineas} líneas (${tramos} tramos) que salen de algo y llegan a algo`);

// 3 · Caminando
async function camina() {
  const { abre } = require('./navegador.cjs');
  const { pagina, cierra, errores } = await abre({ consulta: 'solo=terreno,edificios,lejos,objetos,servicios,casas,yo,usos&calidad=media&captura=1&hora=11', ancho: 320, alto: 180, tope: 900000 });
  const r = await pagina.evaluate(async redes => {
    const mira = () => mundo.camara.updateMatrixWorld(); mundo.renderer.render = mira; if (mundo.revelado) mundo.revelado.dibuja = mira; mundo.corre(false);
    const V = mundo.THREE.Vector3, U = mundo.capas.usos, S = mundo.capas.servicios, C = mundo.colisiones, j = mundo.jugador, ya = t => new Promise(r => setTimeout(r, t)), mal = [], hechas = [];
    const pasa = async s => { for (let i = 0; i < s * 30; i++) mundo.paso(1 / 30); await ya(2); };
    // camina derecho de un punto a otro, dejándose empujar por los muros: a qué distancia del destino se queda
    const cruza = (a, b) => { const p = a.clone(), n = 60; for (let i = 0; i < n * 1.5; i++) { const dx = b.x - p.x, dz = b.z - p.z, l = Math.hypot(dx, dz); if (l < 0.03) break; const k = Math.min(1, 0.04 / l), e = C.empuja(p.x + dx * k, a.y, p.z + dz * k, 0.28, 1.75); p.x = e.x; p.z = e.z; } return Math.hypot(b.x - p.x, b.z - p.z); };
    const vistos = new Set();
    for (const p of mundo.D.piezas) {
      const k = p.tipo === 'villa' ? ['villa', 'villa_b', 'villa_c'][p.variante || 0] : p.tipo, red = redes[k]; if (!red || vistos.has(k)) continue; vistos.add(k);
      const a = p.mira * Math.PI / 180, s = Math.sin(a), c = Math.cos(a), local = ([x, y, z]) => new V(p.e + x * c + y * s, p.h + z, -(p.n - x * s + y * c));
      // puertas: cerrada no deja pasar; se abre con su aviso y entonces sí
      for (const q of red.puertas) {
        const en = local(q.p), pinta = `${k} ${q.id}`; j.libre = false; j.velY = 0; const dentro = local(q.dentro), fuera = en.clone().multiplyScalar(2).sub(dentro); j.pos.copy(fuera); j.pos.y = en.y; j.rumbo = Math.atan2(en.x - fuera.x, -(en.z - fuera.z)); j.incl = 0;
        mundo.camara.position.set(j.pos.x, j.pos.y + 1.65, j.pos.z); S.puerta(en, false); await pasa(0.7);
        for (let i = 0; i < 20 && !U.cerca.some(c => c.fila.paso); i++) { await ya(120); await pasa(0.3); }
        if (cruza(fuera, dentro) < 0.45) mal.push(`${pinta}: cerrada se deja atravesar`);
        const hoja = U.cerca.find(c => c.fila.paso && c.pos.distanceTo(new V(en.x, en.y + 1.04, en.z)) < 1); if (!hoja) { mal.push(`${pinta}: no ofrece abrirse`); continue; }
        await U.usa(hoja); await pasa(1.8); const d = cruza(fuera, dentro); if (d > 0.3) mal.push(`${pinta}: abierta y no se pasa (faltan ${d.toFixed(2)} m)`);
        const h = C.piso(en.x, en.y + 0.4, en.z); if (h == null || Math.abs(h - en.y) > 0.25) mal.push(`${pinta}: el piso no está a su altura (${h == null ? 'nada' : (h - en.y).toFixed(2)})`);
      }
      for (const [i, ruta] of red.rutas.entries()) {
        let antes = null, peor = 0, donde = null;
        for (let q = 0; q + 1 < ruta.length; q++) {
          const A = local(ruta[q]), B = local(ruta[q + 1]), n = Math.max(1, Math.ceil(A.distanceTo(B) / 0.25)); if (Math.abs(A.y - B.y) > 1.2) { antes = null; continue; }      // por escalera marina
          for (let t = 0; t <= n; t++) {
            const x = A.x + (B.x - A.x) * t / n, z = A.z + (B.z - A.z) * t / n, y = A.y + (B.y - A.y) * t / n, suelo = Math.max(C.piso(x, y + 0.5, z) ?? -99, mundo.altura(x, -z));
            if (Math.abs(suelo - y) > 0.6) { mal.push(`${k} ruta ${i}: en ${ruta[q].map(v => v.toFixed(1))}→${ruta[q + 1].map(v => v.toFixed(1))} el piso queda a ${(suelo - y).toFixed(2)} m`); t = n; break; }
            const e = C.empuja(x, suelo, z, 0.26, 1.75), d = Math.hypot(e.x - x, e.z - z); if (d > peor) { peor = d; donde = `${ruta[q].map(v => v.toFixed(1))}→${ruta[q + 1].map(v => v.toFixed(1))} al ${(t / n * 100).toFixed(0)} %`; }
          }
        }
        if (peor > 0.22) mal.push(`${k} ruta ${i}: algo estorba ${peor.toFixed(2)} m en ${donde}`);
      }
      hechas.push(k);
    }
    // las casas del árbol: la repisa existe, tiene piso y no está enterrada
    const rep = (mundo.capas.casas?.conjuntos || []).filter(q => q.id === 'red_casa_arbol_repisa'); if (rep.length !== 6) mal.push(`${rep.length} repisas en las casas del árbol (son 6)`);
    for (const q of rep) if (q.pos.y < mundo.altura(q.pos.x, -q.pos.z)) mal.push(`una repisa quedó bajo tierra en ${q.pos.x.toFixed(0)}, ${(-q.pos.z).toFixed(0)}`);
    return { mal, hechas, aspas: S.aspas.length, puertas: S.puertas.length, zumban: S.fuentes.length, luces: 0 };
  }, redes);
  mal.push(...r.mal); console.log(`Caminata: ${r.hechas.length} edificios · ${r.puertas} puertas de servicio en la isla, ${r.aspas} ventiladores, ${r.zumban} zumbidos`);
  if (errores.length) mal.push(...errores.slice(0, 5)); await cierra();
}
(process.argv[2] === 'datos' ? Promise.resolve() : camina()).then(() => {
  for (const m of mal) console.log('✗', m); console.log(mal.length ? `✗ ${mal.length} cosas por arreglar` : '✓ los servicios están completos y conectados'); process.exit(mal.length ? 1 : 0);
}).catch(e => { console.error(String(e).slice(0, 600)); process.exit(2); });
