// RLR · Isla La Encantada — Ricardo López Reyero
// La mitad «lugares» de herramientas/fotos_precios.cjs: retrata cada villa, cada ala del hotel y cada yate. No se corre sola.
// Cada uno con el sol de su lado: los que miran al oriente, en la mañana; los que miran al poniente, en la tarde. Sin gente.
const _RLR = 'Ricardo López Reyero';
module.exports = async ({ lista, guarda, abre, ANCHO, ALTO }) => {
  const { pagina, cierra } = await abre({ consulta: 'calidad=media&captura=1&sin=gente,charla,entre_ellos,rondas,sonido,platillos,bebidas,usos,buceo,visitantes,cuevas,arrecife,fauna,yo,arte&hora=17&cam=0,-1500,30,0,0', ancho: 64, alto: 48, tope: 900000 });      // chiquita mientras abre: sin tarjeta de video, dibujar en grande tarda minutos
  const t0 = Date.now(), va = () => ((Date.now() - t0) / 1000).toFixed(0) + ' s'; await pagina.setViewportSize({ width: ANCHO, height: ALTO }); console.log('abierta');
  await pagina.evaluate(otra => {
    mundo.corre(false); const j = mundo.jugador, ya = t => new Promise(r => setTimeout(r, t)), G = Math.PI / 180;
    // [metros hacia el frente, metros de lado, altura sobre el piso, a qué altura mira, campo de vista]
    const TOMA = { villa: [28, 12, 8.5, 2.2, 47], ala: [38, 22, 12, 8.5, 54], yate: [37, 23, 8.5, 4.4, 45] }; if (otra) TOMA.villa = TOMA.ala = otra;
    window.retrata = async (id, i, pasos) => {
      const p = mundo.D.piezas.find(x => x.id === id), [f, l, alto, mira, fov] = TOMA[p.tipo.split('_')[0]], a = p.mira * G, lado = (i % 2 ? 1 : -1) * l, oriente = Math.sin(a) > 0, h0 = p.h ?? 0;
      const e = p.e + Math.sin(a) * f + Math.cos(a) * lado, n = p.n + Math.cos(a) * f - Math.sin(a) * lado, piso = Math.max(0, mundo.altura(e, n)), y = Math.max(h0 + alto, piso + 3), d = Math.hypot(f, l);
      mundo.amb.fijaHora(oriente ? 8.6 : 17.4); j.libre = true; j.pos.set(e, y, -n); j.rumbo = Math.atan2(p.e - e, p.n - n); j.incl = Math.atan2(h0 + mira - y, d); mundo.camara.fov = fov; mundo.camara.updateProjectionMatrix(); j._camara(true);
      mundo.ciego = true; for (let k = 0; k < pasos; k++) { mundo.paso(0.12); await ya(60); } mundo.ciego = false; mundo.paso(0.02); mundo.paso(0.02); return { e: Math.round(e), n: Math.round(n), y: +y.toFixed(1), h0 };
    };
  }, process.env.TOMA ? JSON.parse(process.env.TOMA) : null);                // TOMA='[21,4,9,2.4,58]': otra toma, para la que de los dos lados quede tapada
  // OTRO=1: también desde el otro lado, en <id>~.webp, para escoger el que no tape una palma
  for (const a of lista) for (const otro of process.env.OTRO ? [0, 1] : [0]) { const i = +a.id.split('_')[1] || 1, r = await pagina.evaluate(x => retrata(...x), [a.id, i + otro, otro ? 9 : 20]); console.log(a.id, await guarda(pagina, a.id + (otro ? '~' : ''), 0.78), 'KB', va(), JSON.stringify(r)); }
  await cierra();
};
