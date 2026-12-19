# Revisione 15: line editing da madrelingua americana, capitoli 1–5
*Luna, 19 dicembre 2026*

Ho riletto i capitoli 1–5 tre volte, ciascuno con un obiettivo diverso:
1. per intero, come una lettrice;
2. scena per scena, controllando chi parla, dove e quando siamo, i passaggi da una scena all'altra e la logica;
3. riga per riga: grammatica, punteggiatura secondo il Chicago Manual of Style (CMOS), idiomi, scelta delle parole, ritmo, ripetizioni entro circa 200 parole (anche con uno script), pronomi ambigui, modificatori mal collocati, tempi verbali, naturalezza dei dialoghi e refusi.

Ho rispettato le decisioni delle revisioni 7–14, in particolare quelle della revisione 13: calendario, battute del Lar e di Mimmo in tondo, filo grigio-oro, rocchetto d'argento, niente contrazioni per il Lar, Angela e gli italiani anziani.

Gli interventi sono minimi: dopo ogni modifica ho riletto il paragrafo intero e quelli vicini. Non ho fatto commit e non ho toccato `kdp/`.
Copia dei capitoli com'erano prima: `/tmp/claude-0/s/008400734252/scratchpad/bak15/`.
**Da fare dopo:** rigenerare `kdp/manoscritto.md` (e quindi epub, docx e pdf).

## Conteggio

| Cap. | Correzioni |
|---|---|
| 01 | 0 |
| 02 | 2 |
| 03 | 0 |
| 04 | 2 |
| 05 | 2 |
| **Totale** | **6** |

Il testo arrivava già molto pulito dopo otto passaggi, quindi ho corretto solo ciò che una lettrice o un editor americano noterebbe davvero: un inciampo di sintassi, un modificatore mal collocato, due incoerenze di logica interna, un caso di regola di voce e una ripetizione.

## Registro completo (PRIMA → DOPO)

### Capitolo 1
Nessuna correzione. Ho controllato la cronologia (martedì → domenica → lunedì, "late-May rain", "fifteenth of June"), l'eco "nineteen years only buys you so much" (poi ripresa nel cap. 5), le contrazioni (Mr. Kwan è asciutto ma può usarle; il notaio non ne usa) e la grafia americana.

### Capitolo 2
1. "…so close together that the laundry **hung** from the upper windows nearly met in the middle." → "…the laundry **hanging** from the upper windows nearly met in the middle."
   *Motivo:* con "hung" la frase porta fuori strada, perché la lettrice legge "the laundry hung" come verbo principale e poi trova "met". Con il participio presente si legge al primo colpo.
2. Insegna del forno: "*Since 1971. **Don't** ask for the recipe.*" → "*Since 1971. **Do not** ask for the recipe.*"
   *Motivo:* l'insegna è la voce di Angela, che non usa mai contrazioni. In più, la forma piena suona più perentoria e più "tradotta dall'italiano", quindi la battuta funziona ancora meglio.

### Capitolo 3
Nessuna correzione. Ho controllato i conti degli anni: Traiano corrisponde a "one thousand nine hundred and some"; il 1946 più "eighty years" porta a oggi; da Rosa a undici anni a Rosa a quarantotto passano "thirty-seven years". Ho controllato anche la lunghezza dello strappo, "almost to the elbow", che è coerente con il cap. 8 e il cap. 20. Mattia usa qualche contrazione, come deciso nelle revisioni precedenti.

### Capitolo 4
3. "She had been too tired the night before to really look at **it**—two rooms above the shop…" → "…to really look at **the place**—two rooms above the shop…"
   *Motivo:* "it" rimandava a "the room" della frase prima (una stanza sola), ma subito dopo l'inciso parla di due stanze. "The place" comprende tutte e due.
4. "…and there was a hole **near one corner the size of a coin**, with the stitches around it…" → "…and there was a hole **the size of a coin near one corner**, with the stitches around it…"
   *Motivo:* modificatore mal collocato. Così com'era, sembrava che fosse l'angolo a essere grande come una moneta.

### Capitolo 5
5. "He was **sitting down** on the counter now with his legs dangling, **as though he'd needed to sit**." → "He was **sitting** on the counter now with his legs dangling, **as though standing had become too much**."
   *Motivo:* "sitting down… needed to sit" era una ripetizione nella stessa frase, e "sitting down" indica il gesto, non la posizione. La nuova chiusa dice la stessa cosa (il Lar è sfinito) senza riprendere "as if his legs had given out", che è già nel cap. 6.
6. "A small, grumpy, **nearly transparent** old man in a bedsheet…" → "A small, grumpy, **not-quite-solid** old man in a bedsheet…"
   *Motivo:* incoerenza interna. Poche righe prima il Lar torna "solid again. Mostly", con solo i bordi un po' sfocati, quindi non può essere "nearly transparent". "Not-quite-solid" riprende quel "Mostly". Ho scartato "faintly" e "slightly see-through" perché avrebbero ripetuto "a faint transparency" e "slightly out of focus" del paragrafo sopra.

## Controllato e lasciato com'è, di proposito
- **Il corsivo nelle battute gridate** ("*PUT. THAT. DOWN.*", cap. 2; "*Fur!*", "*Thief!*"; "*Rosa,*"; "*This one has the hands.*" del cap. 3, che è una citazione di Nonna). In tutto il libro il corsivo segna le battute gridate o enfatiche di tutti i personaggi (cap. 6 "*It was not just a lining…*", cap. 11 "*YOU,*", cap. 13 "*Up!*"). Non è la vecchia convenzione "battute del Lar in corsivo" eliminata nella revisione 13, quindi l'ho lasciato.
- **"Her heart was going like a sewing machine at full speed"** (cap. 2) e **"humming like a sewing machine on a long seam"** (cap. 1): sono due similitudini a circa 3.000 parole di distanza e con significati diversi. In un romanzo sulla sartoria sono coerenti; nel cap. 19 la ripetizione era già stata tolta nella revisione 13.
- **"She was seventy-four"** (cap. 2): Rosa non può sapere l'età di Angela al primo sguardo, ma la narrazione è onnisciente in modo leggero ("She would later insist…"), quindi va bene.
- **"…since Nonna Assunta, and Nonna Assunta had been dead since March"** (cap. 1): la ripetizione è voluta, perché è la battuta che chiude la frase.
- **"reappearing at her elbow on the counter"** (cap. 3): era già un dubbio della revisione 11. Funziona perché la bottega è stretta e il bancone arriva vicino alla porta.
- **"Then Angela reached out without looking, and tore…"** (cap. 4): il CMOS toglierebbe la virgola, ma qui la pausa serve al ritmo della scena, quindi l'ho tenuta.
- **"a pale blue bundle", "a fine pale blue wool"**: il CMOS accetta anche la grafia senza trattino. Il libro la usa in modo uniforme, quindi non l'ho cambiata.
- **Grafia americana** (gray, color, toward, gotten): uniforme. Niente doppi spazi, trattini doppi o virgolette tipografiche miste.
- **Decisioni da rispettare**: "Benedetti Tailoring", "Genoa newspaper", "First Communion", "five-euro bill", "Nonna's good scissors", "until the middle of August". Sono tutte presenti e corrette.

## Dubbi per l'autrice
1. **Insegna "Do not ask for the recipe"** (correzione 2): se l'autrice preferisce la forma da cartello, più colloquiale ("Don't"), si può tornare indietro senza danni. La regola sulle contrazioni vale in senso stretto per i dialoghi, non per le scritte.
2. **"The second hour of the day"** (cap. 4): è il modo di contare le ore dei Romani, quindi a inizio giugno sono circa le 7–8 del mattino. "Late" è ironico, perché Assunta si alzava prima dell'alba. Funziona, ma la lettrice americana potrebbe non cogliere il riferimento. Se si vuole, si può aggiungere un appiglio, per esempio "The second hour of the day, by any sensible reckoning."
