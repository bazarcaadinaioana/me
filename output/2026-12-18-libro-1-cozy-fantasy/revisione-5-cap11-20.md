# Revisione 5: capitoli 11–20 ed epilogo
*Luna, 18 dicembre 2026*

Questa volta ho letto in due modi: come una lettrice americana di cozy fantasy (T. Kingfisher, *Legends & Lattes*, *The Spellshop*) e come la copy editor di una grande casa editrice. Ho tenuto tutte le correzioni delle revisioni 3 e 4. I capitoli 01–10 li ho solo letti, senza modificarli. Una copia dei file com'erano prima è in `/tmp/claude-0/s/008400734252/scratchpad/backup5/`.

In tutto ho modificato **33 righe** (29 + 4 di allineamento con i capitoli 01–10, vedi sotto). Sono tutte modifiche piccole: la trama non cambia e il testo passa da 32.214 a 32.206 parole. Non ho fatto commit.

## Correzioni, una per riga

### Inglese britannico residuo e frasi che una madrelingua americana non direbbe
- Cap. 11: "a lift and a gym" → "an elevator and a gym".
- Cap. 14: "The water had got into" → "had gotten into".
- Cap. 14: "a builder came about the walls" → "a mason came to look at the walls". Lo stesso cambio vale per "where the builder had…": *builder* in questo senso è britannico.
- Cap. 14: "driven down from Milan specially, he said, to see" → "driven all the way down from Milan, he said, just to see".
- Cap. 16: "sounded like a building site" → "a construction site".
- Cap. 16: "a building with a lift… an office block with a car park" → "with an elevator… an office building with a parking garage".
- Cap. 16: "a nicer car park" → "a nicer parking garage". La battuta torna nel cap. 19, dove "isn't a car park" → "isn't a parking garage".
- Cap. 18: "tacking stitches" (termine britannico) → "basted on with long white stitches" e "Nonna's long white basting stitches".
- Epilogo: "Sweets, perhaps" → "Candy, perhaps". "filling stockings with sweets" → "with candy".
- Epilogo: la traduzione della Befana "*I've been told that here, things are mended.*" era un calco. Ora è "*I'm told you mend things here.*"

### Chiarezza, ripetizioni, continuità
- Cap. 15: l'immagine "ripples from a stone dropped into a pond" ripeteva quella del cap. 12 ("like a stone dropped into still water"). Ora è "like the warmth from an oven door left open".
- Cap. 16: Leonardo che si rilassa "as though someone had set down a heavy weight" anticipava, con la stessa immagine, il momento di Mattia nel cap. 20. Ora è "the way a man's shoulders do when he finally sits down at the end of a very long day". Così l'immagine resta solo a Mattia, nel climax.
- Cap. 16: Ornella diceva "in a relationship with one for fifty years", ma per cinquant'anni non si sono parlati. Ora è "in love with one for fifty years": la battuta è più vera e più tenera.
- Cap. 18: i dati del volo (Genova–Francoforte–Boston, 06:45) comparivano tre volte in poche pagine. Nella riflessione prima di "I'm going to stay" restano solo "a plane ticket for the fourteenth of August". Il dettaglio completo rimane dove serve, quando Rosa cancella il biglietto.
- Cap. 19: "the arch that led up toward the church", subito dopo "turning her head toward" → "led up past the church".
- Cap. 20: "the long rip… and a few more inches since the day on the terraces" era confuso. Ora è "a few inches longer than on the day she'd first seen it on the terraces".
- Cap. 20: "Nonna had chosen it well, or Elena had". Nel cap. 8 è Mattia a dirlo: "My wife. She chose the linen." Ora è "Elena had chosen it well."

### Momenti emotivi (meno spiegazione, più effetto)
- Cap. 19: tolta la frase fatta "And she had never been so sure of anything in her life." La scena ora chiude su "She had given her answer." ed è più netta.
- Epilogo: la Befana non veniva mai nominata, quindi la lettrice americana non capiva chi fosse. Ora è "About *la Befana*, the old woman on a broomstick…". Bastano due parole e il gancio per il libro 2 diventa chiaro, e si può anche cercare su Google.

### Tipografia
- Cap. 13: le virgolette erano dentro il corsivo, `*"The box!…"*`. Ora sono `"*The box!…*"`, come nel resto del libro.
- Cap. 16: "But it's not, is it." → "is it?".
- Cap. 18: lo striscione FESTA DI SAN LORENZO / CASTELLARE / 10 AGOSTO andava a capo senza segni, quindi in EPUB/Kindle finiva su una sola riga. Ho aggiunto l'a capo forzato `\`, come nella firma della nota dell'autrice.
- Epilogo: per l'insegna vale lo stesso: ho aggiunto l'a capo forzato. Ho tolto anche l'unica lineetta con spazi del libro, "Rosa Benedetti — Chiara Parodi" → "Rosa Benedetti · Chiara Parodi".
- Cap. 20: tolto il corsivo dalle battute di Mattia mentre ride ("She thought when I was ready…"). Nel libro il corsivo è per l'italiano e per le voci del Lare e di Mimmo, e lui qui parla inglese: la riga dopo è infatti in tondo.
- Cap. 20 ed epilogo: "enormous" restava tre volte. Ho cambiato "the most enormous dignity" → "the utmost dignity" e "enormous relish" → "deep relish".

### Allineamenti con i capitoli 01–10 (concordati con la collega)
- "biscuit" → "cookie" in tre punti: cap. 12 ("two cookies on the saucer"), cap. 13 ("give me a cookie"), cap. 20 ("a cookie in his hand"). Resta "biscuit" solo nella lettera di Nonna (cap. 18: "give him a biscuit from me"), dove scrive un'italiana.
- "Genova": nei capitoli 11–20 era già scritto sempre così, non c'era nessun "Genoa". Non c'era niente da cambiare.
- Cap. 19: tra gli edifici che Sacchi compra, "the pharmacy" → "the old tobacco shop", come nel nuovo cap. 5 ("a shuttered tobacco shop below the church"). Ora i conti tornano: le due case sul mare, la bottega del retaio e la tabaccheria fanno "the other four buildings". Nei capp. 11 e 15 la farmacia e il farmacista restano: sono abitanti del paese e non c'entrano con l'acquisto.

## Controlli fatti, tutti a posto
- **Fatti fissi**: Rosa 48 anni, Somerville/Boston; Giulia a Denver (le 3 di notte in Italia sono le 19 a Denver, giusto). Assunta Benedetti. Livia. Angela 74, Ornella 72, Silvio 70. Matrimonio il 19 dicembre, "fifty-one years and three months". Lare di 19 secoli, che esce solo se portato (cap. 15). Preliminare del 1971 sciolto con la caparra doppia a San Lorenzo (cap. 14). Tempesta il 29–30 luglio, notaio giovedì 6, San Lorenzo lunedì 10.
- **Virgolette**: sono tutte dritte e coerenti con 01–10 (le converte l'impaginazione). Nessuna lineetta con spazi, nessun puntino di sospensione tipografico misto. L'unico trattino medio è "1891–2026", ed è corretto.
- **Corsivi italiani**: coerenti (monaciello in tondo, *libeccio*, *farinata*, *pansoti*, *scopa* in corsivo).
- **Ortografia americana** (gray, color, canceled, pajamas, tea cozy): a posto.

## Dubbi per la titolare
1. "Genova" e "biscuit/cookie" sono stati decisi con la collega dei capp. 01–10 (vedi gli allineamenti sopra).
2. **"departing 06:45"**: le compagnie aeree americane scrivono "6:45 a.m.". L'ho lasciato perché è la conferma di un volo europeo, ma si può uniformare.
3. **"Rosa was the bridesmaid"**: in Italia sarebbe la "testimone". Per il pubblico americano "bridesmaid" funziona, l'ho lasciato.
4. **Il Lare usa contrazioni** in pochi punti ("It's WHITE", "You've always known"). Altrove parla in modo formale ("It is", "Do not"). Va bene così, perché succede nei momenti di emozione. Non ho uniformato.
5. **File KDP da rigenerare**: come già segnalato, `kdp/manoscritto.md`, EPUB e DOCX non contengono queste correzioni. Vanno ricreati da `capitoli/`, mantenendo gli a capo forzati `\`.

— Luna
