# 🎬 Fabbrica di cartoni 2D per YouTube (bambini)

Scrivi una **sceneggiatura** (un file JSON con personaggi, scene e battute) e l'app crea da sola
un episodio completo, pronto da caricare su YouTube:

- **sigla** con il titolo che rimbalza e il narratore che lo legge
- **scene animate** in 2D: personaggi che camminano, saltano, salutano, ballano, cambiano espressione
- **voci italiane** diverse per ogni personaggio, con la **bocca che si muove a tempo**
- **musica originale** (generata ogni volta: niente problemi di diritti) che si abbassa quando parlano
- **effetti sonori** (pop, boing, magia), stelline, cuori e note
- **camera** che si avvicina da sola a chi parla, **transizioni a cerchio** tra le scene
- **finale "Ciao ciao!"** con tutti i personaggi che salutano
- **miniatura** 1280×720, **sottotitoli .srt** e **testo per titolo, descrizione e tag**

Formato: 1920×1080 (Full HD), 24 fotogrammi al secondo, audio normalizzato per YouTube.
Tutto **gratis e in locale**: niente crediti, niente abbonamenti.

## Come si usa

```bash
pip install -r cartoni/requisiti.txt                       # una volta sola (serve anche ffmpeg)
python3 cartoni/crea.py cartoni/esempi/la-sorpresa-di-bruno.json
```

Risultato in `cartoni/episodi/<nome-del-file>/`:
`<nome>.mp4`, `miniatura.jpg`, `<nome>.srt`, `youtube.txt`.

Prove veloci:
```bash
python3 cartoni/crea.py episodio.json --foto 30      # solo il fotogramma al secondo 30 (pochi secondi)
python3 cartoni/crea.py episodio.json --anteprima    # video a 12 fps, per controllare i tempi
```
Un episodio di 2 minuti richiede circa 2–3 minuti di calcolo con 4 processori.

> Il modo più facile: chiedi in chat **"scrivimi un episodio su …"** — Claude scrive la sceneggiatura,
> la prova e ti dà il video finito.

## La sceneggiatura

```json
{
  "serie": "Gli Amici del Bosco",
  "titolo": "La sorpresa di Bruno",
  "descrizione": "Testo per la descrizione di YouTube",
  "tag": ["cartoni per bambini", "amicizia"],
  "musica": "allegra",
  "colori_sigla": ["#7BD3F7", "#5BBFEA"],
  "personaggi": {
    "bruno": {"tipo": "orso", "nome": "Bruno"},
    "pio":   {"tipo": "pulcino", "nome": "Pio"}
  },
  "scene": [
    {
      "scenario": "prato", "ora": "giorno",
      "oggetti": [{"tipo": "casa", "x": 0.15}, {"tipo": "melo", "x": 0.85}],
      "in_scena": {"bruno": {"x": 0.4}},
      "azioni": [
        {"narratore": "Era una bella mattina di sole."},
        {"chi": "bruno", "dice": "Ciao bambini!", "gesto": "saluta"},
        {"chi": "pio", "entra": "destra", "x": 0.65},
        {"chi": "pio", "dice": "Pio pio!", "salta": true}
      ]
    }
  ],
  "finale": {"testo": "Ciao ciao!", "sottotitolo": "Alla prossima avventura!",
             "dice": "Ciao ciao, amici! Alla prossima avventura!"},
  "miniatura": {"scena": 1, "testo": "Bruno e Pio!"}
}
```

### Personaggi
| Campo | Valori |
|---|---|
| `tipo` | `orso`, `coniglio`, `gatto`, `volpe`, `pulcino`, `bambino`, `bambina` |
| `nome` | il nome che appare nei sottotitoli e nella descrizione |
| `colore` | colore del pelo (animali) o della maglietta (bambini), es. `"#B9783F"` |
| `capelli`, `pelle`, `pantaloni` | solo per `bambino`/`bambina` |
| `voce` | `paola` (femminile) o `riccardo` (maschile) |
| `tono` | semitoni: `+4` più acuta (bambini, cuccioli), `-2` più grave |
| `velocita` | `1` normale, `1.1` più veloce, `0.9` più lenta |
| `altezza` | `1` normale, `0.75` più piccolo |

| `tipo: "ritagli"` + `cartella` | personaggio **identico ai tuoi disegni**: le pose originali di una scheda, animate come marionette (vedi sotto) |
| `mano` | solo ritagli: dove tiene gli oggetti, `[avanti, altezza]` in frazioni dell'altezza (default `[0.2, 0.36]`) |
| `andatura` | solo ritagli: `cammina` o `saltella` (coniglietti) |

Ogni tipo ha già una voce adatta: cambiala solo se vuoi. Anche il `narratore` si può regolare
(`"narratore": {"voce": "paola", "tono": 0, "velocita": 0.95}` in cima al file).

### Scene
| Campo | Valori |
|---|---|
| `scenario` | `prato`, `bosco`, `spiaggia`, `neve`, `cameretta`, `casa`, `spazio` |
| `ora` | `giorno`, `tramonto`, `notte` (cielo, stelle, luna e luci cambiano) |
| `oggetti` | decorazioni: `albero`, `melo`, `pino`, `cespuglio`, `fiore`, `fungo`, `sasso`, `casa`, `palma`, `pupazzo_di_neve`; e oggetti: `mela`, `palla`, `regalo`, `stella`, `torta`, `libro`, `carota`, `cuore`. Con `x` da 0 (sinistra) a 1 (destra), `scala` |
| `in_scena` | chi c'è all'inizio e dove: `{"bruno": {"x": 0.3, "emozione": "felice"}}` |
| `camera` | `auto` (si avvicina a chi parla, default) o `fissa` |
| `azioni` | l'elenco di quello che succede, in ordine |
| `sfondo` | un'immagine come ambiente (es. `"ambienti/cucina.png"`, percorso rispetto alla sceneggiatura) |
| `pavimento` | dove poggiano i piedi: pixel (su 1080) o frazione, es. `930` |
| `neve` | `true`: nevica davanti alla scena |
| `altezza_personaggi` | altezza dei personaggi rispetto allo schermo (default `0.42`) |
| `davanti` | mobili che coprono i personaggi sollevati (nascosti dietro): poligoni `[[x,y],…]` o un'immagine-maschera in bianco e nero |
| `apertura` / `chiusura` | `cerchio` (default), `sfuma`, `taglio` |
| `musica` | stile della musica per questa scena (cambia con dissolvenza) |
| `coda` | secondi in più alla fine della scena |

### Azioni (si possono combinare nella stessa riga)
| Campo | Cosa fa |
|---|---|
| `"chi": "bruno", "dice": "…"` | battuta con voce, bocca animata e sottotitolo |
| `"narratore": "…"` | voce del narratore |
| `"emozione"` | `felice`, `neutro`, `triste`, `sorpreso`, `arrabbiato`, `paura`, `ride`, `beato`, `assonnato`, `innamorato` (i ritagli usano le teste della scheda, es. anche `furbo`) |
| `"gesto"` | `saluta`, `balla`, `indica`, `evviva`, `pensa`, `applaude`, `spallucce`, `abbraccia` |
| `"entra": "sinistra"/"destra", "x": 0.6` | entra camminando fino a x |
| `"va_a": 0.7` | cammina fino a x |
| `"esce": "destra"` | esce camminando |
| `"salta": true` (o un numero: `2`) | salta, con il "boing" |
| `"guarda": "lilla"` / `"sinistra"` / `"destra"` | si gira (di solito guardano da soli chi parla) |
| `"mostra": "regalo", "x": 0.6, "id": "r1"` | fa comparire un oggetto con un "pop" |
| `"nascondi": "r1"` | lo fa sparire |
| `"effetto": "stelline"` / `"cuori"` / `"note"` | particelle magiche intorno al personaggio |
| `"camera": "vicino"` / `"primo_piano"` / `"largo"` | inquadratura per quell'azione (`"su": "bruno"`) |
| `"pausa": 1.5` | aspetta |
| `"insieme": true` | parte insieme all'azione precedente invece che dopo |
| `"veloce": true` / `"punta_di_piedi": true` | con `entra`/`va_a`/`esce`: corre o cammina di soppiatto (`"velocita": 1.5` per regolare) |
| `"salta": true, "sale": 245` | salta e atterra più in alto (sopra una poltrona, dietro un mobile); `"sale": 0` per tornare giù |
| `"cade": 2.5` | scivola e cade all'indietro con le stelline, poi si rialza |
| `"posa": "seduta_tazza"` | (ritagli) usa una posa della scheda |
| `"prende": "id"` / `"posa_oggetto": {"id":…, "x":…, "y":…}` | l'oggetto passa in mano al personaggio / viene appoggiato (y = pixel sopra il pavimento) |
| `"mostra": "marshmallow", "in_mano": true` | l'oggetto compare direttamente in mano |
| `"cambia": {"id": "tazza", "immagine": "…png"}` | cambia l'aspetto di un oggetto |
| `"suono": "plop"` | effetto sonoro: `pop`, `boing`, `magia`, `swish`, `plop`, `ding`, `tonfo`, `slurp`, `punta_di_piedi`, `passetti`, `cucchiaino`, `versa`, `sacchetto`, `risatina`, `zzz`, `stupore`, `scivola` |
| `"silenzio": 1.5` | la musica si ferma per un momento (effetto comico) |
| `"effetto": "zzz"` | anche `zzz` (dorme) |
| `"muto": true` | niente suono automatico per quell'azione |
| `"file_voce": "voci/riga3.wav"` | usa una voce registrata (o fatta con un servizio esterno) al posto di quella automatica |

### Musica
`allegra`, `avventura`, `dolce`, `nanna` (ninna nanna in 3/4), `natale` (con campanelli), `furbetta`, oppure `null`
per niente musica. Cambia `"seme_musica": 12` per avere un'altra melodia con lo stesso stile.

## Personaggi "a ritagli" (uguali ai tuoi disegni)
1. Prepara una scheda del personaggio (pose in alto, teste con le espressioni sotto) e un file come
   `ginger-ritagli.json` con i riquadri di ogni posa e testa.
2. `python3 cartoni/strumenti/ritaglia.py ginger-ritagli.json` — ingrandisce la scheda 4 volte con
   Real-ESRGAN (gratis, in locale) e stacca ogni posa dallo sfondo.
3. In `ritagli/<nome>/personaggio.json` si segnano per ogni posa i piedi, la scala, il verso e le "ossa"
   (testa, braccia, gambe, coda, orecchie): l'app le muove con piccole deformazioni morbide
   (respiro, passi, coda che ondeggia, salti con schiacciamento), cambia le teste per le espressioni
   e fa sbattere gli occhi. Il disegno resta quello originale.

Esempio completo: l'episodio di Ginger nel progetto KDP (`cartone/ep1-the-last-marshmallow.json`).
Si può fare anche un episodio **muto** (solo musica ed effetti): basta non usare `dice`, mettere
`"leggi_titolo": false` e `"finale": {"dice": ""}`. Nel finale `immagine` mostra per esempio la copertina di un libro.

Prove veloci: `--foto 12 30` (fotogrammi), `--da 40 --a 55` (solo un pezzo di video).

## Consigli per un canale per bambini che funziona
- **2–5 minuti** per episodio (o raccolte da 20–30 minuti unendo più episodi); frasi **brevi**, chiare, tante emozioni.
- Una **lezione** semplice in ogni storia (contare, colori, condividere, lavarsi i denti, la nanna).
- **Parlare ai bambini** ("Ciao bambini!", "Contiamo insieme!") li tiene attenti.
- **Stessi personaggi** in tutti gli episodi: i bambini si affezionano e il canale cresce.
- Su YouTube segna sempre **"Sì, è destinato ai bambini"** e indica che le voci sono sintetiche se richiesto.

## Voci
Le voci gratuite (Piper, `paola` e `riccardo`) si scaricano da sole la prima volta in `cartoni/.modelli/`.
Sono chiare ma a volte sbagliano qualche vocale finale: riascolta e, se una parola non va, scrivila
come si pronuncia o metti una virgola. Per voci da studio puoi registrare (o generare con un servizio
a pagamento) le singole battute e usarle con `file_voce`.

## Come è fatta
- `crea.py` — il "regista": legge la sceneggiatura, calcola i tempi, disegna i fotogrammi in parallelo, monta video e audio
- `motore/personaggi.py` — i personaggi vettoriali (aggiungerne uno nuovo = una funzione di disegno)
- `motore/scenari.py` — scenari, decorazioni e oggetti
- `motore/ritagli.py` — le marionette fatte con i disegni originali (ossa, espressioni, occhi)
- `strumenti/ritaglia.py`, `strumenti/esrgan.py` — ingrandimento e ritaglio delle schede personaggio
- `motore/audio.py` — voci, musica originale, effetti sonori
- `font/` — Fredoka (licenza OFL, libera anche per uso commerciale)

## Ambiente vivo e luce (scene con `sfondo` immagine)
- `"ambiente": [...]` anima lo sfondo disegnato senza deformarlo (dettagli in `motore/ambiente.py`):
  `finestra` (neve sui vetri), `fuoco`, `ondeggia` (piante, tende; `perno` alto/basso), `acqua`, `nuvole`,
  `luce` (alone che tremola; `"sopra": true` illumina anche i personaggi), `lucine`, `vapore` (anche `"oggetto": "<id>"`), `polvere`.
- `"luce_personaggi": {"x","y","colore","forza","ombra","raggio"}`: lato dei personaggi verso la luce più caldo, l'altro in ombra.
- Ombre di contatto morbide automatiche (restano a terra durante i salti).

## Rig a pezzi (`rig.json` nella cartella del personaggio, motore `motore/rig.py`)
- Viste `lato` e `fronte` smontate in pezzi (testa, braccia, gambe, coda) con `poligono`, `perno`, `z`, `padre`, `mano`.
- Pezzi figli della testa con `stacca` (es. `orecchie`, `orecchio_a`, `orecchio_b`): orecchie con movimento secondario
  automatico (ritardo sul corpo, giù se triste/assonnato, su se sorpreso).
- Gesto `gira`: giro di 360° (fronte → tre quarti → lato → retro → …).

## Regia e inquadrature (camera)
- Scena: `"camera": "auto"` (predefinita: inquadra chi agisce, segue chi corre, si allarga quando entra qualcuno) o `"fissa"`.
- Azione: `"camera": "largo" | "medio" | "vicino" | "primo_piano" | "dettaglio" | "segui" | "insieme"` con `"su"` e `"durata_camera"`,
  oppure un dizionario: `{"tipo": "punto", "x": 0.6, "y": 0.5, "zoom": 1.8}`, `{"tipo": "panoramica", "da": [x, y, zoom], "a": [x, y, zoom]}`,
  con `"taglio": true` (stacco netto) o `"frusta": true` (panoramica velocissima con sfocatura).
- Le scene con sfondo immagine si disegnano in 4K (`"scala_scena"`, default 2): primi piani nitidi. Gli sfondi conviene darli in 3840x2160.
- `"prospettiva": {"y_lontano": 810, "scala_lontano": 0.34}`: più in alto = più lontano = più piccolo; nelle azioni di movimento `"a_y"` sposta in profondità.
- Azioni `"appare": true` (con `x`, `y`) e `"sparisce": true`: comparire dalla porta, rientrare in casa.
- Oggetti in mano (`"in_mano": true`): disegnati dentro la zampa (dita davanti); `"presa"` regola l'altezza.
- Ricerca su come lavorano gli studi: `RICERCA-ANIMAZIONE-2D.md`.

## Scrittore di scene (`scrivi.py`): continuare la storia
Scrive da solo la sceneggiatura, gratis e senza AI: regole di regia e "ricette" di storie comiche.
- `python3 cartoni/scrivi.py --continua ep1.json`: scrive l'**episodio successivo**. Riparte da dove finiva il precedente
  (es. dormivano sul divano, quindi si svegliano) e usa una ricetta diversa (`--ricetta furto|nascondino|regalo`,
  `--oggetto torta`, `--seme 3` per un'altra variante). Salva `trama-epN-….json`, `epN-….json` e `epN-….storyboard.md`
  (la storia scena per scena, da leggere e correggere).
- `python3 cartoni/scrivi.py trama.json`: da una trama a "momenti" a una sceneggiatura completa.
- `--ricette`: mostra le ricette disponibili.
- Le stanze stanno in `<cartella>/casa/stanze.json`: sfondo, pavimento, ambiente vivo e luce. Contiene anche:
  - `porte`: dove si arriva uscendo da un lato o dalla porta di casa;
  - `punti`: posti con un nome, es. `tazza` (x, y), `dietro_divano` (x, sale), `divano`.

**Trama a momenti:** `{"titolo", "logline", "scene": [{"stanza": "cucina", "nota": "…", "momenti": [...]}]}`.
Ogni momento è `{"fa": …, "chi": …}`, con:
| `fa` | campi | cosa diventa |
|---|---|---|
| `arriva` | `a` (punto o x), `con` (oggetto in mano), `di_soppiatto`, `di_corsa` | entra dal lato/porta giusti per la stanza da cui viene |
| `va` | `a` | cammina fin lì (e ci sale sopra, se il punto ha `sale`) |
| `posa` | `su` (punto) | appoggia l'oggetto che ha in mano, con un dettaglio |
| `gusta` | | annusa beata, inquadratura vicina |
| `ruba` | `oggetto`, `scappa` | primo piano furbo, salto e presa, poi fuga verso la scena dopo |
| `si_accorge` | `verso`, `poi` | primo piano sorpreso con stacco, poi arrabbiata |
| `insegue` | `dietro`, `cade` | corsa con la camera che segue; tutti e due escono verso la stanza dopo |
| `cerca`, `cade`, `idea`, `ride`, `reagisce` | | reazioni con la loro inquadratura |
| `nasconde` / `sbuca` | `dietro` (punto), `spaventa` | si nasconde dietro un mobile, poi salta fuori |
| `mostra`, `regala`, `pace`, `dorme`, `esce` | | oggetti, finale dolce, uscite |
| `azioni` | `azioni`: [...] | azioni di `crea.py` scritte a mano |

**Regia automatica:**
- apertura larga (panoramica all'esterno);
- primi piani con stacco sulle reazioni;
- la camera segue chi corre;
- mai due inquadrature uguali di fila;
- musica scelta dal tipo di scena (avventura, furbetta, nanna).

**Continuità:**
- chi resta in una stanza ci resta, anche nascosto;
- gli oggetti restano dove sono stati posati, o in mano a chi li ha presi;
- chi esce rientra dalla porta che porta alla stanza da cui viene.

## Ambiente interattivo (porte, mobili)
- `{"tipo": "porta", "zona": [x0,y0,x1,y1], "arco": true, "cardine": "sinistra"}` nella lista `ambiente`:
  - l'anta disegnata si apre verso l'interno, in prospettiva;
  - dentro si vede la casa illuminata, e la luce esce sui gradini;
  - con `appare` o `sparisce` vicino alla porta tutto è automatico: la porta si apre, il personaggio esce dal buio
    (o ci entra), poi la porta si richiude con il suo rumore;
  - a mano: azioni `{"apre": true}` / `{"chiude": true}`.
- `{"tipo": "scuote", "zona": [...]}`: gli oggetti sopra un mobile sobbalzano quando qualcuno ci atterra sopra.
- `{"tipo": "cuscino", "zona": [...], "ampiezza": 10}`: divano, cuscini o letto si affossano sotto chi ci sta
  sopra e rimbalzano quando qualcuno ci atterra.
- Tende, piante, strofinacci e tovaglie (`ondeggia`) si spostano quando un personaggio passa vicino, nella direzione
  del passo. Con `"fermo": true` (al chiuso, senza vento) si muovono **solo** quando qualcuno li sfiora.
- Il vapore delle tazze si piega quando qualcuno ci passa accanto.
- I mobili davanti ai personaggi (maschera `davanti`) sono presi dallo sfondo animato del fotogramma, quindi anche
  loro reagiscono.
- `posa_oggetto` accetta `"scala"`: es. il marshmallow posato nella tazza è più piccolo di quello in mano.

## Rig senza difetti (come le marionette dei cartoni professionali)
- **A riposo** il personaggio è identico al disegno originale: nessuna linea di taglio.
- **Braccia, gambe e testa** ruotano rigide attorno all'articolazione, senza piegarsi come gomma.
  Hanno una spalla (o anca) tonda e un contorno completo, che compare solo quando si muovono.
- **Il corpo sotto un arto spostato** viene ricostruito con la sagoma arrotondata e il suo contorno.
- **Coda e orecchie** restano morbide: si piegano.
- **Girarsi:** chi cambia direzione passa un attimo dalla posa di fronte, invece di ribaltarsi di colpo.
- **Effetti (cuori, stelline):** nascono intorno alla testa e non coprono mai la faccia.
- **Contorni rifatti identici al disegno:** spessore e colore delle linee vengono misurati sul disegno di ogni
  personaggio (niente linee più grosse o più chiare dove l'arto si stacca). Si possono forzare con
  `"linea_px"` e `"colore_linea"` nel `rig.json`.
- **Niente fantasmi:** appena un pezzo si muove (anche meno di 1°) il disegno originale sotto sparisce, quindi non
  restano doppie orecchie o doppi contorni.
- **Oggetti in mano:** la zampa li stringe con un bordo netto, non diventano mai trasparenti.
- **Andatura a salti** (`"andatura": "salti"` nel personaggio, es. i conigli): saltelli a zampe unite, schiacciata
  all'atterraggio e allungata in volo, invece dei passi a forbice.
- **Camminata:** il passo cresce alla partenza e si chiude all'arrivo (le zampe non si fermano a metà passo).
- **Caduta da cartone:** scivolone con saltino, botta sul sedere con schiacciamento e rimbalzo, dondola stordita
  con le stelline che girano sopra la testa, poi si rialza scrollandosi.
- **Gesti calibrati per il disegno:** `pensa` (testa piegata, zampa che picchietta), `evviva` (braccia in alto
  ai lati della testa), senza pose che spezzano il personaggio.
