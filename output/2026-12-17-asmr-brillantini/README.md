# ASMR con i brillantini: il panda che lavora a maglia (17/12/2026)

Video ASMR dai 17 video con i pennarelli glitter (Drive › "ginger video", IMG_0525–0548, circa 14,5 minuti di girato,
in gran parte in 4K). La lavorazione segue la prova approvata in chat dalla titolare.

## I video
| File (`social/`) | Durata | Contenuto |
|---|---|---|
| `ASMR-brillantini-completo.mp4` | 75 s | sciarpa → frange → gomitolo → zampe → orecchie → ferri → gomitoli → occhio → cesto → pelliccia → **pagina finita** |
| `ASMR-brillantini-sciarpa.mp4` | 21 s | la sciarpa a maglia color rame |
| `ASMR-brillantini-gomitoli.mp4` | 17 s | i gomitoli verdi, blu e lilla nel cesto |
| `ASMR-brillantini-orecchie.mp4` | 19 s | le orecchie, rosa e arancio |

- **`social/`**: per Reels, TikTok e Shorts. 1080×1920, 30 fps, H.264 a 8 Mbit/s, AAC 256 kbps a 48 kHz.
- **`master/`**: alta qualità (CRF 14, AAC 320 kbps). Non sono nel repository perché troppo pesanti: sono stati
  inviati in chat, vanno scaricati e salvati su Drive.

## Lavorazione (richieste della titolare)
- **Luce:** quella originale, nessuna correzione di colore.
- **Stabilizzazione:** "a treppiede" (vid.stab), con il minimo ritaglio necessario. Il finale (0548) non è
  stabilizzato, perché è una panoramica voluta sulla pagina finita.
- **Ripresa continua:** i momenti in cui il pennarello è alzato e la mano si sposta sono tagliati (pause oltre 0,3 s),
  quindi si passa direttamente da un tratto al successivo. Tra un video e l'altro, dissolvenza di 0,3 s.
- **Audio:** solo il suono del pennarello. Rumore di fondo ridotto, respiro tolto (resta solo la componente "a
  impulsi" dei tratti), micro-dissolvenze di 20 ms sui tagli per non avere click. **Volume morbido**: circa -22/-24
  LUFS, con un limitatore che evita i picchi. Nessuna musica, nessun suono aggiunto.

Script: `studio/asmr_continuo.py` (scene continue), `studio/asmr_finale_brillantini.py` (montaggio),
`studio/asmr_audio_v2.py` e `studio/asmr_audio_v3.py` (audio).

## Note
- Gli occhi (0537, 0538) hanno tratti piccolissimi e quasi muti: nel completo c'è solo un pezzo di 0537, e il video
  breve "occhi" è stato sostituito da "orecchie".
- Il 0539 ha pochi tratti udibili: nel completo e nei "gomitoli" ne restano circa 3 s.
- Clip non usate: 0532 (6 s, inquadratura larga di una fase precedente), 0538 (quasi muta).
