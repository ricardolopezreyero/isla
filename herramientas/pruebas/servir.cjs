// RLR · Isla La Encantada — Ricardo López Reyero
// Contratar, en la isla de verdad: lo que se pide en la hoja llega a la mesa de junto (o se guarda y llega al acercarse), los letreros dicen el precio, pedir «otro igual» queda apuntado,
// junto a cada villa, cuarto, yate y suite sale su tarjeta con precio, e «Ir ahí» deja a la persona de pie frente a cada uno.
//   node herramientas/pruebas/servir.cjs            no dibuja (≈ 2 min)
const { abre } = require('./navegador.cjs');
const _RLR = 'Ricardo López Reyero';
(async () => {
  const { pagina, cierra, errores } = await abre({ consulta: 'solo=terreno,edificios,lejos,playa,caminos,objetos,yo,platillos,bebidas&calidad=media&hora=13&plaza=0', ancho: 64, alto: 48, tope: 900000, ui: 1 });
  const falla = await pagina.evaluate('window.__error'); if (falla) throw new Error(falla);
  const r = await pagina.evaluate(async () => {
    const nada = () => mundo.camara.updateMatrixWorld(); mundo.renderer.render = nada; if (mundo.revelado) mundo.revelado.dibuja = nada; mundo.corre(false); localStorage.removeItem('isla-compras'); localStorage.removeItem('isla-por-servir');
    const { capas: { platillos: P, bebidas: B, objetos: O }, contrata: C, jugador: j, THREE: { Vector3: V } } = mundo, mal = [], dice = (ok, t) => ok || mal.push(t), ya = t => new Promise(r => setTimeout(r, t)), dt = 0.1, H = C.hoja;
    const pasa = async seg => { for (let i = 0, n = Math.ceil(seg / dt); i < n; i++) { mundo.paso(dt); if (i % 20 === 19) await ya(0); } }, una = clave => { let q = null; O.todos(x => { if (!q && x.clave.startsWith(clave)) q = x; }); return q; };
    const ve = async m => { const p = new V(0, 0, 0.55).applyMatrix4(m); j.libre = false; j.velY = 0; j.pos.set(p.x, p.y - 0.75, p.z); j.pos.y = j._suelo(p.x, p.z, p.y); await pasa(0.8); for (let k = 0; k < 400 && P.estado().armado !== 2; k++) { await ya(40); await pasa(0.4); } await pasa(1.5); };
    const compra = async id => { await C.abre(id); H.querySelector('button.pr-va').click(); for (let k = 0; k < 100 && !H.querySelector('.pr-recibo'); k++) await ya(30); return H.innerText; }, apuntadas = () => C.cuenta.pendientes.map(x => x.articulo); document.querySelector('.ayuda button')?.click(); mundo.viaja = async p => j.coloca(p.e, p.n, p.rumbo, p.h, p.alto);

    // 1 · Lejos de todo: se guarda
    j.coloca(-300, -300, 0); await pasa(1); dice(/Te lo guardamos/.test(await compra('c_ramen')), 'lejos de una mesa no dijo que lo guardaba'); await compra('b_mojito'); mundo.hoja(null); dice(C.porServir === 2, `guardó ${C.porServir} de 2`);
    // 2 · Junto a una mesa: llega
    const casa = una('puesto_servido.B'); await ve(casa.m); for (let k = 0; k < 40 && C.porServir; k++) { await pasa(1); j.rumbo += Math.PI / 20; } const llega = async (capa, que, seg = 90) => { for (let k = 0; k < seg; k++) { for (const s of capa.sitios.values()) if (s.que === que && s.h && s.c?.estado === 'servido' && s.pos.distanceTo(j.pos) < 5) return s; await pasa(1); if (k % 8 === 7) j.rumbo += Math.PI; } return null; };
    dice(!C.porServir, `junto a la mesa siguen guardados ${C.porServir}`); dice(await llega(P, 'ramen'), 'el ramen guardado no llegó a la mesa'); dice(await llega(B, 'mojito'), 'el mojito guardado no llegó a la mesa');
    dice(/Ya te lo están preparando/.test(await compra('c_pizza_lena')), 'en la mesa no dijo que ya viene'); mundo.hoja(null); dice(await llega(P, 'pizza_lena'), 'la pizza no llegó');
    // 3 · Otro igual: letrero con precio y queda apuntado
    const v = [...B.sitios.values()].find(s => s.que === 'mojito' && s.h); if (v) { const n = apuntadas().length; for (let k = 0; k < 20 && v.c.estado === 'servido'; k++) { if (v.c.t < 0) B.consumos.toma(v.c); await pasa(1); } const t = v.it.texto() || ''; dice(/Pedir otro igual · \$\d+, hoy gratis/.test(t), `el letrero dice «${t}»`); v.it.accion(); await ya(300); dice(apuntadas().length === n + 1 && apuntadas().at(-1) === 'b_mojito', 'pedir otro igual no quedó apuntado'); }
    dice(apuntadas().slice(0, 3).join() === 'c_ramen,b_mojito,c_pizza_lena', 'apuntó ' + apuntadas());
    // 4 · La tarjeta y el lugar de cada cosa
    const D = (await import('/mundo/js/nucleo/datos.js')).D, { lugarDe } = await import('/mundo/js/nucleo/lugares.js'), { catalogo } = await import('/mundo/js/nucleo/precios.js'), c = await catalogo(), lugares = c.articulos.filter(a => a.cupo), cae = []; let n = 0;
    for (const a of lugares) {
      const p = D.piezas.find(x => x.id === a.id); if (!p) { mal.push(`${a.id} no está en el plano`); continue; } const l = lugarDe(p); j.coloca(l.e, l.n, l.rumbo, l.h, l.alto); await pasa(0.6); const t = document.querySelector('.tarjeta'), d = Math.hypot(j.pos.x - l.e, -j.pos.z - l.n), mar = j.pos.y < 0.3 && !a.id.startsWith('yate');      // sus muelles son de la capa del mar, que aquí no se abre
      if (d > 2.5 || mar) cae.push(`${a.id} (se movió ${d.toFixed(1)} m, piso ${j.pos.y.toFixed(1)})`); if (t.classList.contains('oculto') || !t.textContent.includes('Hoy gratis') || !t.querySelector('button')) { cae.push(`${a.id} sin tarjeta con precio: «${t.textContent.slice(0, 60)}»`); continue; } t.querySelector('button').click(); await ya(0); if (H.querySelector('h2').textContent !== a.nombre) cae.push(`${a.id} abre ${H.querySelector('h2').textContent}`); mundo.hoja(null); n++;
    }
    if (cae.length) mal.push(`${cae.length} lugares mal: ${cae.slice(0, 8).join(' · ')}`); return { mal, n, total: lugares.length, apuntadas: apuntadas() };
  });
  await cierra(); for (const e of errores) r.mal.push('error: ' + e); console.log(`${r.n} de ${r.total} lugares con su tarjeta y su precio · apuntado: ${r.apuntadas.join(', ')}`); for (const m of r.mal) console.log('✗ ' + m); console.log(r.mal.length ? 'MAL' : '✓ todo bien'); process.exit(r.mal.length ? 1 : 0);
})().catch(e => { console.error('✗', e); process.exit(1); });
