#!/usr/bin/env python3
"""Scrive index.html del reel (scene, sottotitoli, voce) dai tempi della voce,
e stampa le parole di ogni scena con il loro tempo relativo alla scena.

Uso: python3 struttura.py <cartella-progetto> [--fondo "#0E0E12"]
Legge  copione.json, tempi.json, parole.json (se c'è)
Scrive index.html; le scene vanno in compositions/<id>.html (una per scena, da scrivere a mano)
"""
import argparse, json, os

MODELLO = """<!doctype html>
<html lang="it">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: {fondo}; }}
      #root {{ position: relative; width: 100%; height: 100%; }}
      #sfondo {{ position: absolute; inset: 0; background: {sfondo}; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{totale}" data-width="1080" data-height="1920">
      <div id="sfondo" data-layout-ignore></div>
{scene}
      <div id="sottotitoli" data-composition-id="sottotitoli" data-composition-src="compositions/sottotitoli.html"
        data-start="0" data-duration="{totale}" data-track-index="2" data-track-kind="captions"
        data-width="1080" data-height="1920" style="z-index: 10"></div>

      <audio id="voce" class="clip" src="assets/voce.wav" data-start="0" data-track-index="3" data-volume="1"></audio>
{musica}    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("progetto")
    ap.add_argument("--fondo", default=None)
    a = ap.parse_args()
    prog = os.path.abspath(a.progetto)
    c = json.load(open(os.path.join(prog, "copione.json")))
    t = json.load(open(os.path.join(prog, "tempi.json")))
    fondo = a.fondo or c.get("fondo", "#0E0E12")
    accento = c.get("accento", "#FFD84D")
    sfondo = c.get("sfondo_css") or (
        f"radial-gradient(900px 700px at 50% 22%, {accento}1A, transparent 70%), {fondo}")
    righe = []
    for s in t["scene"]:
        righe.append(
            f'      <div id="{s["id"]}" data-composition-id="{s["id"]}" data-composition-src="compositions/{s["id"]}.html" '
            f'data-start="{s["inizio"]}" data-duration="{s["durata"]}"\n'
            f'        data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920"></div>')
    musica = ""
    if os.path.exists(os.path.join(prog, "assets", "musica.mp3")):
        musica = ('      <audio id="musica" class="clip" src="assets/musica.mp3" data-start="0" '
                  f'data-duration="{t["totale"]}" data-track-index="4" data-volume="0.14" data-fade-out="1.2"></audio>\n')
    open(os.path.join(prog, "index.html"), "w").write(MODELLO.format(
        fondo=fondo, sfondo=sfondo, totale=t["totale"], scene="\n".join(righe), musica=musica))
    os.makedirs(os.path.join(prog, "compositions"), exist_ok=True)
    print(f"index.html scritto: {len(righe)} scene, {t['totale']} s")
    mancano = [s["id"] for s in t["scene"] if not os.path.exists(os.path.join(prog, "compositions", s["id"] + ".html"))]
    if mancano:
        print("scene da scrivere:", ", ".join(f"compositions/{m}.html" for m in mancano))
    pp = os.path.join(prog, "parole.json")
    if os.path.exists(pp):
        parole = json.load(open(pp))
        print("\nParole e tempi RELATIVI alla scena (usali come posizione dei tween):")
        for s in t["scene"]:
            ws = " ".join(f"{w['testo']}@{w['inizio'] - s['inizio']:.2f}" for w in parole if w["scena"] == s["id"])
            print(f"  {s['id']} (dura {s['durata']:.2f}s): {ws}")


if __name__ == "__main__":
    main()
