// Linguaggio semplice: nomi e frasi comprensibili per ogni misura, e scelta automatica degli angoli chiave.

export const CONF_WORD = { alta: 'misura sicura', media: 'misura incerta', bassa: 'non misurabile' };
export const VIEW_WORD = { sagittale: 'Vista di lato', frontale: 'Vista di fronte', obliqua: 'Vista di tre quarti' };

/** gamba di spinta = quella con il ginocchio più disteso; l'altra è la gamba davanti */
export function pushLeg(M) {
  return (M.kneeL?.value ?? 999) <= (M.kneeR?.value ?? 999) ? 'L' : 'R';
}
/** vista di fronte: gamba in appoggio = quella con FPPA interpretabile */
function stanceLeg(M) {
  if (M.fppaL?.conf !== 'bassa') return 'L';
  if (M.fppaR?.conf !== 'bassa') return 'R';
  return 'L';
}

/** i 4-5 angoli più importanti, scelti dall'app */
export function keyAngles(mm) {
  if (!mm) return [];
  const M = mm.M;
  if (mm.view === 'frontale') {
    return ['shoulders', 'pelvis', 'trunkLat', `fppa${stanceLeg(M)}`].filter((k) => M[k]);
  }
  const p = pushLeg(M), f = p === 'L' ? 'R' : 'L';
  return ['trunkH', `bodyLine${p}`, `hip${p}`, `knee${p}`, `tibia${f}`].filter((k) => M[k]);
}

function role(key, M) {
  const side = /[LR]$/.test(key) ? key.slice(-1) : null;
  if (!side || !M?.kneeL) return '';
  return side === pushLeg(M) ? 'di spinta' : 'davanti';
}

/** nome breve (per le etichette sulla foto) e nome completo (per le schede) */
export function plainName(key, M) {
  const base = key.replace(/[LR]$/, '');
  const r = role(key, M);
  const leg = r ? ` ${r}` : '';
  const names = {
    trunkH: ['BUSTO', 'Busto rispetto al terreno'],
    trunk: ['BUSTO', 'Busto rispetto alla verticale'],
    head: ['TESTA', 'Testa rispetto al busto'],
    bodyLine: ['LINEA DEL CORPO', 'Linea del corpo, dal piede alle spalle'],
    hip: [`ANCA${leg.toUpperCase()}`, `Anca della gamba${leg}`],
    thigh: [`COSCIA${leg.toUpperCase()}`, `Coscia della gamba${leg}`],
    knee: [`GINOCCHIO${leg.toUpperCase()}`, `Ginocchio della gamba${leg}`],
    ankle: [`CAVIGLIA${leg.toUpperCase()}`, `Caviglia della gamba${leg}`],
    tibia: [`TIBIA${leg.toUpperCase()}`, `Tibia della gamba${leg}`],
    elbow: ['GOMITO', 'Gomito'],
    shoulder: ['BRACCIO', 'Braccio rispetto al busto'],
    pelvis: ['BACINO', 'Bacino'],
    shoulders: ['SPALLE', 'Spalle'],
    trunkLat: ['BUSTO', 'Busto visto di fronte'],
    headTilt: ['TESTA', 'Testa'],
    fppa: [`GINOCCHIO ${key.endsWith('L') ? 'SX' : 'DX'}`, `Ginocchio ${key.endsWith('L') ? 'sinistro' : 'destro'}`],
  };
  const n = names[base];
  return n ? { short: n[0], full: n[1] } : { short: key.toUpperCase(), full: key };
}

const words = (h) => (h || '').replace(/\bsx\b/g, 'sinistra').replace(/\bdx\b/g, 'destra');

/** cosa significa il numero, in parole semplici (per le schede) */
export function plainMeaning(key, m) {
  const base = key.replace(/[LR]$/, '');
  if (!m || m.conf === 'bassa') return 'non si vede abbastanza bene';
  const pos = m.value >= 0;
  switch (base) {
    case 'trunkH': return 'inclinazione dal terreno';
    case 'trunk': return 'inclinazione dalla verticale';
    case 'bodyLine': return 'inclinazione dal terreno';
    case 'hip': return pos ? 'ancora piegata' : 'distesa oltre il busto';
    case 'knee': return m.value < 10 ? 'quasi disteso' : 'ancora piegato';
    case 'ankle': return pos ? 'punta verso l\'alto' : 'punta verso il basso';
    case 'tibia': return pos ? 'inclinata in avanti' : 'inclinata indietro';
    case 'thigh': return pos ? 'in avanti' : 'indietro';
    case 'head': return pos ? 'piegata in avanti' : 'tirata indietro';
    case 'pelvis': case 'shoulders': case 'headTilt': return words(m.hint) || 'inclinazione';
    case 'trunkLat': return 'piegato di lato';
    case 'fppa': return pos ? 'cade verso l\'interno' : 'va verso l\'esterno';
    default: return '';
  }
}

/** frase completa per i sottotitoli del video */
export function plainSentence(key, m, M) {
  if (!m) return '';
  const { full } = plainName(key, M);
  if (m.conf === 'bassa') return `${full}: qui non si vede abbastanza bene per misurarlo.`;
  const v = Math.abs(m.value).toFixed(0);
  const base = key.replace(/[LR]$/, '');
  const pos = m.value >= 0;
  const unsure = m.conf === 'media' ? ' Misura incerta.' : '';
  let s;
  switch (base) {
    case 'trunkH': s = `Il busto è inclinato a ${v}° dal terreno.`; break;
    case 'trunk': s = `Il busto è inclinato di ${v}° dalla verticale.`; break;
    case 'bodyLine': s = `La linea del corpo, dal piede alle spalle, è a ${v}° dal terreno.`; break;
    case 'hip': s = pos ? `${full}: ancora piegata di ${v}°.` : `${full}: distesa di ${v}° oltre la linea del busto.`; break;
    case 'knee': s = m.value < 10 ? `${full}: quasi disteso, piegato solo di ${v}°.` : `${full}: ancora piegato di ${v}°.`; break;
    case 'ankle': s = `${full}: punta del piede verso ${pos ? 'l\'alto' : 'il basso'} di ${v}°. È la misura meno precisa.`; break;
    case 'tibia': s = `${full}: inclinata ${pos ? 'in avanti' : 'indietro'} di ${v}°.`; break;
    case 'head': s = `La testa è ${pos ? 'piegata in avanti' : 'tirata indietro'} di ${v}° rispetto al busto.`; break;
    case 'pelvis': s = `Il bacino è inclinato di ${v}°: ${words(m.hint)}.`; break;
    case 'shoulders': s = `Le spalle sono inclinate di ${v}°: ${words(m.hint)}.`; break;
    case 'trunkLat': s = `Il busto è piegato di lato di ${v}°.`; break;
    case 'fppa': s = `${full}: ${pos ? 'cade verso l\'interno' : 'va verso l\'esterno'} di ${v}°.`; break;
    default: s = `${full}: ${v}°.`;
  }
  return s + unsure;
}
