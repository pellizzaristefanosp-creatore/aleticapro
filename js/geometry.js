// Geometria di ogni angolo (vertice, riferimento, segmento misurato): usata dalla grafica sulla foto e dal Reel.
import * as B from './biomech.js';

const add = (a, b) => ({ x: a.x + b.x, y: a.y + b.y });
const sub = (a, b) => ({ x: a.x - b.x, y: a.y - b.y });
const mul = (a, k) => ({ x: a.x * k, y: a.y * k });
const len = (a) => Math.hypot(a.x, a.y);
const ext = (from, through, k) => add(through, mul(sub(through, from), k));

/** vertice, raggio di riferimento (a), segmento misurato (c) e linee extra per ogni metrica */
export function geometry(key, P, M, view, groundRad = 0) {
  const side = /[LR]$/.test(key) ? key.slice(-1) : null;
  const base = side ? key.slice(0, -1) : key;
  const s = side ? B.SIDE[side] : null;
  const dir = M.meta?.dir || 1;
  const F = B.frame(groundRad, view === 'frontale' ? 1 : dir);
  const sh = M.meta?.sh || B.mid(P[11], P[12]);
  const hip = M.meta?.hip || B.mid(P[23], P[24]);
  const g = (k) => P[s[k]];
  const up = F.up, down = mul(F.up, -1);
  switch (base) {
    case 'trunk': { const L = len(sub(sh, hip)); return { v: hip, a: add(hip, mul(up, L)), c: sh, ref: 'dashed' }; }
    case 'trunkH': { const L = len(sub(sh, hip)); const sg = Math.sign((sh.x - hip.x) * F.g.x + (sh.y - hip.y) * F.g.y) || 1; return { v: hip, a: add(hip, mul(F.g, L * sg)), c: sh, ref: 'dashed' }; }
    case 'head': { const ear = P[B.SIDE[M.meta?.near || 'L'].ear]; return { v: sh, a: ext(hip, sh, 0.4), c: ear, ref: 'dashed' }; }
    case 'hip': return { v: g('hip'), a: ext(sh, g('hip'), 0.5), c: g('kn'), ref: 'dashed', extra: [[sh, g('hip')]] };
    case 'thigh': { const L = len(sub(g('kn'), g('hip'))); return { v: g('hip'), a: add(g('hip'), mul(down, L)), c: g('kn'), ref: 'dashed' }; }
    case 'knee': return { v: g('kn'), a: ext(g('hip'), g('kn'), 0.5), c: g('an'), ref: 'dashed', extra: [[g('hip'), g('kn')]] };
    case 'ankle': { const fd = sub(g('toe'), g('heel')); return { v: g('an'), a: add(g('an'), fd), c: g('kn'), ref: 'dashed', extra: [[g('heel'), g('toe')]], abs: true }; }
    case 'tibia': { const L = len(sub(g('kn'), g('an'))); return { v: g('an'), a: add(g('an'), mul(up, L * 1.05)), c: g('kn'), ref: 'vertical' }; }
    case 'elbow': return { v: g('el'), a: g('sh'), c: g('wr'), ref: 'solid' };
    case 'bodyLine': {
      const fp = B.footPoint(P, s, F); const L = len(sub(sh, fp));
      const sg = Math.sign((sh.x - fp.x) * F.g.x + (sh.y - fp.y) * F.g.y) || 1;
      return { v: fp, a: add(fp, mul(F.g, L * 0.8 * sg)), c: sh, ref: 'horizontal' };
    }
    case 'pelvis': case 'shoulders': case 'headTilt': {
      const [i, j] = base === 'pelvis' ? [23, 24] : base === 'shoulders' ? [11, 12] : [7, 8];
      const a = P[i], b = P[j]; const right = a.x > b.x ? a : b; const left = a.x > b.x ? b : a;
      const L = len(sub(right, left));
      return { v: left, a: add(left, mul(F.g, L * 1.2)), c: right, ref: 'horizontal' };
    }
    case 'trunkLat': { const L = len(sub(sh, hip)); return { v: hip, a: add(hip, mul(up, L)), c: sh, ref: 'dashed' }; }
    case 'fppa': return { v: g('kn'), a: ext(g('hip'), g('kn'), 0.5), c: g('an'), ref: 'dashed', extra: [[g('hip'), g('kn')]], abs: true };
    default: return null;
  }
}

