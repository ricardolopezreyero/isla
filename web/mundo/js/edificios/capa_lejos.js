// RLR · Isla La Encantada — Ricardo López Reyero
// Los edificios que no se alcanzan a pie en el primer minuto (villas, spa, restaurante… según dónde se aparezca). Son los mismos de
// capa_edificios.js, con su mismo código: sólo llegan después de abrir el telón, para entrar rápido. Con ellos llegan las azoteas y las máquinas
// de todos los edificios (modelos servicio_*, de herramientas/estudio/azoteas.py).
import { montaPiezas } from './capa_edificios.js';
export async function monta(mundo) {
  const lejos = await montaPiezas(mundo, p => !mundo.cerca(p.e, p.n), { servicios: true });
  const resto = await montaPiezas(mundo, p => mundo.cerca(p.e, p.n), { entra: mundo.comienzo, resto: true });        // lo de cerca que al entrar no se alcanzaba a ver: camarotes, muebles…
  return { sembrados: [...lejos.sembrados, ...resto.sembrados], actualiza(dt, t) { lejos.actualiza(dt, t); resto.actualiza(dt, t); } };
}
