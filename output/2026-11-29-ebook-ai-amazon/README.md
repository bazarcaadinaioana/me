# Edizione Amazon — "Intelligenza Artificiale per Guadagnare Online" / "Make Money Online with AI"

Autrice: **Irina B.** · Novembre 2026

Edizione pensata per **Amazon KDP**, diversa da quella venduta su Etsy (`output/2026-11-26-ebook-guadagnare-con-ai/`), che resta invariata.

## Cosa cambia rispetto all'edizione Etsy

| | Edizione Etsy | Edizione Amazon |
|---|---|---|
| Titolo IT | Guadagnare con l'Intelligenza Artificiale | **Intelligenza Artificiale per Guadagnare Online** |
| Titolo EN | Make Money with Artificial Intelligence | **Make Money Online with AI** |
| Copertina | Scura, oro, elegante | **Fotografica: laptop con ologramma di rete neurale (immagine generata), titolo bianco e arancio, stile bestseller business** |
| Capitoli | 40 | **44** (+ tecniche avanzate di prompt, documenti/dati/agenti, sistema di lavoro settimanale, errori più costosi) |
| Parole (per lingua) | circa 44.300 | **circa 50.400** |
| Altro | — | Ogni metodo ha "Come far crescere l'attività" + domande frequenti; ogni tutorial ha "Problemi comuni e soluzioni"; nuova appendice "Modelli pronti"; introduzione riscritta; colori interni coordinati alla copertina |
| Pagine (PDF) | 235 / 231 | **268 / 265** |

Nel libro non c'è alcun riferimento a come è stato realizzato. Il colophon contiene solo l'avvertenza standard della saggistica business: finalità informative, rimando a un professionista per fisco e diritto, esempi come simulazioni.

## File

| Cosa | File |
|---|---|
| Ebook PDF (lettura) | `consegna/Intelligenza-Artificiale-per-Guadagnare-Online-IT.pdf` · `consegna/Make-Money-Online-with-AI-EN.pdf` |
| Ebook Kindle (EPUB) | `consegna/*.epub` |
| Copertine ebook KDP (JPG 1600×2560) | `consegna/kdp/*-copertina-ebook-1600x2560.jpg` |
| Cartaceo: interno 6×9 | `consegna/kdp/*-cartaceo-interno-6x9.pdf` (267 / 264 pagine) |
| Cartaceo: copertina completa (retro, dorso, fronte) | `consegna/kdp/*-copertina-cartaceo-268pag.pdf` · `…-264pag.pdf` |
| Scheda con tutti i campi KDP, descrizioni HTML, parole chiave, prezzi | `consegna/kdp/SCHEDA-KDP.md` |
| Copertine in altri formati e immagini promozionali | `copertine/`, `promo/` |

## Ricostruire

```bash
python3 build/diagrammi.py immagini
python3 build/grafiche.py            # copertine
python3 build/kdp.py svg             # diagrammi PNG per Kindle
python3 build/build.py it && python3 build/build.py en
python3 build/kdp.py copertine       # copertine KDP (dorso calcolato sulle pagine)
python3 build/build.py it && python3 build/build.py en   # di nuovo, per includere la copertina JPG nell'EPUB
```

Le aggiunte rispetto all'edizione Etsy sono in `sorgenti/aggiunte-*.md`, `sorgenti/crescita-*.md`, `sorgenti/aggiunte2-*.md` e sono già state inserite nei sorgenti con `build/inserisci.py` (non va rieseguito).
