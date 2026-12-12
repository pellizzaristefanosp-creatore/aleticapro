# Cosa rende buona un'animazione (da leggere prima di disegnare ogni reel)

Riassunto delle regole misurate da HyperFrames sui suoi film (`skills/hyperframes/references/motion.md`,
`types/vertical.md`, `captions.md`, `review.md`) più quelle classiche del motion design. Sono valori di
partenza: un riferimento dato da Stefano vince.

## 1. Una cosa si muove alla volta
- Ogni momento ha **un solo protagonista**. Se due elementi devono muoversi insieme, sono un solo gruppo
  e un solo movimento.
- **Sovrapposizione**: il prossimo elemento parte quando il precedente è al 30–50% del suo movimento.
  Tutto in fila sembra un robot, tutto insieme sembra economico.
- **Sfalsamento**: lettere 1 fotogramma (0,033 s), parole 60–120 ms, voci di una lista 40–80 ms.
- Dopo che un titolo è arrivato **sta fermo**. Il movimento passa all'elemento dopo. Niente titoli che
  galleggiano, pulsano o si ingrandiscono piano: sono il segno più chiaro di un video fatto in automatico.

## 2. Tempi
- Movimento veloce: 0,3–0,6 s. Entrate: 0,45–0,7 s. **Uscite 40–50% più brevi delle entrate**.
- **Arriva piano, esci pulito**: l'arrivo ha una coda lunga; l'uscita è un solo gesto, mai
  "scivola, si ferma, se ne va". Entrate troppo secche sembrano errori.
- **Lettura**: una frase da leggere resta 0,5 s + 0,3 s a parola. L'ultima frase del video almeno 2 s.
- Prima del colpo finale una pausa di 0,3–0,75 s, poi il colpo a velocità normale.
- Nel verticale: una novità ogni 2–4 s, inquadrature di 1–2 s, il colpo prima che l'utente scorra via.

## 3. Curve (ease) per ruolo
| Ruolo | Curva |
| --- | --- |
| Arrivo, titolo che atterra | `expo.out`, `power4.out` (coda lunga) |
| Spostamento di camera, cambio colore, un oggetto che cambia posto | `power2.inOut` |
| Uscita, zoom che attraversa | `power3.in` (accelera) |
| Bottone, spunta, badge che "fa pop" | `back.out(1.5–2)` |
| Rotazioni costanti, barre di avanzamento | `none` |

- Stessa `power2.out` da 0,5 s su tutto = video piatto e "generato". Variare.
- Molle: 0,7–0,85 di smorzamento = elegante; 0,4–0,6 = giocoso. Rimbalzano posizione e scala,
  **mai opacità e colore**.
- Cambio di scena: le velocità ai due lati del taglio coincidono (esce con `power3.in`, entra con
  `power3.out`).

## 4. Entrate dei testi: variarle
- parola per parola: sfocatura 6 px → 0 e opacità 0 → 1 in 0,13 s, 0,067 s tra una e l'altra;
- parola per parola da grigio a chiaro, 0,07–0,1 s di distanza, senza spostamento;
- tutta la riga che si mette a fuoco (8 px → 0 in 0,13–0,2 s);
- lettera per lettera per un nome, 0,1 s tra una e l'altra.
- **Mai** la stessa entrata (dissolvenza + sale dal basso) per ogni elemento del video.

## 5. Transizioni con una causa
3–5 tipi per video, ognuno causato da qualcosa sullo schermo: un oggetto che diventa il mondo dopo,
un elemento che si allarga nel successivo (morph), il risultato che si porta nella scena dopo
(come la richiesta che sale in alto nel reel di prova), un cambio di colore del fondo, una frusta
(sfocatura in movimento 0,13–0,3 s). Massimo un terzo dei passaggi sono tagli secchi.

## 6. Il verticale 9:16 (1080×1920)
- **Zona sicura** (tutte le app): y 288–1248, x 120–888; sotto y 840 il bordo destro scende a x 780
  (barra delle azioni di TikTok). Grafiche nella colonna centrata su x≈504.
- Nel reel: grafiche tra y 290 e ~990; **fascia sottotitoli** tra ~1000 e 1200, x 228–780.
- **Il fotogramma 0 è la copertina**: già pieno, mai nero, mai un logo.
- Molti guardano senza audio: le immagini devono raccontare anche da sole.
- Niente testo da leggere sotto 28 px; titoli 4–9% dell'altezza; una sola parola evidenziata
  col colore d'accento, e deve voler dire qualcosa.

## 7. La voce è l'orologio
Ogni elemento entra **sulla parola che lo nomina** (tempi in `parole.json`, relativi alla scena).
Prima scrivi la voce, poi anima.

## 8. Le cose che tradiscono un video "automatico" (vietate)
Respiri, galleggiamenti, pulsazioni continue; titoli che continuano a muoversi dopo l'arrivo; zoom lento
che si insinua a fine scena; rimbalzo sull'interfaccia; ogni scena che entra nello stesso modo;
tutto che sfuma e sale. Un video carico: togli un terzo del movimento e tieni quello che guida l'occhio.
