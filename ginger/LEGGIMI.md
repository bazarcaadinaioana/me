# Ginger — video "coloriamo insieme"

**Ginger** è la panda rossa protagonista dei libri da colorare *Cozy Ginger Studio* su amazon.com
(progetto `bazarcaadinaioana/kdp-libri-da-colorare`): *Ginger's Cozy Winter* (ASIN B0HTZX6W83) e
*Ginger's Cozy Spring* (ASIN B0HVPVC9CY), 9,99 $. Il suo amico è Snowy il coniglietto.
Mercato USA → **testi dei video in inglese**. Mai scrivere "disegnato a mano" (le illustrazioni sono fatte con l'AI).

Dalle clip in cui la titolare colora nascono
video pronti da pubblicare (9:16, 1080x1920), in due versioni:

| Video | Com'è |
|---|---|
| `ginger-asmr.mp4` | tempo reale, **suono vero delle matite** ripulito dal fruscio, i momenti più belli scelti lungo tutta la colorazione, finale sul disegno finito con il titolo (~45 s) |
| `ginger-rilassante.mp4` | **time-lapse**: si apre col disegno finito ("From blank to cozy"), poi dal foglio bianco al risultato (~30 s). Audio: musica se c'è, altrimenti il fruscio vero delle matite |
| `copertina.jpg` | il disegno finito con il titolo, per la copertina del reel |

Il montatore fa da solo: toglie pause, mani lontane e scossoni; **sistema luce e bianco** usando il
foglio bianco come riferimento (via la luce gialla o blu della lampada, schiarisce le riprese scure);
riduce la grana; colori un po' più vivi e caldi; nitidezza; pulisce l'audio (fruscio, ronzii) e porta
il volume al livello giusto per Instagram/TikTok; mette scritte eleganti fuori dalle zone dei pulsanti.

## Come mandare le clip
1. Metti i video di una pagina in una **cartella di Google Drive** (originali, non da WhatsApp: WhatsApp li rovina).
2. Condividi la cartella come **"Chiunque abbia il link"** e incolla il link in chat, con il nome della pagina
   (es. "pagina della volpe").
3. In alternativa, per clip piccole (sotto 25 MB), caricale su GitHub in `ginger/clip/<nome-pagina>/`.

## Cosa fa l'agente (Stella)
```bash
python3 studio/scarica.py "<link>" ginger/clip/<nome-pagina>/
python3 studio/colora.py ginger/clip/<nome-pagina>/          # → output/AAAA-MM-GG-ginger-<nome-pagina>/
```
Poi guarda i fotogrammi, sistema la `scheda.json` se serve, rifà il montaggio e prepara le didascalie
(Benji) nel `README.md` della cartella di output. I video finiti si salvano nel repository (le clip grezze no).

## scheda.json (facoltativa, nella cartella delle clip)
```json
{
  "titolo": "Ginger's Cozy Spring",
  "sottotitolo": "a red panda coloring book",
  "gancio_asmr": "Color with me",
  "gancio_rilassante": "From blank to cozy",
  "finale": "Cozy Ginger Studio",
  "durata_asmr": 45,
  "durata_rilassante": 30,
  "inquadratura": "auto",
  "foto_finale": "finito.jpg",
  "musica": "musica.mp3",
  "taglia": {"IMG_0412.MOV": [5, 600]}
}
```
| Campo | Cosa fa |
|---|---|
| `inquadratura` | `auto` (verticale = a tutto schermo, orizzontale = disegno intero con fondo sfocato), `riempi`, `intera` |
| `fuoco_x`, `fuoco_y` | con `riempi`, dove tagliare (0–1) |
| `foto_finale` | foto o scansione del disegno finito: il finale viene più bello di un fotogramma |
| `momento_finale` | in alternativa, il secondo dell'ultima clip in cui si vede il disegno finito senza mani |
| `taglia` | per ogni clip, i secondi da tenere `[inizio, fine]` |
| `audio_rilassante` | `auto`, `musica`, `matite`, `muto` |
| `luce`, `colore`, `pulizia_video`, `pulizia_audio` | intensità delle correzioni (1 = normale, 0 = spente, 1.5 = più forti) |
| `testi` | `false` per video senza scritte |

## Consigli per registrare (così il risultato è ancora più bello)
- **Telefono fermo dall'alto** (treppiede o supporto), in **verticale**, foglio intero in quadro.
- Luce di giorno vicino a una finestra o una lampada bianca; meglio due luci ai lati per non avere ombre della mano.
- **Modalità aereo** e niente musica in casa: per l'ASMR conta il silenzio. Il telefono vicino al foglio sente meglio la matita.
- Alla fine **togli le mani e lascia il disegno finito 3 secondi** (oppure manda una foto del disegno finito): diventa il finale e la copertina.
- Registra in 1080p o 4K a 30 fps; niente HDR se il telefono lo permette (comunque viene corretto).
