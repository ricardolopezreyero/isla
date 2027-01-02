// RLR · Isla La Encantada — Ricardo López Reyero
// La primera vez en celular: sin pantalla de texto, con dos dedos dibujados (caminar y mirar) que se van al hacer cada cosa, y que no vuelven a salir.
//   ISLA_GPU=1 node herramientas/pruebas/pasos.cjs [carpeta de fotos]        (≈ 40 s en la Mac)
const { abre } = require('./navegador.cjs'), fs = require('fs');
const _RLR = 'Ricardo López Reyero', dir = process.argv[2]; if (dir) fs.mkdirSync(dir, { recursive: true });
(async () => {
  const { pagina: p, cierra, errores } = await abre({ consulta: 'calidad=baja&pasos=1&conui=1&lugar=llegada', movil: true, ancho: 390, alto: 664, pronto: true, ui: 1, tope: 200000 }), mal = [], dice = (ok, t) => { if (!ok) mal.push(t); console.log(ok ? '✓' : '✗', t); };
  const ve = s => p.evaluate(s => { const e = document.querySelector(s); return !!e && getComputedStyle(e).visibility !== 'hidden' && +getComputedStyle(e).opacity > 0.5 && e.getBoundingClientRect().width > 0; }, s), foto = n => dir && p.screenshot({ path: `${dir}/${n}.jpg`, type: 'jpeg', quality: 88 });
  await p.waitForSelector('.pasos.sale', { timeout: 60000 }); await p.waitForTimeout(1200); dice(!(await ve('.ayuda')), 'no hay pantalla de texto'); dice(await ve('.pasos') && await ve('.paso.camina') && await ve('.paso.mira'), 'se ven los dos dedos'); dice(await p.evaluate(() => { const [a, b] = ['camina', 'mira'].map(c => document.querySelector('.paso.' + c).getBoundingClientRect()); return a.right < innerWidth / 2 && b.left > innerWidth / 2 && Math.abs(a.top - b.top) < 30; }), 'uno a cada lado'); await foto('pasos_1');
  const toca = (t, x, y) => p.evaluate(([t, x, y]) => { const d = document.getElementById('lienzo'), q = new Touch({ identifier: 7, target: d, clientX: x, clientY: y }); d.dispatchEvent(new TouchEvent(t, { changedTouches: [q], touches: t === 'touchend' ? [] : [q], cancelable: true, bubbles: true })); }, [t, x, y]);
  const arrastra = async (x, y, dx, dy, ms) => { await toca('touchstart', x, y); for (let i = 1; i <= 8; i++) { await toca('touchmove', x + dx * i / 8, y + dy * i / 8); await p.waitForTimeout(ms / 8); } await toca('touchend', x + dx, y + dy); await p.waitForTimeout(700); };
  await arrastra(90, 480, 0, -58, 3000); dice(await p.evaluate(() => document.querySelector('.paso.camina')?.classList.contains('ya')), 'al caminar se va el de la izquierda'); await foto('pasos_2');
  await arrastra(300, 400, -120, 0, 900); await p.waitForTimeout(1200); dice(!(await p.$('.pasos')) && await p.evaluate(() => localStorage.getItem('isla-pasos')) === '1', 'al mirar se va el otro, y no vuelven'); await foto('pasos_3');
  dice(!errores.length, 'sin errores ' + errores.slice(0, 2)); await cierra(); process.exit(mal.length ? 1 : 0);
})().catch(e => { console.error(String(e).slice(0, 400)); process.exit(1); });
