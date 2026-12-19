# Revisione 11: editing di riga e di contesto, capitoli 11–15
*Luna, 19 dicembre 2026*

Lavoro da line editor e correttrice di bozze americana (Chicago Manual of Style, Merriam-Webster). Ho letto ogni capitolo prima per intero come una lettrice, poi scena per scena (passaggi, chi parla, dove e quando siamo, logica, cronologia) e infine riga per riga (grammatica, punteggiatura, scelta delle parole, ritmo, ripetizioni, pronomi ambigui, naturalezza del dialogo). Ho controllato in particolare che i passi appena aggiunti (le battute di Mimmo nel cap. 11 e il dialogo Rosa–Mattia sulle terrazze nel cap. 12) si fondano con il testo intorno.

Ho rispettato le decisioni delle revisioni 7–10 e quelle già prese ("Benedetti Tailoring", "Genoa", "First Communion", "Communion jacket", "bills", parole italiane ammesse). Il Lar resta senza contrazioni, Angela, Beppe e Ornella parlano un inglese semplice senza contrazioni, Mimmo mantiene l'inglese spezzato e "Miss Rosa". Le righe dei file sono le stesse di prima. Nessun commit.

Copia dei file prima della revisione: `/tmp/claude-0/s/008400734252/scratchpad/rev11/bak/`.

**Giudizio:** il testo era già pulito dopo la revisione 9. Le correzioni riguardano la logica (dettagli che fanno fermare una lettrice attenta), un'ambiguità di sintassi, due ripetizioni e la fusione del nuovo dialogo con Mattia.

## Conteggio
| Capitolo | Correzioni |
|---|---|
| Cap. 11 — Something in the Night | 2 |
| Cap. 12 — Ornella's Dress | 4 |
| Cap. 13 — The Storm | 1 |
| Cap. 14 — The Pen | 1 |
| Cap. 15 — The Line Down Via dei Sarti | 1 |
| **Totale** | **9** |

## Registro completo delle modifiche (PRIMA → DOPO)

### Cap. 11 — Something in the Night
1. "three hundred years old and a long way from home, standing on her grandmother's cutting table" → "three hundred years old and a long way from Naples, standing on her grandmother's cutting table" — *ripetizione: "homesick… from home" nella stessa frase, subito dopo "It smell like home"*
2. "Beside the curtains, on the cutting table, was a single gold coin." → "Beside the curtains lay a single gold coin." — *ripetizione: la frase prima finisce con "folded neatly on the cutting table"*

### Cap. 12 — Ornella's Dress
1. "They were nineteen and twenty-one that year, Ornella said. Silvio was a fisherman's son, quiet…" → "Silvio was a fisherman's son, Ornella said, quiet…" — *logica e chiarezza: "that year" messo prima del racconto del fidanzamento ("It lasted three years") faceva pensare che avessero quell'età all'inizio della storia, non al matrimonio; e non era chiaro chi avesse 19 e chi 21 (era il dubbio 4 della revisione 9). Le età passano alla frase della proposta (vedi n. 2)*
2. "And then he asked her to marry him, on the harbor wall," → "And then, when he was nineteen and she was twenty-one, he asked her to marry him, on the harbor wall," — *ora l'ordine è cronologico e torna con i dati: Ornella 21 nel 1975 e 72 oggi, Silvio "of seventy"*
3. "A pause. "You don't seem to care either."" → "A pause. "You don't seem to mind either."" — *nel nuovo dialogo "care" si poteva leggere come "a te non importa di me", il contrario del complimento che Rosa sente; "mind" (a te non pesa il silenzio) dice esattamente quello che serve e rende credibile "the nicest thing anyone had said to her in years"*
4. "walking down the hill with her arms full of lemons," → "walking down the hill with her arms full of Angela's lemons," — *logica: subito dopo si dice che a ogni visita lui le regalava UN limone, e che ora ne ha tre sul davanzale; "le braccia piene di limoni" contraddiceva il regalo. Così si capisce che le braccia piene sono la commissione per Angela e il limone è il regalo per lei*

### Cap. 13 — The Storm
1. "at a thin dark line where the sea met the sky that looked to Rosa like nothing at all, and said," → "at a thin dark line where the sea met the sky—a line that looked to Rosa like nothing at all—and said," — *ambiguità: "that looked…" sembrava riferito al cielo e non alla linea scura*

### Cap. 14 — The Pen
1. "sitting at a desk just like this one, in a building probably not far from this one," → "sitting at a desk just like this one, in a building probably not far from here," — *ripetizione "this one… this one" nella stessa frase*

### Cap. 15 — The Line Down Via dei Sarti
1. "a small, neat, perfectly straight cut across the pocket, exactly the length of a bread knife." → "…exactly the width of a bread knife." — *logica: un taglio "piccolo" non può essere lungo quanto un coltello da pane (25 cm, più della tasca); la battuta funziona se il taglio è largo quanto la lama, cioè fatto con una coltellata*

## Verifica dei passi appena aggiunti
- **Mimmo (cap. 11):** "They tie the maids' apron strings to the chair legs" (il Lar) e "I make the lights go blink-blink, they think is the—the *wifi*" si fondono bene: la prima prepara "tied their shoelaces together" del racconto di Mimmo, la seconda mantiene il ritmo a tre (chiavi, candele, luci) e la chiusa "wifi". L'inglese spezzato è coerente con le altre sue battute. Nessuna modifica.
- **Rosa e Mattia sulle terrazze (cap. 12):** tempi verbali corretti (piuccheperfetto "she'd said", "he'd said" per un ricordo dentro il racconto al passato), voce di Mattia coerente (asciutto, poche parole, con contrazioni come dal cap. 8 in poi), il "household god" taciuto da Rosa è chiaro. Ho corretto solo "care" → "mind" e i limoni (n. 3 e 4 sopra). Ora il paragrafo scorre fino a "And when she left, both times, he had given her a lemon" e "She had three of them now" senza contraddizioni.

## Cosa ho controllato senza trovare errori
- **Cronologia:** Mimmo scoperto martedì–giovedì; Ornella arriva un lunedì di luglio e ritira l'abito l'ultimo sabato di luglio (25); la mattina dopo, domenica, la messa; Beppe vede la tempesta martedì 28, Rosa si sveglia alle 2 del 30 ("eleven days before the night of San Lorenzo"); elettricista venerdì, muratore sabato, conto domenica, Leonardo lunedì, Chiavari giovedì 6, "four days" al 10, la fila venerdì 7, "three days" e "three more nights" alla festa. Il volo del 14 agosto. Italia 3 di notte = Denver 7 di sera.
- **Numeri e dati:** €18.400, $600, venti per cento in più, trenta bottoni (15 vecchi e 15 nuovi), 43 persone, Rinaldi di nove anni nel 1971, Ornella 72 anni e Silvio 70, Chiara sedicenne, "nineteen centuries" per il Lar, Somerville/Boston, alluvioni del 1987 e 2011.
- **Voci:** il Lar senza contrazioni; Angela, Beppe, Ornella senza contrazioni; Mimmo spezzato con "Miss Rosa"; Mattia formale nel cap. 13 con qualche contrazione (arco del personaggio, come deciso).
- **Parole e decisioni:** "Benedetti Tailoring", "Genoa", "euro bills", "Communion jacket", ortografia americana, virgola seriale, trattini fuori dalle virgolette nelle battute interrotte da un gesto.

## Dubbi per l'autrice
1. **"Mimmo arriva a giugno, ma comincia a scucire solo a luglio"** (cap. 11). Si può leggere che è rimasto a guardare per qualche settimana prima di farsi notare, e il Lar non se ne è accorto. Non è un errore, ma una lettrice pignola potrebbe chiedersi perché il Lar non l'abbia sentito prima. Si può lasciare.
2. **"it had been a long week"** (cap. 11, martedì mattina): è colloquiale e accettabile (la settimana precedente), l'ho lasciato.
3. **"the good scissors"** (cap. 11, finale): Rosa ha le sue forbici buone (cap. 1) e ci sono "Nonna's good scissors" (cap. 20). Qui il contesto (il Lar ha appena detto "Not the good ones") rende la battuta chiara così com'è. Non ho aggiunto "Nonna's" per non cambiare il riferimento.
4. **Contrazioni di Silvio, Rinaldi e Leonardo:** lasciate come nella revisione 9 (dubbio 2).
5. **"since Thursday"** (cap. 14, Mimmo nascosto dal giovedì della tempesta): subito dopo la sezione si apre con "She went to Chiavari on Thursday" (il giovedì successivo). Si capisce dal contesto ("since the flood" nella frase prima); lasciato.
