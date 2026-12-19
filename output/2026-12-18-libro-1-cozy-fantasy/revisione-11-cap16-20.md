# Revisione 11: line editing da madrelingua americana, capitoli 16–20, epilogo, pagine iniziali e finali
*Luna, 19 dicembre 2026*

Ho letto ogni capitolo tre volte, con tre sguardi diversi:
1. tutto di seguito, come una lettrice;
2. scena per scena: legami tra i paragrafi, chi parla, dove e quando siamo, salti logici;
3. riga per riga: grammatica, punteggiatura (CMOS), scelta delle parole, ritmo, ripetizioni, pronomi, tempi verbali, naturalezza dei dialoghi.

Ho riletto ogni paragrafo modificato. Ho rispettato le decisioni delle revisioni 7–10 e le regole sulle voci: il Lare senza contrazioni; l'inglese storpiato di Mimmo; Angela, Beppe, Ornella e gli italiani anziani senza contrazioni. Nel `manoscritto.md` ho toccato solo le pagine iniziali e finali, mai i capitoli. Niente commit. Le copie dei file com'erano prima sono in `/tmp/claude-0/s/008400734252/scratchpad/rev11/bak/`.

**Giudizio:** i capitoli 16–20 sono puliti e scorrono bene. Gli interventi servono a tre cose:
- risolvere due incongruenze: la lunghezza dello strappo e "exactly one person";
- far parlare Nonna e la Befana come gli altri italiani anziani;
- inserire bene il paragrafo sulla cittadinanza, che era stato incollato in un paragrafo che parlava d'altro.

## Correzioni per parte
| Parte | Correzioni |
|---|---|
| Cap. 16 | 0 |
| Cap. 17 | 2 |
| Cap. 18 | 1 |
| Cap. 19 | 3 |
| Cap. 20 + Epilogo | 7 |
| Pagine iniziali e finali (manoscritto.md) | 0 |
| **Totale** | **13** |

## Registro completo (PRIMA → DOPO)

### Cap. 16: nessuna correzione
Ho controllato riga per riga e non ho trovato errori. Lascio "fit him like water", che riprende "hung on him like water" del cap. 5 (è il motivo dei vestiti di Leonardo), anche se quattro righe prima c'è "like water rising in a well" (il richiamo al grembiule di Beppe, cap. 9). Tutti e due sono richiami voluti.

### Cap. 17
1. she says *I'm tired, Mattia, I think I'll sit in the window for a while.* → she says *I am tired, Mattia. I think I will sit in the window for a while.* — Nonna, anche quando qualcuno la cita, parla sempre senza contrazioni ("I am not making a jacket", "it will not work"). Ho tolto anche la virgola che univa due frasi complete (comma splice).
2. They say *I need time* and *I'm tired* → They say *I need time* and *I am tired* — è la stessa citazione ripresa due righe dopo: deve restare identica.

### Cap. 18
3. turned the sign to *OPEN* → turned the sign to OPEN — nel cap. 6 il cartello "CLOSED" è in tondo maiuscolo: ho uniformato.

La frase di Nonna appena aggiunta, "(yes, I know; I have always known; Angela and I have been planning it for two years, and we are both very good at planning)", si inserisce bene nel contesto. È coerente con la vedovanza di Mattia (4 anni) e con il tono ironico della lettera. Non ho cambiato niente.

### Cap. 19
4. Rosa had told exactly one person. → Rosa had told exactly one person in Castellare. — alle 3 di notte l'aveva già detto a Giulia (cap. 18): la frase era falsa alla lettera.
5. and the honey-colored jacket on her shoulders. → and Nonna's jacket on her shoulders. — nel capitolo "honey-colored" compariva 5 volte, due delle quali a meno di 40 righe di distanza. Così è anche più affettuoso.
6. wiping her eyes on the sleeve of the honey-colored jacket, → wiping her eyes on her sleeve, — stessa ripetizione. Ho evitato "new jacket" perché nel cap. 20 Rosa dice "It's old".

### Cap. 20 + Epilogo
7. the long rip down the right sleeve—from the cuff almost to the elbow, a few inches longer since the day it had caught on that branch up on the terraces— → the long rip down the right sleeve—from the cuff to just past the elbow now, a few inches longer than before it had snagged on that branch up on the terraces— — c'era un errore di logica: nel cap. 3 lo strappo arriva già "almost to the elbow" e nel cap. 8 si allunga di "a few more inches", quindi non può essere ancora "almost to the elbow". "Longer since the day" suonava zoppo. "Snagged" è il verbo usato nel cap. 8.
8. running up the inside of it, from the cuff almost to the elbow. → running up the inside of it, from the cuff to just past the elbow. — lunghezza uguale a quella della correzione 7.
9. **Epilogo, ordine dei paragrafi.** Il paragrafo sulla cittadinanza era stato incollato in testa al paragrafo che parlava di soldi e laboratori ("…The whole town knew by Sunday. The last of the money for the walls…"). Così due argomenti diversi stavano in un solo blocco. Ora l'ordine è questo:
   - accordo con Sacchi e clausola *Castellare comes first*;
   - soldi e laboratori per gli ospiti, che sono il seguito naturale dell'accordo;
   - cittadinanza, in un paragrafo a sé.

   La cittadinanza porta dritta alla telefonata a Mr. Kwan ("to tell him she was not coming back"). Il testo non è cambiato, solo l'ordine.
10. Don Aurelio had found her father's baptismal record … so that Rosa's application → Don Aurelio had found Rosa's father's baptismal record … so that her application — ora il paragrafo segue quello del chirurgo di Amburgo, quindi "her" in apertura non aveva un referente chiaro.
11. "I'm told you mend things here." → "I am told you mend things here." — la Befana è la più anziana delle italiane: deve parlare senza contrazioni come Angela, Ornella e Nonna. Suona anche più antica e solenne.
12. "I don't have much time," → "I do not have much time," — stesso motivo.
13. And I can't fly with a torn shawl. → And I cannot fly with a torn shawl. — stesso motivo.

### Pagine iniziali e finali (`kdp/manoscritto.md`): nessuna correzione
Ho riletto copyright, dedica e nota dell'autrice: sono corretti e naturali, con "drystone walls" già uniformato.

## Passaggi aggiunti di recente: controllo di come si legano al resto
- **Lettera di Nonna (cap. 18):** regge, vedi sopra.
- **Le domeniche di Mattia:** segue bene "because he had decided that a wedding counted". Il matrimonio è sabato 19 dicembre, quindi la giacca "for Sundays" e la battuta tornano. "That same jacket, as instructed" richiama il biglietto "For Sundays".
- **"Castellare comes first":** è chiaro. "Leonardo had initialed it" si riferisce alla clausola.
- **Cittadinanza:** è coerente con il cap. 10. Il padre di Rosa aveva vent'anni nel 1970, quindi è nato nel 1950, come il battesimo nel registro. Ora sta in un paragrafo a sé (correzione 9).
- **Frase della manica (cap. 20):** corretta con le correzioni 7 e 8.

## Dubbi (non ho cambiato niente)
1. **Il biglietto di Nonna nel cap. 20** ("Don't let that fool you. It's only…") ha ancora le contrazioni, come deciso nella revisione 7. Dopo le correzioni 1–2 però è l'unico punto in cui Nonna le usa. Se si vuole uniformare: "Do not let that fool you. It is only that nobody has knocked properly in a long time."
2. **"silver thread"** (cap. 16, 18, 20, e anche cap. 9 e 15). Nel cap. 2 il filo è "of no particular color… gray… gold", mentre d'argento è il rocchetto. Una lettrice lo legge come "il filo del rocchetto d'argento", quindi regge. Se si corregge, va fatto in tutti i capitoli insieme (proposta 9 del report di coerenza).
3. **Il corsivo per le battute del Lare e di Mimmo** dal cap. 15 in poi (proposta 13 del report di coerenza). È una scelta tipografica che riguarda tutto il libro: non l'ho toccata.
4. **"like a sewing machine on a long seam"** (cap. 19) ripete alla lettera la similitudine del cap. 1. Può essere un richiamo voluto. In alternativa: "like a treadle under a hurried foot".
5. **"her face crinkled up like a walnut"** (la Befana): Beppe è "the walnut man". In alternativa: "like a winter apple".
6. **"His face was open. Not like a door. Like a window."** (cap. 20) riprende un'immagine usata per Nicolò nel cap. 6. Gioca però con "a face like a closed door", quindi l'ho lasciata.
7. **"caught by a small brown hand"**, **"grandpa"** in minuscolo, **"bridesmaid"**: restano i dubbi della revisione 9.
8. **`kdp/manoscritto.md` (capitoli) e i file epub, docx e pdf** vanno rigenerati dai capitoli: le correzioni di questa revisione sono solo in `capitoli/`.

## Controllato senza trovare errori
- **Cronologia:**
  - sabato 8, domenica 9, il 10 a mezzanotte, 00:12 dell'11;
  - "forty-one hours" senza dormire;
  - 3:00 in Italia = 19:00 a Denver;
  - 13:00 = 7:00 a Boston;
  - 51 anni e 3 mesi per Ornella, sposa di 72 anni.
- **Cifre:** 18.000, poi 12.000, 10.000, 8.000/7.000; 600 dollari.
- **Voci:** nessuna contrazione per il Lare, Angela, Ornella, Mirko, Don Aurelio, Mr. Kwan e Giulia quando cita Nonna.
- **Decisioni già prese, tutte rispettate:** "Benedetti Tailoring", "Genoa", "drystone wall", "First Communion", "Communion jacket", "bills", "Nonna's good scissors"; le parole italiane ammesse; le barre rovesciate nel cartello dell'epilogo e nello striscione del cap. 18.
