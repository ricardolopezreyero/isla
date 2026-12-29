// RLR · Isla La Encantada — Ricardo López Reyero
// Cosas que el visitante y un habitante hacen juntos sin moverse de ahí: brindar, bailar, chocarla, una foto, un abrazo, cantar, un secreto…
// Se piden con un botón o diciéndolo («¿bailamos?», «chócala», «cuéntame un chiste») y contesta cada quien según su manera de ser.
// Para agregar una: un renglón en JUNTOS. `pide` cómo se reconoce · `gesto` qué hace (gestos.js; varios = uno tras otro) · `dice` qué contesta ·
// `serio` lo que contesta quien es formal, reservado o gruñón · `cuando(hora, lugar)` si no siempre viene al caso · `amistad` turnos de plática que pide antes.
const noche = h => h >= 19.2 || h < 5, tarde = h => h >= 17 && h < 19.6, playa = l => l === 'playa' || l === 'mirador' || l === 'marina';
export const JUNTOS = {
  brindar: { boton: 'Brindemos', pide: /\b(brind[ae]mos|un brindis|salud(?! p))\b|^¡?salud[.!]*$/i, gesto: ['brinda_todos:4', 'bebe'], dice: ['¡Salud! Por este ratito.', '¡Salud! Por que se repita.', 'Por ti, y por el mar que nos juntó. ¡Salud!'], serio: ['Salud. Por la buena compañía.'], cuando: h => h > 12 || h < 3 },
  bailar: { boton: '¿Bailamos?', pide: /\b(bailamos|baila conmigo|vamos a bailar|bailar conmigo|baila)\b/i, gesto: ['baila_salsa:7', 'reverencia'], dice: ['¡Vas! Tú marca el paso y yo te sigo.', '¡Por fin alguien lo dice! Un, dos, tres…', 'Con mucho gusto. No me sueltes en la vuelta.'], serio: ['Hace años que no bailo… pero va. Despacito.'], amistad: 1, cuando: (h, l) => noche(h) || tarde(h) || l === 'playa' },
  chocarla: { boton: '¡Chócala!', pide: /\b(ch[oó]cala|dame (esos )?cinco|choca (la|el))\b/i, gesto: ['choca_mano', 'rie'], dice: ['¡Eso!', '¡Ahí está! Con ganas.', '¡Y otra para la buena suerte!'], serio: ['Va. Pero sólo una.'] },
  puno: { pide: /\b(pu[ñn]ito|choque de pu[ñn]os?)\b/i, gesto: ['choca_puno', 'asiente'], dice: ['¡Pum! Ya somos equipo.', '¡Bien ahí!'], serio: ['Mmm… está bien. Pum.'] },
  foto: { boton: '¿Una foto?', pide: /\b(una? (foto|selfie)|t[oó]mate una|foto (juntos|conmigo))\b/i, gesto: ['selfie:5', 'pulgar_arriba'], dice: ['¡Acércate! Una, dos… ¡tres! Salimos guapísimos.', 'A ver, con el mar atrás. ¡Listo! Ésa la enmarco.', 'Sonríe… ¡ya! Quedó preciosa.'], serio: ['Una, y sin hacer caras. …Bueno, ésa salió muy bien.'] },
  abrazo: { boton: 'Un abrazo', pide: /\b(un abrazo|abr[aá]zame|te doy un abrazo)\b/i, gesto: ['abraza', 'mano_corazon'], dice: ['Ven acá. ¡Qué falta hacía!', 'Claro que sí. De los apretados.'], serio: ['No soy de abrazos… pero éste sí te lo acepto.'], amistad: 4 },
  cantar: { boton: 'Canta algo', pide: /\b(canta(me)?|una canci[oó]n|cantamos)\b/i, gesto: ['canta:7', 'reverencia'], dice: ['♪ Isla que me encantas, no me dejes ir… ♪ ¡Gracias, gracias!', '♪ La luna se bañaba y el mar la acompañó… ♪ Me sé nada más esa parte.', '♪ Si el sol se va temprano, que me espere la marea… ♪ ¿Y? ¿Afino o no afino?'], serio: ['♪ Mmm mmm mmm… ♪ Hasta ahí. No le digas a nadie que canté.'], amistad: 1 },
  chiste: { boton: 'Cuéntame un chiste', pide: /\b(un chiste|hazme re[ií]r|algo chistoso)\b/i, gesto: ['te_cuento:4', 'carcajada'], dice: ['¿Qué le dijo una ola a otra? Nada: nomás se saludaron.', '¿Por qué el cangrejo nunca presta? Porque es muy agarrado.', '¿Qué hace un pez en la biblioteca? Nada.', '¿Sabes por qué la palmera nunca se pierde? Porque siempre está plantada.'], serio: ['¿Qué hace un pez? Nada. …Es el único que me sé.'] },
  secreto: { boton: 'Cuéntame un secreto', pide: /\b(un secreto|cu[eé]ntame algo que nadie)\b/i, gesto: ['susurra:4', 'shh'], dice: ['Ven, acércate. El mejor cielo se ve desde el mirador, y casi nadie sube a las seis de la mañana.', 'Que no salga de aquí: si pides el postre primero, no te dicen nada.', 'Hay una palmera en la playa que da sombra justo a la hora buena. No te digo cuál… búscala.'], serio: ['Un secreto… Que hoy me caíste bien. Shh.'], amistad: 2 },
  estirarse: { boton: 'Vamos a estirarnos', pide: /\b(estir(arnos|emos|ate)|hacer ejercicio|un estir[oó]n)\b/i, gesto: ['se_estira', 'estira_cuello', 'estira_pierna'], dice: ['¡Arriba los brazos! Ahora respira… ¡y ya valió por hoy!', 'Va. Primero el cuello, luego la espalda. ¡Qué rico!'], serio: ['Buena idea, que la espalda ya me reclamaba.'], cuando: h => h >= 5 && h < 12 },
  respirar: { boton: 'Respiremos tantito', pide: /\b(respir(a|emos|ar) (conmigo|tantito|juntos|hondo)|medit(ar|emos))\b/i, gesto: ['respira_hondo:6', 'namaste'], dice: ['Cierra los ojos. Entra el aire con la ola… y sale con la ola. Otra vez.', 'Cuenta conmigo: cuatro para adentro, cuatro para afuera. ¿Ya oíste el mar?'], amistad: 1 },
  estrellas: { boton: 'Ver las estrellas', pide: /^¿?(ver|veamos|mira) (las estrellas|la luna)/i, gesto: ['senala_cielo:5', 'mira_arriba'], dice: ['Mira para allá. Ésa que no parpadea es un planeta; las demás nomás están presumiendo.', '¿Ves esas tres seguiditas? En mi casa les decíamos «las tres amigas».'], cuando: noche },
  mar: { boton: 'Ver el mar', pide: /^¿?(ver|veamos|mira) el (mar|atardecer)/i, gesto: ['a_ver_el_mar:8', 'suspira'], dice: ['Shh… quédate tantito. Mira cómo cambia de color.', 'Aquí me puedo quedar horas. Ahorita, contigo, un rato más.'], cuando: (h, l) => playa(l) || tarde(h) },
  aplauso: { pide: /\b(un aplauso|apl[aá]udeme|cumplo a[ñn]os|es mi cumplea[ñn]os)\b/i, gesto: ['aplaude:4', 'celebra'], dice: ['¡Bravo! ¡Bravo! ¡Que se oiga hasta el volcán!', '¡Eeeso! Un aplauso bien merecido.'], serio: ['Un aplauso, claro que sí. Te lo ganaste.'] },
  corazon: { pide: /\b(te quiero|hazme un coraz[oó]n|me caes (muy )?bien)\b/i, gesto: ['corazon:3', 'se_enternece'], dice: ['¡Ay! Tú también me caes de maravilla.', 'Me vas a hacer sonrojar. Igualmente, de corazón.'], serio: ['…Igualmente. Y mira que no se lo digo a cualquiera.'] },
  presume: { pide: /\b(tu mejor pose|posa para m[ií]|modela)\b/i, gesto: ['manos_cintura:3', 'manda_beso'], dice: ['¿Así? ¿O de perfil? Los dos son buenos.', 'Me agarraste en mi mejor ángulo.'], serio: ['Ésta es mi única pose. Así salgo en todas.'] },
};
const SERIO = /^(form|rese|gruñ|cans)/, sin = s => { const [n, d] = s.split(':'); return { n, dura: d ? +d : undefined }; };
/** ¿Le pidió hacer algo juntos? Devuelve el nombre, o null. Sólo frases cortas: en una plática larga, «salud» es otra cosa. */
export function queHacemos(texto) { if (texto.length > 60) return null; for (const k in JUNTOS) if (JUNTOS[k].pide.test(texto)) return k; return null; }
/** Qué contesta esa persona. `vez` cambia para no repetir. */
export function contesta(k, p, vez) { const J = JUNTOS[k], l = J.serio && SERIO.test(p.caracter || '') ? J.serio : J.dice; return l[(p.id + vez) % l.length]; }
/** Los gestos, en orden: [{ n, dura }]. */
export const pasos = k => JUNTOS[k].gesto.map(sin);
/** ¿Hay que estar de pie para hacerlo? */
export const deParado = k => /baila|abraza|reverencia|a_ver|estira_pierna|celebra/.test(JUNTOS[k].gesto.join());
/** Hasta `cuantas` ideas que vengan al caso, distintas cada vez: [{ k, boton }]. */
export function ideas(hora, lugar, turnos, vez, cuantas = 2) {
  const l = Object.keys(JUNTOS).filter(k => { const J = JUNTOS[k]; return J.boton && turnos >= (J.amistad || 0) && (!J.cuando || J.cuando(hora, lugar)); }), s = [];
  for (let i = 0; i < Math.min(cuantas, l.length); i++) { const k = l[(vez * 5 + i * 3) % l.length]; if (!s.some(x => x.k === k)) s.push({ k, boton: JUNTOS[k].boton }); }
  return s;
}
