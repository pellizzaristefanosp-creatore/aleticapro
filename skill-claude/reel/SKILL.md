---
name: reel
description: Crea un reel verticale animato (1080×1920) partendo da una domanda, tutto gratis e in locale - copione, scene, voce sintetica italiana (Kokoro), sottotitoli parola per parola e animazioni con HyperFrames. Si ferma due volte per l'ok di Stefano (copione, poi scene). Usala quando Stefano scrive /reel seguito da una domanda, o chiede un reel, uno short, un TikTok animato o un video verticale con voce.
argument-hint: "<la domanda a cui il reel risponde>"
---

# /reel — dalla domanda al video verticale

Stefano scrive `/reel <domanda>`. Tu: **copione → ok → scene → ok → voce, sottotitoli, animazioni,
resa, controllo dei fotogrammi → video**. Tutto gratis e in locale: nessun servizio a pagamento,
nessuna nota d'uso a HeyGen, nessun dato mandato fuori. Parla italiano semplice con Stefano.

## Dove stanno le cose

- Questa skill: la cartella che contiene questo SKILL.md. Chiamala `$S` (in genere
  `~/.claude/skills/reel`; trovala con `S=$(dirname "$(find ~/.claude/skills -path '*/reel/SKILL.md' | head -1)")`).
  Dentro: script in `script/`, regole in `riferimenti/animazione.md`, un reel completo in `esempio/`.
- I progetti: `$REEL_HOME/progetti/<nome-breve>/`, con `REEL_HOME` predefinita `/home/user/reel-studio`.
- HyperFrames è il plugin `hyperframes@hyperframes`. Ogni comando HyperFrames si lancia così, dentro il
  progetto:
  ```bash
  export HYPERFRAMES_TELEMETRY=0 DO_NOT_TRACK=1 HYPERFRAMES_PYTHON=/home/user/reel-studio/.venv/bin/python3
  L=~/.claude/plugins/marketplaces/hyperframes/skills/hyperframes/scripts/plugin-cli.mjs
  node $L <comando>
  ```
  Non mandare la nota d'uso (`events`) né il `feedback` di HyperFrames: Stefano ha chiesto che niente
  esca senza il suo permesso. Le regole complete del formato sono in
  `~/.claude/plugins/marketplaces/hyperframes/skills/hyperframes/` (SKILL.md e references/).

## 0. Prima di tutto (10 secondi)

Controlla che ci sia tutto: `ls /home/user/reel-studio/.venv/bin/python3`, il plugin in
`~/.claude/plugins/marketplaces/hyperframes`, `ffmpeg`. Se manca qualcosa, di' in una riga cosa
manca e chiedi se installarlo (non installare da solo).

## 1. Copione — poi FERMATI

Scrivi un copione per un reel di **20–40 secondi** (55–100 parole parlate) che risponde alla domanda.
Se la domanda chiede fatti, numeri o consigli su salute o soldi, verificali prima (ricerca seria con
/hyperresearch se serve) e di' le fonti.

Struttura:
1. **Aggancio (0–3 s)**: la domanda o il risultato, già sullo schermo nel fotogramma 0. Niente saluti.
2. **2–4 passaggi**, una idea per scena, frasi brevi (massimo ~12 parole).
3. **Chiusura**: la frase da ricordare, che resta ferma almeno 2 s.

Mostra a Stefano:
- il copione diviso in scene numerate (testo parlato, ~durata stimata a 2,6 parole al secondo);
- la **voce** (predefinita: Sara, `if_sara`; alternativa Nicola, `im_nicola`) e la velocità (1,05);
- le parole inglesi o strane che la voce leggerebbe male e come le farai pronunciare
  (es. Claude → "Clod", reel → "ril"): i sottotitoli mostrano sempre la parola giusta.

Poi **fermati e chiedi l'ok** ("Va bene il copione? Dimmi ok o cosa cambiare"). Non andare avanti senza.

## 2. Scene — poi FERMATI

Leggi `riferimenti/animazione.md` (sempre, ogni volta) e guarda `esempio/compositions/` per il livello
atteso. Se Stefano chiede uno stile ("in stile Apple", ecc.) usa anche la skill opendesign-stili.

Per ogni scena scrivi un piccolo storyboard in parole:
- **Cosa si vede** (gli oggetti, nominati: "un cartellino con € 500", non "una grafica");
- **Cosa si muove e su quale parola** (una cosa alla volta, con la curva: "su 'caro?' arriva un
  punto di domanda, molla corta");
- **Come si passa alla scena dopo** (una transizione con una causa).
Più: palette (fondo, testo, un solo colore d'accento con un significato), caratteri (tra quelli
inclusi in HyperFrames: Montserrat, Archivo Black, Inter, JetBrains Mono, Poppins, Oswald…), e
la regola "le immagini raccontano anche senza audio".

Mostralo e **fermati per l'ok**. Non scrivere codice prima dell'ok.

## 3. Voce e sottotitoli (dopo il secondo ok)

```bash
P=/home/user/reel-studio/progetti/<nome>
node $L init $P --skip-skills </dev/null && rm $P/index.html   # struttura vuota
```
Scrivi `$P/copione.json` (formato in `script/voce.py`: `voce`, `velocita`, `pausa`, `accento`,
`pronuncia`, `scene: [{id: "s1", testo}]`; gli id sono s1, s2, …). Poi:

```bash
python3 $S/script/voce.py $P          # voce Kokoro per scena + tempi.json
python3 $S/script/sottotitoli.py $P   # whisper locale → parole.json + compositions/sottotitoli.html
python3 $S/script/struttura.py $P     # index.html + tempi delle parole per scena
```
Leggi l'elenco dei gruppi stampato da sottotitoli.py: ogni parola deve esserci, nell'ordine giusto.
Manda a Stefano l'mp3 della voce (`ffmpeg -i $P/assets/voce.wav -b:a 128k <scratchpad>/voce.mp3`
e SendUserFile), così la sente mentre anima. Tu non puoi ascoltarla: dillo.

Sottotitoli: gruppi di 3 parole al massimo, la parola detta in colore d'accento, fascia y 1000–1200,
x 228–780. Opzioni: `--parole-per-gruppo`, `--corpo`, `--accento`.

## 4. Animazioni

Scrivi una scena per file: `compositions/s1.html`, `s2.html`, … (struttura come in
`esempio/compositions/`: tutto dentro `<template>`, `#root` con `data-composition-id` uguale all'id
della scena, una sola timeline in pausa registrata in `window.__timelines["sN"]`).

Regole che contano di più (dettagli in `riferimenti/animazione.md` e nel contratto di HyperFrames):
- tempi dei tween = tempi delle parole **relativi alla scena** stampati da struttura.py;
- grafiche tra y 290 e ~990, dentro x 120–888 (sotto y 840 entro x 780), centrate su x≈504;
- fotogramma 0 della scena 1 già pieno (è la copertina);
- `fromTo` sempre, mai `from`; anima solo transform, opacità, filtri; niente `Date.now`, `Math.random`,
  timer, `repeat: -1`, `onUpdate` che scrive nel DOM;
- ogni id unico in tutto il video (prefisso della scena: `#s2-box`);
- se un oggetto continua nella scena dopo, ridisegnalo identico nello stesso punto e fallo muovere da lì.

## 5. Controlli, resa, fotogrammi (punto obbligatorio)

```bash
cd $P
node $L lint                       # 0 errori e 0 avvisi
node $L check --json > .check.json # leggi ogni voce: errori, avvisi e info
node $L render --quality looks -o out/<nome>.mp4
python3 $S/script/fotogrammi.py out/<nome>.mp4 .fotogrammi --ogni 0.5 --anche <tempi dei colpi>
```
Poi **apri con Read ogni foglio** `.fotogrammi/foglio_N.png` e controlla, fotogramma per fotogramma:
1. **testi sovrapposti** (sottotitoli sopra grafiche, due gruppi di sottotitoli insieme, grafiche
   che si coprono);
2. **testi fuori schermo o tagliati** e testo nella zona coperta dall'interfaccia dei social;
3. parole attaccate o mancanti nei sottotitoli, dimensioni che saltano;
4. oggetti che spariscono di colpo a un cambio di scena, scene vuote, il primo fotogramma vuoto;
5. un movimento alla volta; nessuno dei "segni del video automatico" di animazione.md.

Ogni difetto: una riga `t=4.2s · dove · problema → correzione`, correggi (prima i testi, poi i tempi,
poi i dettagli), rifai lint, check, resa e fogli. Ripeti finché i fogli sono puliti. Quando un
avviso del check resta di proposito, scrivi perché.

Controlla anche il file: `ffprobe` deve dare 1080×1920, 30 fps, una traccia audio e la durata di
`tempi.json`; `node $L audio out/<nome>.mp4 --json` deve trovare il suono.

## 6. Consegna

Copia l'mp4 nella cartella scratchpad e mandalo con SendUserFile. Nel messaggio: durata, voce,
cosa hai controllato e corretto (in breve), cosa non hai potuto verificare (l'audio l'hai misurato,
non ascoltato), e la scena più debole con cosa cambieresti. Non pubblicare niente da nessuna parte:
pubblicare è un'azione che Stefano conferma a parte.

## Musica (facoltativa)

Gratis e senza account non c'è un catalogo musicale in HyperFrames. Se Stefano dà un brano suo (con i
diritti), mettilo in `assets/musica.mp3` prima di struttura.py: entra a volume 0,14 sotto la voce,
con dissolvenza finale. Altrimenti il reel esce con la sola voce: dillo in una riga.
