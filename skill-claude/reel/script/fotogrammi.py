#!/usr/bin/env python3
"""Fogli di fotogrammi da un video già reso, da guardare prima di consegnare.

Uso: python3 fotogrammi.py <video.mp4> <cartella-uscita> [--ogni 0.5] [--anche 1.2,3.4]
Scrive  <uscita>/f_<tempo>.png (360 px di larghezza, come un telefono visto piccolo)
        <uscita>/foglio_<n>.png (12 fotogrammi per foglio, con il tempo stampato)
        <uscita>/grandi/<tempo>.png a piena risoluzione per i tempi passati con --anche
Stampa  i percorsi dei fogli, da aprire con Read uno per uno.
"""
import argparse, glob, os, subprocess, sys

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from comune import durata  # noqa: E402

FONT = next((f for f in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                         "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]
             if os.path.exists(f)), None)


def estrai(video, t, dst, larghezza):
    etichetta = ""
    if FONT:
        etichetta = (f",drawtext=fontfile={FONT}:text='{t:.2f}s':x=10:y=10:fontsize={max(18, larghezza // 18)}:"
                     "fontcolor=white:box=1:boxcolor=black@0.6:boxborderw=6")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1",
                    "-vf", f"scale={larghezza}:-2{etichetta}", dst], check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("uscita")
    ap.add_argument("--ogni", type=float, default=0.5)
    ap.add_argument("--anche", default="")
    a = ap.parse_args()
    a.uscita = os.path.abspath(a.uscita)
    a.video = os.path.abspath(a.video)
    os.makedirs(a.uscita, exist_ok=True)
    for f in glob.glob(os.path.join(a.uscita, "*.png")):
        os.remove(f)
    d = durata(a.video)
    tempi, t = [], 0.0
    while t < d - 0.05:
        tempi.append(round(t, 2))
        t += a.ogni
    tempi.append(round(d - 0.05, 2))  # l'ultimo fotogramma, quello che resta fermo
    for t in tempi:
        estrai(a.video, t, os.path.join(a.uscita, f"f_{t:07.2f}.png"), 360)
    if a.anche:
        os.makedirs(os.path.join(a.uscita, "grandi"), exist_ok=True)
        for x in a.anche.split(","):
            t = float(x)
            estrai(a.video, t, os.path.join(a.uscita, "grandi", f"{t:07.2f}.png"), 1080)
    singoli = sorted(glob.glob(os.path.join(a.uscita, "f_*.png")))
    fogli = []
    for n in range(0, len(singoli), 12):
        gruppo = singoli[n:n + 12]
        lista = os.path.join(a.uscita, "_lista.txt")
        with open(lista, "w") as f:
            for g in gruppo:
                f.write(f"file '{g}'\n")
        dst = os.path.join(a.uscita, f"foglio_{n // 12 + 1}.png")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lista,
                        "-vf", "tile=6x2:padding=6:color=0x333333", "-frames:v", "1", dst], check=True)
        os.remove(lista)
        fogli.append(dst)
    print(f"{len(tempi)} fotogrammi su {d:.2f}s")
    for f in fogli:
        print(f)


if __name__ == "__main__":
    main()
