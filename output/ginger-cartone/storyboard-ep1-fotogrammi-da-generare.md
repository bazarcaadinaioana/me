# Episodio 1 «The Last Marshmallow»: fotogrammi chiave da generare

Ogni immagine qui sotto è il **primo fotogramma** di una clip. Nella Fase 4 il generatore video lo anima.

**Come generarli:**
- Allega **sempre 3 immagini di riferimento**:
  1. l'ambiente della scena (`ambienti/...`);
  2. `personaggi/ginger-scheda-cartone.png`;
  3. `personaggi/snowy-scheda-cartone.png` (solo se nella scena c'è Snowy).
- Formato 16:9.
- Salva i risultati in `cartone/ep1-fotogrammi/` col numero della scena (es. `scena-02.png`).

**Testo da mettere all'inizio di ogni prompt:**

> Frame from a 2D animated TV cartoon. Use the attached background exactly as the set and draw the characters exactly as in the attached model sheets: same face, same colors, same proportions, flat 2D colors, soft cel shading, clean dark outlines. Ginger is a boy red panda with brown legs and paws, orange and cream ringed tail, no clothes. Snowy is a small white bunny, about half of Ginger's height. 16:9, no text.

**Prima, la scena senza tazza:** nella cucina che hai generato c'è già una tazza con i marshmallow sul tavolino.
Nella storia invece la tazza arriva più avanti (scena 10). Fai prima questa modifica con `ambienti/casa-cucina-soggiorno.png` allegata:

> Edit this image: remove the red mug and the coaster from the small round wooden table, leaving the empty wooden table top. Change nothing else.

Salvala come `ambienti/casa-cucina-soggiorno-senza-tazza.png` e usala per le scene 2–9.

## Prompt delle scene (da aggiungere dopo il testo iniziale)

| Scena | Ambiente | Prompt |
|---|---|---|
| 1 | casa-esterno-notte | Wide shot of the cottage at night with gentle snowfall. No characters. |
| 2 | casa-cucina-soggiorno-senza-tazza | Medium shot: Ginger stands at the kitchen counter next to the stove, happily stirring a red mug of hot cocoa with a spoon, eyes half closed with joy. |
| 3 | casa-cucina-soggiorno-senza-tazza | Close-up on the kitchen counter: Ginger's brown paws hold an open small paper bag; inside there is only one single white marshmallow. Ginger's face in the corner with sparkling, loving eyes. |
| 4 | casa-cucina-soggiorno-senza-tazza | Medium shot: Ginger at the counter holds the single marshmallow above the mug, eyes closed, smiling blissfully while smelling the steam of the cocoa. |
| 5 | casa-cucina-soggiorno-senza-tazza | Close-up of the counter edge: a small white bunny paw reaches up from below the counter and grabs the marshmallow from the counter. Only the paw is visible. |
| 6 | casa-cucina-soggiorno-senza-tazza | Close-up: Ginger with a surprised face, mouth open, looking at the empty spot on the counter. |
| 7 | casa-cucina-soggiorno-senza-tazza | Wide shot: Snowy runs fast across the wooden floor toward the living corner, laughing, holding the marshmallow; Ginger runs after him from the kitchen, determined face. |
| 8 | casa-cucina-soggiorno-senza-tazza | Wide shot of the living corner: Snowy jumps onto the armchair; Ginger slips on the round rug, legs in the air, the rug starts rolling up. |
| 9 | casa-cucina-soggiorno-senza-tazza | Medium shot: Ginger rolled up inside the round rug like a burrito, only his angry head out; Snowy on the armchair laughing and pointing at him. |
| 10 | casa-cucina-soggiorno | Medium shot: Ginger, with a sly smile, places the red mug of hot cocoa on the small round table, then peeks out from behind the armchair. |
| 11 | casa-cucina-soggiorno | Medium shot: Snowy tiptoes toward the mug on the table, sniffing the air, holding the marshmallow. Ginger's ears are visible behind the armchair. |
| 12 | casa-cucina-soggiorno | Close-up: Snowy at the table with eyes closed, smelling the cocoa; the marshmallow falls from his paw into the mug with a little splash. |
| 13 | casa-cucina-soggiorno | Medium shot: Ginger and Snowy face each other next to the table; Snowy has cocoa on his snout and an embarrassed smile. |
| 14 | casa-cucina-soggiorno | Medium shot: Ginger and Snowy sit at the small table and drink from the same red mug with two straws, happy. |
| 15 | casa-cucina-soggiorno | Wide shot: Ginger and Snowy asleep together on the armchair under the knitted blanket, snow falling outside the window, warm firelight. |

La scena 16 (cartello finale con la copertina del libro) la monto io: non serve generarla.

## Controllo
Mandami i fotogrammi man mano.
Scarto quelli in cui Ginger o Snowy cambiano viso, colori o proporzioni rispetto alle schede, oppure l'ambiente cambia.
