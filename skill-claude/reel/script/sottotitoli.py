#!/usr/bin/env python3
"""Sottotitoli a tempo, parola per parola.

Uso: python3 sottotitoli.py <cartella-progetto> [--parole-per-gruppo 3] [--accento "#FFD84D"]
Legge   copione.json, tempi.json, assets/voce.wav
Scrive  parole.json (ogni parola con inizio e fine) e compositions/sottotitoli.html

Come funziona: whisper (locale, gratis) trascrive la voce e dà i tempi; il testo mostrato è
sempre quello del copione, non quello capito da whisper. L'allineamento si fa scena per scena,
così un errore di trascrizione non può spostare parole in un'altra scena.
"""
import argparse, difflib, html, json, os, sys

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from comune import cli, normalizza, pronuncia_token  # noqa: E402

FINE_FRASE = (".", "?", "!", ":", ";")
# parole che non devono chiudere un gruppo: vanno con quella dopo
LEGANTI = {"e", "o", "a", "di", "da", "in", "con", "su", "per", "tra", "fra", "il", "lo", "la", "i", "gli",
           "le", "un", "uno", "una", "che", "ma", "se", "non", "del", "della", "dei", "delle", "al", "alla",
           "nel", "nella", "sul", "sulla", "ti", "mi", "si", "ci", "vi", "ne"}


def trascrivi(prog):
    tmp = os.path.join(prog, ".trascrizione")
    os.makedirs(tmp, exist_ok=True)
    r = cli(["transcribe", os.path.join(prog, "assets", "voce.wav"), "--model", "small",
             "--language", "it", "--json", "-d", tmp], cwd=tmp)
    righe = [x for x in r.splitlines() if x.startswith("{") and '"transcriptPath"' in x]
    if not righe:
        sys.exit("trascrizione non riuscita:\n" + r[-2000:])
    path = json.loads(righe[-1])["transcriptPath"]
    d = json.load(open(path))
    return d if isinstance(d, list) else d.get("words", [])


def allinea(mostrate, sentite, t0, t1):
    """mostrate: token del copione; sentite: parole di whisper dentro la scena.
    Restituisce [(token, inizio, fine)]."""
    a = [normalizza(x) for x in mostrate]
    b = [normalizza(w["text"]) for w in sentite]
    tempi = [None] * len(mostrate)
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            for k in range(i2 - i1):
                w = sentite[j1 + k]
                tempi[i1 + k] = (w["start"], w["end"])
        elif op == "replace" and j2 > j1:
            # stesso tratto detto in modo diverso: divido il tempo per numero di lettere
            s, e = sentite[j1]["start"], sentite[j2 - 1]["end"]
            pesi = [max(1, len(a[k])) for k in range(i1, i2)]
            tot, acc = sum(pesi), s
            for k, p in zip(range(i1, i2), pesi):
                fine = acc + (e - s) * p / tot
                tempi[k] = (acc, fine)
                acc = fine
    # parole rimaste senza tempo: le metto tra le vicine, pesate per lunghezza
    i = 0
    while i < len(tempi):
        if tempi[i] is not None:
            i += 1
            continue
        j = i
        while j < len(tempi) and tempi[j] is None:
            j += 1
        s = tempi[i - 1][1] if i > 0 else t0
        e = tempi[j][0] if j < len(tempi) else t1
        if e <= s:
            e = s + 0.12 * (j - i)
        pesi = [max(1, len(a[k])) for k in range(i, j)]
        tot, acc = sum(pesi), s
        for k, p in zip(range(i, j), pesi):
            fine = acc + (e - s) * p / tot
            tempi[k] = (acc, fine)
            acc = fine
        i = j
    out, prima = [], t0 - 0.3
    for tok, (s, e) in zip(mostrate, tempi):
        s = max(s, prima + 0.04)          # mai all'indietro, mai due parole nello stesso istante
        e = max(e, s + 0.1)
        out.append((tok, round(s, 3), round(e, 3)))
        prima = s
    return out


def gruppi(parole, n_max, car_max):
    gs, cur = [], []
    for k, p in enumerate(parole):
        cur.append(p)
        dopo = parole[k + 1] if k + 1 < len(parole) else None
        pausa = (dopo["inizio"] - p["fine"]) if dopo else 9
        lettere = sum(len(x["testo"]) for x in cur) + len(cur) - 1
        prossima = len(dopo["testo"]) + 1 if dopo else 0
        if (p["testo"].endswith(FINE_FRASE) or pausa >= 0.15 or len(cur) >= n_max
                or lettere + prossima > car_max or (dopo and dopo["scena"] != p["scena"])):
            spezza_frase = p["testo"].endswith(FINE_FRASE) or pausa >= 0.15 or (dopo and dopo["scena"] != p["scena"])
            if not spezza_frase and len(cur) > 1 and normalizza(cur[-1]["testo"]) in LEGANTI:
                cur, resto = cur[:-1], [cur[-1]]
            else:
                resto = []
            gs.append(cur)
            cur = resto
    if cur:
        gs.append(cur)
    # una parolina da sola (su, il, di) lampeggia e basta: la attacco al gruppo dopo, se è nella stessa scena
    uniti = []
    for k, g in enumerate(gs):
        if (len(g) == 1 and normalizza(g[0]["testo"]) in LEGANTI and k + 1 < len(gs)
                and gs[k + 1][0]["scena"] == g[0]["scena"] and len(gs[k + 1]) < n_max + 1):
            gs[k + 1] = g + gs[k + 1]
            continue
        uniti.append(g)
    return uniti


def html_sottotitoli(gs, totale, accento, alt, base):
    blocchi, js, chiusura_prec = [], [], 0.0
    for gi, g in enumerate(gs):
        gid = f"sub-g{gi}"
        inizio = max(0.1, g[0]["inizio"] - 0.06)
        if blocchi:  # parte solo dopo che il gruppo prima è sparito
            inizio = max(inizio, chiusura_prec + 0.01)
        fine = g[-1]["fine"] + 0.18
        if gi + 1 < len(gs):
            fine = min(fine, max(0.1, gs[gi + 1][0]["inizio"] - 0.06))
        fine = max(fine, inizio + 0.3)
        if gi + 1 < len(gs):  # mai due gruppi a schermo insieme
            fine = min(fine, max(inizio + 0.12, gs[gi + 1][0]["inizio"] - 0.06))
        spans = " ".join(
            f'<span class="sub-w" id="{gid}-w{wi}">{html.escape(w["testo"])}</span>'
            for wi, w in enumerate(g))
        testo = " ".join(w["testo"] for w in g)
        blocchi.append(f'    <div class="sub-g" id="{gid}" data-testo="{html.escape(testo)}">{spans}</div>')
        entrata = min(0.14, (fine - inizio) * 0.4)
        uscita = min(0.1, (fine - inizio) * 0.3)
        js.append(f'  tl.fromTo("#{gid}", {{opacity: 0, y: 14}}, {{opacity: 1, y: 0, duration: {entrata:.3f}, ease: "power3.out"}}, {inizio:.3f});')
        for wi, w in enumerate(g):
            sel = f"#{gid}-w{wi}"
            acc = 0.08
            if wi + 1 < len(g):
                acc = max(0.02, min(acc, g[wi + 1]["inizio"] - w["inizio"] - 0.01))
            js.append(f'  tl.fromTo("{sel}", {{color: "#FFFFFF", scale: 1}}, {{color: ACCENTO, scale: 1.08, duration: {acc:.3f}, ease: "power2.out"}}, {w["inizio"]:.3f});')
            if wi + 1 < len(g):
                js.append(f'  tl.to("{sel}", {{color: "#FFFFFF", scale: 1, duration: 0.1, ease: "power2.out"}}, {g[wi + 1]["inizio"]:.3f});')
        js.append(f'  tl.to("#{gid}", {{opacity: 0, duration: {uscita - 0.005:.3f}, ease: "power2.in"}}, {fine - uscita:.3f});')
        js.append(f'  tl.set("#{gid}", {{opacity: 0, visibility: "hidden"}}, {fine:.3f});')
        chiusura_prec = fine
    return f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    .sub-g {{
      position: absolute; left: 228px; width: 552px; bottom: {1920 - alt}px;
      text-align: center; opacity: 0; overflow: visible;
      font-family: "Montserrat", sans-serif; font-weight: 900; font-size: {base}px;
      line-height: 1.12; letter-spacing: -0.01em; text-transform: uppercase;
    }}
    .sub-w {{
      display: inline-block; margin: 0 0.12em; color: #FFFFFF; transform-origin: 50% 70%;
      -webkit-text-stroke: 10px rgba(10,10,14,0.92); paint-order: stroke fill;
      text-shadow: 0 6px 18px rgba(0,0,0,0.45);
    }}
  </style>
  <div id="root" data-composition-id="sottotitoli" data-width="1080" data-height="1920">
{chr(10).join(blocchi)}
  </div>
  <script>
  const ACCENTO = "{accento}";
  // ogni gruppo deve stare nella larghezza utile: rimpicciolisco solo quelli troppo lunghi
  document.querySelectorAll("#root .sub-g").forEach((g) => {{
    let size = {base};
    const fit = window.__hyperframes && window.__hyperframes.fitTextFontSize;
    if (fit) {{
      const r = fit(g.dataset.testo.toUpperCase(), {{ fontFamily: "Montserrat", fontWeight: 900, maxWidth: 500 / 1.08, baseFontSize: {base}, minFontSize: 68 }});
      if (r && r.fontSize) size = Math.min({base}, r.fontSize);
    }}
    g.style.fontSize = size + "px";
  }});
  const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
  window.__timelines["sottotitoli"] = tl;
  </script>
</template>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("progetto")
    ap.add_argument("--parole-per-gruppo", type=int, default=3)
    ap.add_argument("--caratteri", type=int, default=16)
    ap.add_argument("--accento", default=None)
    ap.add_argument("--altezza", type=int, default=1200, help="y del bordo basso dei sottotitoli (max 1248)")
    ap.add_argument("--corpo", type=int, default=80, help="dimensione del testo in px")
    a = ap.parse_args()
    prog = os.path.abspath(a.progetto)
    c = json.load(open(os.path.join(prog, "copione.json")))
    tempi = json.load(open(os.path.join(prog, "tempi.json")))
    accento = a.accento or c.get("accento", "#FFD84D")
    mappa = c.get("pronuncia", {})

    sentite = [w for w in trascrivi(prog) if normalizza(w.get("text", ""))]
    parole = []
    for s, t in zip(c["scene"], tempi["scene"]):
        t0, t1 = t["voce_inizio"] - 0.1, t["voce_fine"] + 0.1
        dentro = [w for w in sentite if t0 <= (w["start"] + w["end"]) / 2 <= t1]
        mostrate = s["testo"].split()
        # per allineare uso la parola come è stata pronunciata (Clod, ril), poi mostro quella vera
        pron = [pronuncia_token(x, mappa) for x in mostrate]
        for (pt, ini, fin), vero in zip(allinea(pron, dentro, t["voce_inizio"], t["voce_fine"]), mostrate):
            parole.append({"scena": s["id"], "testo": vero, "inizio": ini, "fine": fin})

    json.dump(parole, open(os.path.join(prog, "parole.json"), "w"), indent=1, ensure_ascii=False)
    gs = gruppi(parole, a.parole_per_gruppo, a.caratteri)
    os.makedirs(os.path.join(prog, "compositions"), exist_ok=True)
    open(os.path.join(prog, "compositions", "sottotitoli.html"), "w").write(
        html_sottotitoli(gs, tempi["totale"], accento, min(a.altezza, 1248), a.corpo))
    print(f"{len(parole)} parole, {len(gs)} gruppi, {len(sentite)} parole sentite da whisper")
    for g in gs:
        print(f"  {g[0]['inizio']:6.2f}–{g[-1]['fine']:6.2f}  " + " ".join(w["testo"] for w in g))


if __name__ == "__main__":
    main()
