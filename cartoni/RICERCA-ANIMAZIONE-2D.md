# Come si fanno i cartoni 2D professionali (ricerca, dicembre 2026) e cosa abbiamo preso

## Come lavorano gli studi
- **Pipeline:** sceneggiatura → storyboard (inquadrature, recitazione, movimenti di camera) → animatic
  (storyboard montato coi tempi e il suono) → layout (angoli e percorsi di camera, luci) → animazione →
  compositing (livelli + camera) → montaggio e suono.
- **Cut-out con rig (Toon Boom Harmony, Moho, Spine):** il personaggio è diviso in parti su livelli con una
  gerarchia; le ossa con *deformatori* piegano braccia, gambe, coda senza giunture; le mesh con pesi
  servono per le parti morbide (pelo, code, orecchie, busto). Dove il rig non basta si sostituisce il
  disegno (drawing substitution: mani, bocche, teste di tre quarti).
- **Movimento secondario:** orecchie, code e vestiti seguono il corpo in ritardo (overlap / follow-through),
  spesso con fisica automatica.
- **Linguaggio delle inquadrature:** campo lungo per presentare il luogo, poi campo medio, primo piano,
  dettaglio sugli oggetti; stacchi frequenti (1–3 s nei cartoni per bambini, es. Masha e Orso);
  panoramiche e carrellate che seguono l'azione; panoramiche "a frusta" con sfocatura per passare da un
  soggetto all'altro; continuità di direzione (chi esce a destra entra da sinistra).
- **Profondità:** livelli che scorrono a velocità diverse (multiplano/parallasse), oggetti in primo piano.

## Cosa fa ora la nostra app (`cartoni/`)
- Rig con **articolazioni morbide** (le parti si piegano come con i deformatori) — `motore/rig.py`.
- **Orecchie e coda** con movimento secondario; **raccordo morbido** tra un gesto e l'altro.
- **Oggetti in mano** dentro la marionetta: palmo dietro, dita davanti, seguono il braccio.
- **Regia automatica** + inquadrature scelte (largo, medio, vicino, primo_piano, dettaglio, segui,
  insieme, punto, panoramica, frusta, stacchi netti); scene disegnate in **4K** e camera che inquadra dentro.
- **Sfocatura di movimento** nelle panoramiche veloci, **scie** nelle corse.
- **Prospettiva** (si esce dalla porta piccoli e si arriva grandi), **più stanze** e l'esterno, con
  primo piano davanti ai personaggi (maschere `davanti`).
- **Ambiente vivo** (fuoco, neve, luci, vapore, fumo dal camino, rami) e luce della scena sui personaggi.

## Ancora da fare
- Disegni sostitutivi per la vista di tre quarti e di schiena animate (oggi solo per i giri).
- Parallasse vera: servono sfondi divisi in livelli (fondo, piano medio, primo piano).
- Bocca/occhi animati con più disegni (blink già presente).

Fonti: docs.toonboom.com (rig cut-out), toonboom.com (Atomic Cartoons, Floyd County, Studio Unagi),
esotericsoftware.com (Spine: pesi, mesh, fisica), disneyanimation.com/process/layout, pixune.com e
cgspectrum.com (pipeline 2D), creativebloq.com (storyboard per TV).
