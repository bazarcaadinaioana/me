# ASMR "Ginger": colorare il panda rosso (17/12/2026)

Video ASMR dai video della cartella Drive **"ginger video"** (IMG_0360–0380). Prova approvata dalla titolare in chat il 17/12.

## I video
| File (`social/`) | Durata | Contenuto |
|---|---|---|
| `ASMR-ginger-completo.mp4` | 91 s | tutta la pagina che si colora: lampada → barattoli → marshmallow → cacao → cuore → giallo → panda |
| `ASMR-ginger-lampada.mp4` | 18 s | la lampada gialla e verde |
| `ASMR-ginger-cacao.mp4` | 22 s | la tazza e il barattolo di cacao |
| `ASMR-ginger-panda.mp4` | 20 s | il panda in arancione, da lontano e in primo piano |

- **`social/`**: per Instagram Reels, TikTok e YouTube Shorts. Formato 1080×1920, 30 fps, H.264 a 8 Mbit/s, audio AAC 256 kbps a 48 kHz.
- **`master/`**: alta qualità (H.264 CRF 14, AAC 320 kbps), per archivio o per rimontare. I file non sono nel repository
  perché troppo pesanti (il completo pesa 198 MB): sono stati inviati in chat, vanno scaricati e salvati su Drive.
- Il completo dura 91 s: va bene per i Reels (fino a 3 minuti), TikTok e YouTube (i Shorts arrivano fino a 3 minuti).

## Lavorazione
- **Luce:** quella originale, senza correzioni di colore. Solo una leggera nitidezza sulle linee.
- **Stabilizzazione:** "a treppiede" (vid.stab): ogni ripresa è bloccata sulla pagina, con il minimo ritaglio necessario
  per non avere bordi neri.
- **Audio, solo il pennarello:**
  1. tolti i rimbombi e ridotto il rumore di fondo, con il profilo preso dai momenti silenziosi della stessa clip;
  2. respiro tolto: resta solo la parte "a impulsi" (i tratti), il soffio continuo viene eliminato, e tra un tratto e
     l'altro c'è silenzio;
  3. leggera brillantezza sopra i 5 kHz, compressione dolce, volume uniforme (circa -16/-19 LUFS).

  Nessuna musica, nessun suono aggiunto: si sentono solo i tratti veri.
- **Montaggio:** riprese continue a velocità reale. I tagli cadono quando il pennarello si alza dal foglio, con
  dissolvenze di 0,25 s. Nessuna scritta, nessun logo.

Script nello studio: `studio/asmr_audio_v2.py`, `studio/asmr_audio_v3.py`, `studio/asmr_finale.py`.
Prove: `prove/` (quella approvata è `prova-ASMR-10s-v2-senza-respiro.mp4`).

## Limiti
- Per togliere del tutto il respiro si perde un po' del corpo grave del tratto: il suono è più "asciutto". La titolare
  ha approvato questa scelta.
- Non è stato usato un software di restauro audio con l'AI (tipo iZotope RX): non è disponibile qui.
- Clip scartate: 0360 (sfoglio, mostra un'altra pagina), 0366 (la mano quasi non si vede), 0376 (meno di 1 s).
