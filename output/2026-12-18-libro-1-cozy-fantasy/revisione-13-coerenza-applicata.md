# Revisione 13: correzioni di coerenza applicate
*Luna, 19 dicembre 2026*

Ho applicato le correzioni del report di coerenza (`revisione-9-coerenza-libro.md`) e i dubbi rimasti aperti nelle quattro revisioni 11, direttamente in `capitoli/01.md`–`20.md`. Prima di ogni modifica ho controllato il testo attuale: quello che le revisioni 11 avevano già sistemato l'ho saltato (elenco in fondo). Le modifiche sono minime e dopo ognuna ho riletto il paragrafo intero. Non ho toccato la copertina né `kdp/` e non ho fatto commit.

Copia dei capitoli com'erano prima: `/tmp/claude-0/s/008400734252/scratchpad/bak13/`.
**Da fare dopo:** rigenerare `kdp/manoscritto.md` (e quindi epub, docx e pdf) a partire dai capitoli.

---

## 1. Calendario: la soluzione scelta

### Perché non la soluzione (a), cioè la Comunione la seconda domenica di giugno (14 giugno)
A prima vista cambia solo due parole, ma rompe l'inizio e la fine del libro:
- **ch01:** la telefonata a Giulia è "that Sunday", con la "late-May rain", e Rosa parte dopo. Al più presto arriva martedì 26 maggio (il martedì è il giorno dei limoni di Mattia, ch03). Il ch05 cade quindi giovedì 28 maggio: al 14 giugno mancano 17 giorni, non "Three weeks". E dal ch05 al mercoledì 10 giugno passano 13 giorni, non "more than two weeks" (ch06).
- Per far tornare i conti bisognerebbe anticipare l'arrivo al 19 maggio. A quel punto non regge più "My wife said so **in June**" di Mr. Kwan (ch20), perché Rosa partirebbe a maggio. Non regge nemmeno "every day for **two months**" (ch18: dal 19 maggio al 9 agosto sono quasi tre mesi), e la domenica del ch01 non sarebbe più "late May".
- Il ch10 resterebbe di giovedì: o viene **prima** dei pansoti (giovedì 2 luglio, mentre i pansoti sono domenica 5), oppure viene cinque giorni prima del martedì del ch11, e allora non regge "It was the last night, for a while…".

Totale: almeno 6 modifiche, e qualche incastro resterebbe comunque forzato.

### Perché non la soluzione (b) del report di coerenza così com'è
Il fix 1a ("Six days late… now it is Monday") presuppone che il martedì senza limoni sia il 30 giugno. Però l'ultima riga attuale del ch07 dice "**The following Tuesday**", cioè il martedì dopo il mercato di sabato 4 luglio: il 7 luglio. Con il ch08 spostato a lunedì 13, il ch09 e il ch10 finirebbero dopo il 20 luglio e il ch12 non ci starebbe più. I fix 1a e 1b quindi **non** vanno applicati: il ch08 com'è ("Three days late… now it is Friday", venerdì 10 luglio) è già giusto.

### Soluzione adottata: (b) adattata, con 4 ritocchi
La Comunione resta **domenica 28 giugno**. Cambiano solo queste frasi:
1. ch09: "first lesson on Monday" → "first lesson on **the Monday after the market**" (dice in modo esplicito che la settimana del grembiule comincia lunedì 6 luglio e procede in parallelo con il ch08)
2. ch10: "a Thursday at the beginning of July" → "a **Monday in the middle of July**" (lunedì 13: è giorno di lezione, è il giorno dopo i pansoti, e il martedì del ch11 è davvero "the next morning")
3. ch12: "nearly two weeks" → "**the whole week**"
4. ch12: "The buttons took her a week" → "**three days**"

Tutte le date reali del 2026 sono verificate con il calendario (per esempio, il 28 giugno è domenica, il 30 luglio giovedì, il 10 agosto lunedì, il 19 dicembre sabato).

### Calendario giorno per giorno (2026)
| Data | Giorno | Evento | Cap. | Riscontro nel testo |
|---|---|---|---|---|
| 26 maggio | mar | Telefonata del notaio | 01 | "Tuesday morning at ten" |
| 31 maggio | dom | Telefonata a Giulia | 01 | "that Sunday", "late-May rain" |
| 1 giugno | lun | Mr. Kwan; partenza la sera | 01 | "Come back by the fifteenth of June" |
| 2 giugno | mar | Arrivo nel tardo pomeriggio; limoni di Mattia la sera | 02–03 | il martedì è il giorno dei limoni |
| 3 giugno | mer | Scialle di Angela | 04 | |
| 4 giugno | gio | Le sorelle al tavolino; i tre pacchi; Leonardo; la sera Mr. Kwan, "until the middle of August" | 04–05 | Comunione tra "Three weeks" (24 giorni); "I know I said the fifteenth of June" |
| 24 giugno | mer | Nicolò; fodera | 06 | "more than two weeks" dopo il ch05 (20 giorni); "Wednesday afternoon before the Communion" |
| 27 giugno | sab | Prova | 06 | "Saturday, the day before" |
| 28 giugno | dom | Prima Comunione | 06 | "Sunday the twenty-eighth" = "last Sunday of June" |
| 29 giu–1 lug | | Rosa sfinita | 07 | "wrung out for three days" |
| 4 luglio | sab | Mercato, Chiara ("Mondays and Thursdays"), cena in piazza | 07 | |
| 6 luglio | lun | Prima lezione di Chiara | 09 | "the Monday after the market" |
| 7 luglio | mar | Mattia non porta i limoni; arriva Beppe con il grembiule | 07/09 | "The following Tuesday"; "Beppe came on Tuesday" |
| 8–9 luglio | mer–gio | Stiratura; lezione di Chiara | 09 | |
| 10 luglio | ven | Mattina: terrazze ("Three days late… Friday"); poi il rocchetto sul grembiule | 08/09 | |
| 11 luglio | sab | Beppe ritira il grembiule (mercato senza Beppe) | 09 | |
| 12 luglio | dom | Pansoti in piazza; Mattia guarda da lontano | 09 | |
| 13 luglio | lun | Chiara trova la seconda lettera; sera da Don Aurelio, che si è perso i pansoti | 10 | "a Monday in the middle of July"; "the last night, for a while" |
| 14–16 luglio | mar–gio | Mimmo disfa orlo, golfino e tende; la trappola | 11 | "on Tuesday morning", "Wednesday", "Thursday" |
| 18 luglio | sab | Inaugurazione della terrazza di Franco | 11 | |
| 20 luglio | lun | Arriva Ornella | 12 | "a Monday morning in July" |
| 20–25 luglio | | L'abito (bottoni in tre giorni, con la seta trovata da Mimmo) | 12 | "the whole week" |
| 25 luglio | sab | Ornella ritira l'abito; passeggiata in piazza | 12 | "the last Saturday of July" |
| 28 luglio | mar | Beppe vede arrivare la libecciata | 13 | "Tuesday evening", "two days before" |
| 29 luglio | mer | Caldo opprimente | 13 | |
| notte 29→30 luglio | mer→gio | Alluvione | 13 | "thirtieth of July, eleven days before the night of San Lorenzo" |
| 31 lug–3 ago | ven–lun | Elettricista, muratore, conto, Leonardo +20% | 14 | Friday, Saturday, Sunday, Monday |
| 6 agosto | gio | Chiavari, firma mancata | 14 | "on Thursday"; Mimmo nascosto "since Thursday" (30 luglio) |
| 7 agosto | ven | La fila; Chiara e il filo | 15 | "Three more nights" |
| 8 agosto | sab | Cantiere; camicia di Leonardo | 16 | "Two more nights" |
| 9 agosto | dom | Terrazze, Don Aurelio, terza lettera, giacca alle 2 di notte | 17–18 | "two months" dal 2 giugno |
| 10 agosto | lun | Festa di San Lorenzo; risposta a Leonardo alle 00:12 dell'11 | 19 | |
| notte dell'11 agosto | | Manica di Mattia | 20 | |
| 14 agosto | ven | Volo (non preso) | 14, 18 | "booked that ticket weeks ago" |
| fine agosto | | Telefonata a Mr. Kwan | 20 | "My wife said so in June" |
| 18 dicembre | ven | Neve, Giulia, la Befana | 20 | |
| 19 dicembre | sab | Matrimonio di Ornella e Silvio | 20 | 13 settembre 1975 (sabato) + 51 anni e 3 mesi |

Nota: la settimana del ch09 (6–12 luglio) è in parte parallela alla fine del ch07 e al ch08. Nessuna frase lo esclude, e "the Monday after the market" lo rende esplicito. Venerdì 10 Rosa va alle terrazze la mattina e cuce il grembiule più tardi.

---

## 2. Registro PRIMA → DOPO

### Calendario
| Cap. | PRIMA | DOPO |
|---|---|---|
| 09 | Chiara arrived fifteen minutes early for her first lesson on Monday, | …for her first lesson on the Monday after the market, |
| 10 | It was a Thursday at the beginning of July, | It was a Monday in the middle of July, |
| 12 | She spent nearly two weeks on it. | She spent the whole week on it. |
| 12 | The buttons took her a week. | The buttons took her three days. |

### Fatti che si contraddicevano
| Cap. | PRIMA | DOPO | Motivo |
|---|---|---|---|
| 01 | …left everything to you, Ms. Benedetti. | …left everything to you, Signora Benedetti. | Il notaio dice sempre "Signora" (fix 5) |
| 03 | She asked him a dozen times to let her mend the sleeve. | She asked him every week for four years to let her mend the sleeve. | Coerente con ch08 e ch17 (fix 2). Il Lar resta senza contrazioni |
| 11 | a slice of toast with Angela's apricot jam | a slice of toast with apricot jam | La marmellata è della vedova della tovaglia (ch06). "The widow's" nel ch11 non avrebbe un riferimento chiaro, quindi ho tolto solo il nome sbagliato |

### Filo color grigio-oro (d'argento è il rocchetto)
| Cap. | PRIMA | DOPO |
|---|---|---|
| 09 | the silver thread running from her fingers | the gray-gold thread running from her fingers |
| 09 | the silver thread pulled taut | the gray-gold thread pulled taut |
| 15 | Chiara threaded the needle with the silver thread. | Chiara threaded the needle from the silver spool. |
| 16 | She threaded the needle with silver thread. | She threaded the needle from the silver spool. |
| 18 | set the sleeves properly, with the silver thread— | set the sleeves properly, with the thread from the silver spool— |
| 20 | The silver thread went through the cloth | The gray-gold thread went through the cloth |

### Titolo
| Cap. | PRIMA | DOPO |
|---|---|---|
| 20 | ## Lemons and Loose Threads | ## Lemons & Loose Threads (il titolo del capitolo riprende quello del libro) |

### Corsivo nelle battute del Lar e di Mimmo (fix 13)
La regola, dal ch01 al ch13: battute in tondo. Il corsivo resta solo per la voce fioca del ch14. Ho tolto gli asterischi che racchiudevano **l'intera battuta** e ho lasciato l'enfasi interna e le citazioni volute.
- **ch15:** righe 153, 157, 163, 191, 213 (es. `"*She can do it,*" he whispered.` → `"She can do it," he whispered.`)
- **ch16:** 19, 23, 197, 201, 205, 211, 215, 223, 229 (es. `"*Two more nights,*" agreed the Lar.` → `"Two more nights," agreed the Lar.`)
- **ch18:** 9, 13, 21, 25, 27, 31, 115, 119, 155 (es. `"*Put it on,*" he said softly.` → `"Put it on," he said softly.`)
- **ch19:** 49, 53, 59, 149, 181, 185, 189, 191, 193, 225, 229 (es. `"*Look, granddaughter. My toga. It is WHITE.*"` → `"Look, granddaughter. My toga. It is WHITE."`; `"*I see, I see, grandpa,*"` → `"I see, I see, grandpa,"`)
- **ch20:** 215, 221, 225, 260, 264, 268, 270, 274; e `"*Oh, no. Oh, Jupiter. Not* her."` → `"Oh, no. Oh, Jupiter. Not *her*."`
- **Lasciati in corsivo di proposito:** tutto il ch14 (voce fioca); ch15 `"*Rosa?*"` e `"*Like water,*"` (citazione); ch17 `"*Ah.*"` di Don Aurelio; ch19 `"*Good?*"`; ch20 `"*Wait*"`. Sono enfasi, non la convenzione delle battute.

### Grafie
| Cap. | PRIMA | DOPO |
|---|---|---|
| 13 | "\*Mm,\*" said Angela. | "Mm," said Angela. |
| 13 | "\*Mm,\*" said Angela, and kept mopping. | "Mm," said Angela, and kept mopping. |
| 16 | "\*Mm,\*" she said, and went back to her button. | "Mm," she said, … |
| 07 | A plate of trofie with pesto | A plate of \*trofie\* with pesto (prima occorrenza) |
| 09 | Pina made the pansoti. You know pansoti? | Pina made the \*pansoti\*. You know pansoti? (prima occorrenza: il corsivo va qui, non sulla seconda come proponeva il fix 15) |
| 12 | Beppe and the \*pansoti\*. | Beppe and the pansoti. |
| 12 | eating \*farinata\* with Beppe | eating farinata with Beppe (la prima occorrenza, già in corsivo, è nel ch07) |
| 12 | said "Disaster" and did not | said "\*Disaster\*" and did not (come in ch07 e ch09) |
| 19 | Beppe's \*pansoti\* day | Beppe's pansoti day |
| 19 | great copper pans of \*farinata\*, | great copper pans of farinata, |
| 16 | the paper bag of \*canestrelli\* from the counter | the paper bag of canestrelli from the counter (seconda occorrenza) |

Risultato, prima occorrenza in corsivo e poi tondo: *trofie* (ch07), *farinata* (ch07 → ch12, ch19), *pansoti* (ch09 → ch09, ch10, ch12, ch19), *canestrelli* (ch16 → ch16).

### Ripetizioni (fix 16–22)
| Cap. | PRIMA | DOPO |
|---|---|---|
| 19 | began to beat very hard and very fast, like a sewing machine on a long seam. | …like a treadle under a hurried foot. |
| 20 | her face crinkled up like a walnut | her face crinkled up like a winter apple |
| 19 | glowed like the inside of a seashell | glowed like mother-of-pearl |
| 20 | His face was open. Not like a door. Like a window. Like a room that has been shut up all winter, with the shutters suddenly thrown back and the light pouring in. | His face was open. Not the way a door opens a crack to see who is knocking. All the way, like shutters thrown back on the first warm morning of the year, with the light pouring in. (Non riprende più l'immagine di Nicolò del ch06 e anticipa il "nobody has knocked properly" del biglietto di Nonna, poche pagine dopo. La versione del report, "Not a closed door anymore", citava il biglietto **prima** che la lettrice lo leggesse.) |
| 19 | who played with his eyes closed and tears running down his face. | …and his cheeks wet. |
| 09 | The shop was very quiet. In the niche, the little lamp… | Nothing in the shop moved. In the niche, the little lamp… |
| 11 | The shop was very quiet. | For a moment, nobody said anything. |
| 13 | The shop was very quiet. The light coming through the wavy window… | The shop had gone hushed. The light coming… |
| 19 | at seven in the morning in her honey-colored jacket | at seven in the morning in Nonna's jacket (nel ch19 restano due "honey-colored", alle righe 71 e 179) |

### Biglietto di Nonna (ch20)
| PRIMA | DOPO |
|---|---|
| Don't let that fool you. It's only that nobody has knocked properly in a long time. | Do not let that fool you. It is only that nobody has knocked properly in a long time. |

---

## 3. Già sistemato in precedenza (saltato)
- ch19 "exactly one person in Castellare" (fix 4): fatto nella revisione 11.
- ch20, lunghezza dello strappo "to just past the elbow" in due punti (fix 6): fatto nella revisione 11.
- ch17, Nonna senza contrazioni nelle due citazioni (fix 8): fatto nella revisione 11.
- ch18 "OPEN" in tondo (fix 11): fatto nella revisione 11.
- ch19, due dei tre "honey-colored" (fix 22): fatti nella revisione 11; ho cambiato solo il terzo.
- ch12 "for the second time in a month" (fix 1f): non serve più. La prima caduta di Mimmo è del 14–16 luglio, la seconda del 25.

## 4. Decisioni consapevoli
- **"Communion jacket":** oggi è scritto **in maiuscolo in tutte e sei le occorrenze** (ch07, ch15 ×2, ch17, ch18, ch19), come deciso nelle revisioni 7–11. Il libro è già coerente, quindi non ho applicato il fix 10, che voleva il minuscolo e si basava su un testo più vecchio.
- **"Three weeks" (ch05):** dal 4 al 28 giugno sono 24 giorni. In bocca al Lar è un arrotondamento naturale, quindi l'ho lasciato.
- **"WHITE" (ch19):** ho tenuto il maiuscolo dell'autrice. Nel tondo si legge come un grido di gioia.
