# Revisione 7: rilettura da madrelingua americana, capitoli 11–20, epilogo e pagine finali
*Luna, 19 dicembre 2026*

Ho riletto ogni frase dei capitoli 11–20 (epilogo compreso) come una redattrice americana di narrativa commerciale. Ho riletto anche il frontespizio, il copyright, la dedica e la nota dell'autrice in `kdp/manoscritto.md`. Ho corretto direttamente nei file. Trama, fatti, struttura, titoli e lunghezza sono rimasti uguali. Non ho rimesso parole italiane e non ho fatto commit. Una copia dei file com'erano prima è in `/tmp/claude-0/s/008400734252/scratchpad/rev7/bak/`.

**Giudizio generale:** il testo era già in buone condizioni. Ortografia americana, virgolette doppie, trattini lunghi senza spazi, virgola seriale e "toward"/"gray" erano già a posto: il controllo automatico non ha trovato nulla da correggere. Gli interventi sono di rifinitura. Riguardano soprattutto calchi dall'italiano rimasti nei dialoghi, alcuni tempi verbali e la coerenza della voce dei personaggi.

## Correzioni per capitolo
| Parte | Correzioni |
|---|---|
| Cap. 11 | 4 |
| Cap. 12 | 6 |
| Cap. 13 | 5 |
| Cap. 14 | 5 |
| Cap. 15 | 3 |
| Cap. 16 | 5 |
| Cap. 17 | 2 |
| Cap. 18 | 4 |
| Cap. 19 | 8 |
| Cap. 20 + Epilogo | 2 |
| Frontespizio / copyright / nota dell'autrice | 3 |
| **Totale** | **47** |

## I problemi principali
1. **Calchi dall'italiano nei dialoghi.** Alcune frasi sembravano tradotte: "makes the miracles" (*fa i miracoli*), "He is a mule" (*è un mulo*), "In summer, it should not come", "We take everything upstairs", "pay me in a goat".
2. **Tempi verbali nella narrazione al passato.** In alcuni punti mancava il trapassato ("nothing anyone had told her prepared her", "had to be revived", "the one she always imagined") e in altri compariva un presente ("a woman who has been awake", "a door that hasn't been opened").
3. **La voce del Lare.** Il Lare non usa mai le contrazioni (nei capp. 1–10 dice "I do not", "It is"). Ho tolto le poche che erano scappate: "I don't know", "It's WHITE", "You've always known". Anche Angela parla senza contrazioni, quindi "I'm sorry" è diventato "I am sorry".
4. **Coerenza dei nomi e dei termini.** Nel cap. 12 c'era "Disaster Silvio", ma il soprannome è sempre "Silvio Disaster". "Worked miracles" ora è uguale nei capp. 12 e 16. "Cookie" è usato al posto di "biscuit" (britannico) nella lettera di Nonna, come nel resto del libro.
5. **Punteggiatura alla Chicago e piccole sviste.** "thimble full" → "thimbleful"; "Eighteen thousand, four hundred" → senza virgola; "finally, *finally*, changed"; una virgola mancante in un inciso; doppioni come "lined up on the counter in a row, in order of size" e "asleep… curled up asleep"; la ripetizione di "polished table" per quattro volte in poche righe.
6. **Usi britannici o poco naturali per un lettore americano.** "small notes" → "small bills"; "in the town" → "in town"; "Good evening" alle quattro del pomeriggio → "Good afternoon"; "paid… his deposit twice over" → "paid… back double his deposit".

## Esempi prima/dopo
| Cap. | Prima | Dopo |
|---|---|---|
| 11 | It involved: a thimble full of Rossese | It involved: a thimbleful of Rossese |
| 11 | "On *conditions*," said the Lar | "With *conditions*," said the Lar |
| 12 | "You are the one who makes the miracles." … "Now you will make one for me." | "You are the one who works the miracles." … "Now you will work one for me." |
| 12 | "Disaster Silvio? From the card table?" / "Exactly," said Ornella grimly. "That one. Him." | "Silvio Disaster? From the card table?" / "That one," said Ornella grimly. "Him." |
| 12 | And the little covered buttons that ran down the back—thirty of them…—half of them were missing | And of the little covered buttons that ran down the back—thirty of them…—half were missing |
| 13 | "In summer, it should not come. But sometimes it comes." | "In summer, it is not supposed to come. But sometimes it does." |
| 13 | "We take everything upstairs." | "Everything goes upstairs." |
| 14 | She paid the buyer back his deposit twice over… in an envelope full of small notes. | She paid the buyer back double his deposit… in an envelope full of small bills. |
| 14 | who called out "Good evening, Rosa!" and she waved back without seeing them. | who called out "Good evening, Rosa!" She waved back without seeing them. |
| 15 | he'd done worse in his sleep | he'd done bigger ones in his sleep |
| 15 | like something the grandmother had meant to put there all along | like something its maker had meant to put there all along |
| 16 | "One man tried to pay me in a goat." | "One man tried to pay me with a goat." |
| 17 | She didn't take lemons as an excuse, or an envelope from Angela… She went with empty hands. | She didn't bring an excuse this time—no envelope from Angela, no square of focaccia. She went empty-handed. |
| 19 | "It is not okay. He is a mule." | "It is not okay. He is a stubborn old mule." |
| 19 | But nothing anyone had told her prepared her for it. | But nothing anyone had told her had prepared her for it. |
| Copyright | …reproduced in any form without written permission from the author, except for brief quotations in reviews. | …reproduced or used in any manner without the written permission of the author, except for the use of brief quotations in a book review. (formula standard dei libri americani) |

## Punti da decidere (per l'autrice o il coordinatore)
1. **Cap. 16, la frase su Chiara e Leonardo.** Prima diceva "At this girl who could have become a Leonardo Sacchi. If nobody had ever let her sit on the stool." Era illogico, perché Leonardo lo sgabello l'aveva avuto: gliel'hanno tolto. Ora dice: "…could have become a Leonardo Sacchi, if anyone had ever taken her stool away." Il senso è cambiato leggermente: va confermato.
2. **Cap. 17, i limoni.** Prima diceva che Rosa "didn't take lemons as an excuse": portare limoni a chi coltiva limoni suonava strano. Ho tolto i limoni e tenuto la busta di Angela e la focaccia. Se nell'originale c'era un'intenzione precisa (per esempio restituire un cesto), si può rimettere.
3. **"First Communion".** Nel cap. 5 è scritto "first Communion", e nel cap. 17 l'ho lasciato uguale. Lo stile Chicago preferisce "First Communion", con l'iniziale maiuscola. Se si cambia, va fatto in tutto il libro (capp. 5 e 17).
4. **Le contrazioni di Nonna.** Nella lettera del cap. 18 Nonna non usa contrazioni ("I do not", "it is"). Nel biglietto del cap. 20 sì ("Don't let that fool you. It's only that…"). Le ho lasciate perché il biglietto è più intimo e scherzoso. Se si vuole una voce uniforme, basta scrivere "Do not… It is only…".
5. **"You did not know that, did you."** Nel P.S. del cap. 18 la domanda finisce con il punto, senza punto interrogativo. L'ho tenuto come scelta di tono, voluta e affettuosa. Un correttore molto rigido metterebbe "?".
6. **"Since before she was a child, maybe."** (cap. 17) È un'iperbole un po' strana, ma è nella voce del narratore. L'ho lasciata.
7. **Il copyright.** Ho reso la formula più standard. Mancano "First edition" e l'ISBN: vanno aggiunti solo se la titolare li ha, perché non devo inventarli.
8. **I capitoli dentro `manoscritto.md`.** Non li ho toccati. Vanno rigenerati da `capitoli/` per far entrare queste correzioni nel file KDP.

## Cosa ho controllato senza trovare errori
- Ortografia americana (nessun *colour, grey, towards, realise, favourite, travelled…*), trattini lunghi senza spazi, virgolette diritte e coerenti, niente spazi doppi, niente parole ripetute per errore.
- La cronologia interna. La tempesta cade giovedì 30 luglio, 11 giorni prima di San Lorenzo. Poi vengono Chiavari giovedì 6 agosto ("four days"), la fila venerdì 7, Leonardo sabato 8 ("It's only the eighth"), i terrazzamenti domenica 9 e la festa lunedì 10. Le "forty-one hours" senza dormire tornano. Il matrimonio di Ornella è sabato 19 dicembre: "fifty-one years and three months" dopo settembre 1975.
- I fusi orari: le 3 di notte in Italia sono le 19 a Denver, e l'una in Italia sono le 7 a Boston.
- Età e cifre: Ornella 72, Silvio 70, Angela 74, Rosa 48 e piegata su se stessa da 32 anni (dai 16); "nineteen years" da Kwan; €18.400, poi circa 12.000, poi 8.000.
- La voce di Mimmo ("Because nobody see me", "It smell like home", "Is nothing. Is for the hair lady.", "Very senator.") è coerente e l'ho lasciata così.
