# Revisione 15: capitoli 6–10, revisione di un madrelingua
*Luna, 19 dicembre 2026*

Ho riletto i capitoli 6–10 da editor madrelingua americano (CMOS, Merriam-Webster), in tre passaggi: prima ogni capitolo intero, da lettrice; poi scena per scena (chi, dove, quando, passaggi, logica); poi riga per riga (grammatica, punteggiatura, idiomi, ritmo, ripetizioni, pronomi ambigui, refusi).

Ho rispettato le decisioni delle revisioni 7–14. In particolare:
- il calendario della rev. 13 (Comunione domenica 28 giugno, mercato sabato 4 luglio, lezioni il lunedì e il giovedì, cap. 10 lunedì 13 luglio);
- le battute del Lar e di Mimmo in tondo;
- il filo grigio-oro e il rocchetto d'argento;
- il Lar, Angela, Beppe, Nonna e Don Aurelio senza contrazioni (ho controllato ogni loro battuta in questi capitoli: nessuna eccezione).

Il testo era già molto pulito dopo 14 passaggi, quindi gli interventi sono pochi e mirati. Ho riletto ogni paragrafo modificato insieme a quelli vicini. Non ho fatto commit.
Copia dei capitoli com'erano prima: `/tmp/claude-0/s/008400734252/scratchpad/bak15/`.

## Conteggi
| Cap. | Modifiche |
|---|---|
| 06 | 1 |
| 07 | 2 |
| 08 | 1 |
| 09 | 1 |
| 10 | 0 |
| **Totale** | **5** |

## Registro PRIMA → DOPO

### Cap. 6
| PRIMA | DOPO | Motivo |
|---|---|---|
| …worn for *his* First Communion in 1938 in this same church, and then by Nicolò's grandfather, and then by his father, and now it was his turn, on Sunday the twenty-eighth, … | …worn for *his* First Communion in 1938, and then by Nicolò's grandfather, and then by his father, and now it was his turn, in the same church, on Sunday the twenty-eighth, … | La scena si svolge nella bottega, quindi "this same church" non indicava nessuna chiesa. "In the same church", messo dopo "his turn", si riferisce chiaramente alla chiesa del bisnonno. |

### Cap. 7
| PRIMA | DOPO | Motivo |
|---|---|---|
| Rosa had been greeted eleven times, had her hand shaken four times, been kissed… | Rosa had been greeted eleven times, shaken hands four times, been kissed… | Nella serie retta da "had", "had her hand shaken" diventava un "had had" sottinteso, sgrammaticato all'orecchio. Ora tutti i participi dipendono in modo pulito da "had". |
| …kissed Rosa on the top of the head as if she were a small child, and narrowed her eyes. | …as if she were a small child, and then narrowed her eyes. | Il bacio affettuoso e lo sguardo sospettoso sono due momenti diversi. "And then" crea la pausa comica prima della battuta su Chiara. |

### Cap. 8
| PRIMA | DOPO | Motivo |
|---|---|---|
| …with Bruno padding at her side and occasionally leaning his massive weight against her leg in a way that seemed to be affection and also nearly knocked her into the wall. | …with Bruno padding at her side and every so often leaning his massive weight against her leg—out of affection, it seemed, and hard enough to nearly knock her into the wall. | La frase era sbilanciata: "in a way that… nearly knocked her" fa sì che sia il "modo" a spingerla contro il muro. La nuova versione è più idiomatica e chiude la frase sulla battuta. |

### Cap. 9 (Regole della Casa)
| PRIMA | DOPO | Motivo |
|---|---|---|
| She tucked it into the drawer under the counter, on top of the receipt book, … | She tucked the list into the drawer under the counter, … | Dopo la regola 5, "it" sembrava riferirsi all'ultima regola o al biscotto. "The list" è chiaro e non ripete "receipt", che compare già nella stessa frase. |

**Come si inserisce il blocco delle Regole.** L'ho controllato riga per riga e si inserisce bene:
- "he" dopo "Rosa noticed" si riferisce senza ambiguità al Lar;
- la regola 1 riprende il piattino di olive visto da Chiara poco prima;
- la regola 2 richiama il biglietto delle forbici del cap. 1 ("*or I will know*" → "*She will know.*");
- la regola 3 risponde al filo morso nel cap. 6;
- la regola 4 risponde al barattolo spostato da Chiara;
- la regola 5 riprende il biscotto di Chiara.

Il cassetto è lo stesso del biglietto da visita di Leonardo: nel cap. 5 il biglietto sta "beneath the receipt book", qui la lista sta "on top of" il libretto. Il contrasto funziona, anche se nessuno lo dice. Il tempo regge: è "That night", lunedì 6 luglio, e "Beppe came on Tuesday" è il giorno dopo.

### Cap. 10
Nessuna modifica. La lettera, la scena con Don Aurelio e il finale sono puliti. Date e età tornano: Aurelio ha 20 anni nel 1971 e 75 nel 2026; Nonna è vedova a 38 anni; la prima lettera è di febbraio (cap. 1); la scadenza è "the eleventh of August".

## Controlli fatti senza trovare problemi
- Calendario: "more than two weeks", "Wednesday afternoon before the Communion", "Sunday the twenty-eighth", "wrung out for three days", "the Monday after the market", "Three days late… now it is Friday", "for the second time in a week" (dal 4 al 10 luglio), "a Monday in the middle of July". Tutto coerente con la tabella della rev. 13.
- Grafie della scheda di stile: Genoa, drystone walls, First Communion, Communion jacket, Benedetti Tailoring, Nonna's good scissors, "until the middle of August"; corsivo solo alla prima occorrenza di *trofie*, *farinata* e *pansoti*; "Mm," in tondo.
- Il filo è "gray-gold" (cap. 9, due volte), il rocchetto è "silver spool".
- Grafia tipografica: nessuna virgoletta curva mescolata a quelle dritte, nessuno spazio doppio, lineette senza spazi.

## Dubbi (non modificati)
1. **Cap. 7, "the Lar had been as good as his word about the needles".** Nel cap. 6 il Lar minaccia di nascondere gli aghi solo se Rosa cuce il giorno dopo, e il testo non dice che l'abbia fatto. La lettrice capisce che è una battuta e la trova buffa, quindi ho lasciato com'è. Se si vuole la logica perfetta: "and the Lar, it turned out, had not been bluffing about the needles".
2. **Cap. 10, Chiara: "There's something in the pocket."** È il dubbio n. 3 della rev. 11, ancora aperto. Chiara non ha una regola fissa sulle contrazioni e una sedicenne può alternarle in modo credibile. Ho lasciato com'è.
3. **"On the back of a receipt"** compare nel cap. 8 (l'ordine di Angela) e nel cap. 9 (le Regole), a circa 2.700 parole di distanza. È un'eco leggera e, nella bottega di una sarta, anche verosimile. L'ho lasciata. Se dà fastidio: nel cap. 9 "on the back of an old pattern envelope".
4. **Cap. 10, "Chiara had started arriving an hour early for her lessons"**: a quella data le lezioni sono state solo due (6 e 9 luglio). "Had started" regge, perché è un'abitudine appena nata. Lo segnalo solo per completezza.
5. Restano validi i dubbi già accettati nelle rev. 9 e 11: le campane "rang five… finished ringing", "nearly knocked the olives out of her hand", "He tells everybody", la ripetizione voluta di "twenty years" e di "drystone walls".

**Da fare dopo:** rigenerare `kdp/manoscritto.md` (epub, docx, pdf) a partire dai capitoli.

— Luna
