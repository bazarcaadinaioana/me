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

### Azioni (si possono combinare nella stessa riga)
| Campo | Cosa fa |
|---|---|
| `"chi": "bruno", "dice": "…"` | battuta con voce, bocca animata e sottotitolo |
| `"narratore": "…"` | voce del narratore |
| `"emozione"` | `felice`, `neutro`, `triste`, `sorpreso`, `arrabbiato`, `paura` |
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
| `"file_voce": "voci/riga3.wav"` | usa una voce registrata (o fatta con un servizio esterno) al posto di quella automatica |

### Musica
`allegra`, `avventura`, `dolce`, `nanna` (ninna nanna in 3/4), `natale` (con campanelli), oppure `null`
per niente musica. Cambia `"seme_musica": 12` per avere un'altra melodia con lo stesso stile.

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
- `motore/audio.py` — voci, musica originale, effetti sonori
- `font/` — Fredoka (licenza OFL, libera anche per uso commerciale)
