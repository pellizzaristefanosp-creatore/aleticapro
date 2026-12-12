#!/usr/bin/env python3
"""Voce del reel: una traccia per scena con Kokoro (gratis, in locale), poi tutte unite.

Uso: python3 voce.py <cartella-progetto>
Legge   <progetto>/copione.json
Scrive  <progetto>/assets/voce/<id>.wav, <progetto>/assets/voce.wav, <progetto>/tempi.json

copione.json:
{
  "titolo": "...",
  "voce": "if_sara",            # if_sara (donna) o im_nicola (uomo)
  "velocita": 1.05,
  "pausa": 0.25,                # secondi di silenzio tra una scena e l'altra
  "pronuncia": {"Claude": "Clod", "reel": "ril"},   # solo per la voce, i sottotitoli restano giusti
  "scene": [{"id": "s1", "testo": "..."}, ...]
}
"""
import json, os, re, subprocess, sys

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from comune import cli, durata, pronuncia_token  # noqa: E402

ATTACCO = 0.15   # la voce parte poco dopo il primo fotogramma, che deve essere già pieno
CODA = 1.6       # l'ultima scena resta ferma un po' dopo l'ultima parola


def testo_per_voce(testo, mappa):
    return " ".join(pronuncia_token(t, mappa) for t in testo.split())


def taglia_silenzi(src, dst):
    # toglie il silenzio iniziale e finale che Kokoro aggiunge, così le pause le decidiamo noi
    f = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02,"
         "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-af", f,
                    "-ar", "24000", "-ac", "1", dst], check=True)


def main():
    prog = os.path.abspath(sys.argv[1])
    c = json.load(open(os.path.join(prog, "copione.json")))
    voce = c.get("voce", "if_sara")
    vel = str(c.get("velocita", 1.05))
    pausa = float(c.get("pausa", 0.25))
    mappa = c.get("pronuncia", {})
    cart = os.path.join(prog, "assets", "voce")
    os.makedirs(cart, exist_ok=True)

    pezzi, tempi, t = [], [], ATTACCO
    for s in c["scene"]:
        grezzo = os.path.join(cart, f"{s['id']}_grezzo.wav")
        pulito = os.path.join(cart, f"{s['id']}.wav")
        r = cli(["tts", testo_per_voce(s["testo"], mappa), "--voice", voce, "--lang", "it",
                 "--speed", vel, "-o", grezzo, "--json"], cwd=prog)
        if '"ok":true' not in r.replace(" ", ""):
            sys.exit(f"voce non riuscita per {s['id']}: {r}")
        taglia_silenzi(grezzo, pulito)
        os.remove(grezzo)
        d = durata(pulito)
        tempi.append({"id": s["id"], "voce_inizio": round(t, 3), "voce_fine": round(t + d, 3)})
        pezzi.append((pulito, d))
        t += d + pausa

    # le scene si toccano: ognuna dura dal suo inizio voce a quello della successiva
    for i, sc in enumerate(tempi):
        sc["inizio"] = 0.0 if i == 0 else tempi[i]["voce_inizio"] - min(0.12, pausa / 2)
    for i, sc in enumerate(tempi):
        fine = tempi[i + 1]["inizio"] if i + 1 < len(tempi) else sc["voce_fine"] + CODA
        sc["fine"] = round(fine, 3)
        sc["inizio"] = round(sc["inizio"], 3)
        sc["durata"] = round(sc["fine"] - sc["inizio"], 3)
    totale = tempi[-1]["fine"]

    # unione: silenzio iniziale, poi ogni scena con la sua pausa
    lista = os.path.join(cart, "_lista.txt")
    sil = os.path.join(cart, "_sil.wav")
    att = os.path.join(cart, "_att.wav")
    for nome, sec in ((sil, pausa), (att, ATTACCO)):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                        "anullsrc=r=24000:cl=mono", "-t", str(sec), nome], check=True)
    with open(lista, "w") as f:
        f.write(f"file '{att}'\n")
        for i, (p, _) in enumerate(pezzi):
            f.write(f"file '{p}'\n")
            if i + 1 < len(pezzi):
                f.write(f"file '{sil}'\n")
    uscita = os.path.join(prog, "assets", "voce.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lista,
                    "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", uscita], check=True)
    for x in (lista, sil, att):
        os.remove(x)

    json.dump({"voce": voce, "totale": round(totale, 3), "scene": tempi},
              open(os.path.join(prog, "tempi.json"), "w"), indent=2, ensure_ascii=False)
    print(f"voce pronta: {uscita} ({durata(uscita):.2f}s), video {totale:.2f}s")
    for sc in tempi:
        print(f"  {sc['id']}: {sc['inizio']:.2f} → {sc['fine']:.2f}s (parla {sc['voce_inizio']:.2f}–{sc['voce_fine']:.2f})")


if __name__ == "__main__":
    main()
