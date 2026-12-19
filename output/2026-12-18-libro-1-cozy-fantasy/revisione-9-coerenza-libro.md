# Revisione 9: coerenza dell'intero libro (style sheet + correzioni)

**Libro:** *Lemons & Loose Threads* (US English, Amazon.com)
**Controllo:** lettura completa dei capitoli 01–20, come farebbe una caporedattrice americana prima di preparare il foglio di stile.
**Data:** 19 dicembre 2026. Lettura e basta: nessun file del libro è stato modificato.

> **Attenzione:** mentre leggevo, altre agenti stavano già modificando i capitoli (per esempio in ch04, ch09, ch20 "brass-screwed scissors" è sparito e in ch20 la descrizione dello strappo è già stata corretta). I testi "attuali" qui sotto li ho ricontrollati con grep subito prima di scrivere questo file. Se una stringa non si trova più, vuol dire che qualcuno l'ha già cambiata: va saltata, non forzata.
> Dopo le correzioni va rigenerato `kdp/manoscritto.md`, che è montato a partire dai capitoli.

---

## PARTE 1: Style sheet

### 1.1 Personaggi: nomi, età, come vengono chiamati

| Personaggio | Forma standard | Dati fissi (verificati in tutto il libro) |
|---|---|---|
| Rosa Benedetti | "Rosa"; "Signora Benedetti" (mai "Ms.", vedi fix 5); il Lar la chiama "granddaughter", Mimmo "Miss Rosa", Beppe "American" | 48 anni (11 alla prima visita + 37: ch03, ch05, ch10, ch18). 19 anni da Kwan's. Somerville. Vede i sentimenti a 16 anni, cantina allagata nel **1995**. Occhi color miele (rivelato in ch18). Ha 600 dollari. |
| Nonna Assunta Benedetti | "Nonna" in narrazione; "Nonna Assunta" (ch01); "Assunta" per gli abitanti; "Assunta Benedetti" | Nata nel 1932 circa (38 anni nel 1970). Riceve il rocchetto nel **1946**. Vedova di Giacomo (morto in mare, primavera **1970**). Muore a **marzo**; ultima lettera spedita a febbraio. "Eighty years" di bottega e di cure al Lar. Firma: "—N." (lettere 1–2), "—Nonna" (lettera 3), "—A.B." (biglietto per Mattia). **Non usa mai contrazioni**, né nelle lettere né quando viene citata (vedi fix 7–8). |
| the Lar | sempre "the Lar" con articolo; vocativo "Lar"; scherzo "Senator" | Alto come una bottiglia di vino. Toga color tè sbiadito, che torna **bianca** in ch19 ("since Diocletian"). Barba grigia "woolly". Occhi piccoli e neri. Età: "one thousand nine hundred and some years" / "nineteen centuries" (Rosa e Nonna arrotondano a "two thousand"). **Nessuna contrazione**: rispettato in tutto il libro (verificato). |
| Mimmo | "Mimmo", "the little monk" (minuscolo) | Saio marrone, berretto rosso, faccia "hazelnut". 300 anni a Napoli, nei Quartieri Spagnoli. Arriva a giugno in una valigia. Inglese spezzato ("Is fun", "nobody see me"): rispettato nel complesso, con poche battute più fluide in ch11–12 che si possono accettare. |
| Angela Parodi | "Angela" | 74 anni (ch02, ch19). Capelli ramati tenuti su da una matita. Insegna ANGELA'S FOCACCIA, "Since 1971". 40 anni di sabati in bottega. Sorella Luisa (Rapallo, non si parlavano da 31 anni). **Nessuna contrazione**: rispettato. |
| Luisa | "Luisa" | Sorella di Angela, più alta e magra, capelli bianchi. Scialle blu del 1961. |
| Chiara Parodi | "Chiara" | 16 anni, nipote di Angela, gli stessi occhi scuri della nonna. Lezioni il lunedì e il giovedì pomeriggio. |
| Mattia Ferrando | "Mattia"; "the lemon man" | Circa 50 anni, occhi grigi, capelli corti argentati. La moglie Elena è morta **4 anni fa**. Giacca di lino color sabbia, manica **destra** strappata (chiodo del cancello del cimitero, il giorno del funerale). **14 prove** per la giacca. Il cane è Bruno. Porta i limoni **il martedì**. |
| Don Aurelio | "Don Aurelio"; Rosa lo chiama "Father" | 75 anni (20 nel 1971). Basso, tondo, aureola di capelli bianchi, orecchie grandi. "Cannot keep a secret". |
| Leonardo Sacchi | "Leonardo Sacchi"/"Leonardo"; "Signor Sacchi"; Sacchi Hospitality, di Milano | Circa 41 anni (11 nel 1996). Nonna sarta sui Navigli (borsa di studio "Ida Sacchi"). Scadenza: gli investitori si riuniscono **l'11 agosto**. |
| Fulvio Rinaldi | "Rinaldi"; "the notary" | Notaio a Chiavari. Aveva 9 anni nel 1971 (allora il notaio era il padre). |
| Mr. Kwan | sempre "Mr. Kwan" | Il nipote lo sostituisce nel retrobottega. |
| Giulia | "Giulia" | 24 anni, vive a Denver, 40.000 dollari di prestiti studenteschi. Scrive alla bisnonna da 3 anni. |
| Ornella | "Ornella" | 72 anni. Capelli "tangerine" (secondo Nonna) / "mandarin" (secondo il narratore): la differenza è voluta. Abito da sposa del 1975, aveva 21 anni. Matrimonio fissato per il secondo sabato di settembre. |
| Silvio | "Silvio"; "Silvio Disaster" | 70 anni (19 nel 1975). Dice "*Disaster.*", sempre in corsivo (vedi fix 15). |
| Beppe | "Beppe" | 81 anni, gli mancano due dita della mano sinistra (1979), "three-fingered". La moglie Pina è morta 2 anni fa ad aprile. |
| Franco | "Franco" | Ha il caffè. I pantaloni. Il nipote Mirko è elettricista a Sestri Levante. |
| Nicolò Bertone | "Nicolò" | 9 anni, balbetta. Giacca della Prima Comunione del bisnonno, **1938**. |
| Altri | Tonino (intonacatore, cugino di Beppe), "Beppe's other cousin, the carpenter", "the braid lady" (bancarella delle olive), Ornella's butcher → "the butcher's wife" → God | — |

### 1.2 Luoghi
- **Castellare** (immaginaria, in Liguria). Il notaio è a **Chiavari**. Gli altri posti nominati sono Rapallo, Recco, Genoa, Portofino, Sestri Levante e Dolceacqua (per il Rossese).
- **Via dei Sarti** ("the Street of Tailors"): stradina ripida dietro la chiesa. Porta verde oliva. Insegna **BENEDETTI TAILORING** a lettere dorate.
- **San Lorenzo**: la chiesa (facciata a strisce bianche e nere, "black-and-white striped") e la festa del 10 agosto, "Feast of San Lorenzo". Quando si parla dell'evento è "the festival", in minuscolo.
- La piazza ha il caffè con gli ombrelloni verdi, i platani, la fontana e la panetteria con la tenda gialla.
- Terrazze dei limoni → "drystone walls" (sempre in una parola), il cimitero, la casa con la porta blu.
- Di sopra ci sono "two rooms", con una scala "ladder-steep" (ch13, ch20).

### 1.3 Oggetti e termini fissi
- **the silver spool**: il rocchetto d'argento con foglie di limone incise. Il filo **non è d'argento**: è "gray with a ghost of gold" / "the color of morning before the sun comes up". Quindi "silver thread" è un errore (vedi fix 9).
- **the niche / the lararium** (*lararium* in corsivo). Dentro ci sono "the little clay (oil) lamp" e "the saucer".
- **the green-shaded lamp** (sempre con il trattino); **the cutting table**; **Nonna's stool**; **the wall of thread** (sfumature "cream to pomegranate to black"); **the thimble bell**, che fa *Ting.* in corsivo; **the tomato pincushion**; **the good scissors** (con le viti d'ottone).
- **the honey-colored jacket** (con il trattino). Mattia porta **the sand-colored linen jacket**. In tutte e due le forme composte davanti al nome il trattino resta.
- Le lettere di Nonna sono su "thin blue airmail paper", con "that looping hand", interamente in corsivo. Sul retro: *Rosa. Second.* e *Rosa. Third. Last.*
- Grafie: **Taggiasca** (maiuscola, tondo), **Rossese**, **focaccia**, **brioche**, **gelato**, **limoncello**, **prosecco**, **moka pot**, **piazza**, **Signora/Signor/Don/Nonna**: tutti in tondo.
- **Corsivo per le parole straniere poco note: solo alla prima occorrenza**, poi in tondo: *trofie*, *farinata*, *pansoti*, *canestrelli*, *scattered hotels* (quest'ultimo è già fatto così). Vedi fix 15.
- **Sacramenti:** "First Communion" maiuscolo; "communion jacket" minuscolo (è la grafia prevalente nel libro, vedi fix 10). "Mass" maiuscolo.
- Cartelli: in maiuscolo, senza corsivo (CLOSED, OPEN, BENEDETTI TAILORING). Vedi fix 11.
- "the southwester" in minuscolo, sempre (ch13–17: già così).
- "okay", mai "OK". Grafia americana: "gray", "color", "toward" (verificato: nessuna forma britannica).

### 1.4 Trattini e parole composte (verificato: coerente)
- "late-afternoon light" (aggettivo composto) e "in the late afternoon" / "It was late afternoon" (avverbio): giusto così.
- "half-finished", "ladder-steep", "mother-of-pearl", "olive-green door", "black-and-white" (davanti al nome): con il trattino.
- Trattino lungo (em dash) senza spazi; un solo trattino medio (en dash) in "1891–2026". Coerente.

### 1.5 Numeri, ore, denaro (Chicago)
- Età, quantità e somme in lettere: "forty-eight", "six hundred dollars", "eighteen thousand four hundred euros", "twenty percent".
- Anni in cifre. Orari in lettere ("seven in the morning", "half past eleven"), con una sola eccezione voluta: il volo, "6:45 a.m.".
- Misure americane (inches, feet) nella narrazione. Il metro da sarta di Nonna è in centimetri: è voluto.
- Denaro: 18.400 € di danni, che scendono a "closer to twelve" (ch16), poi "ten", poi "eight" (ch19). La raccolta del paese è "a little over two thousand". Coerente.

### 1.6 Regole di voce
- **Lar, Angela e Nonna: nessuna contrazione.** Nella narrazione e nelle loro battute la regola è rispettata. Le uniche eccezioni sono di Nonna (fix 7–8).
- **Mimmo:** inglese spezzato (niente -s alla terza persona, "Is…" al posto di "It is…"). Accettabile così com'è.
- **Mattia:** nei primi capitoli parla senza contrazioni ("It is not kind. It is lemons."), dal ch08 in poi le usa. Lo si può leggere come il personaggio che si scioglie. Non correggo, è solo una nota: chi vuole uniformare può cambiare in ch03 "You're the granddaughter" in "You are the granddaughter".
- **Convenzione del corsivo nelle battute** (vedi fix 13): fino al ch13 le battute del Lar e di Mimmo sono in tondo. Dal ch14 diventano tutte in corsivo, anche quando il Lar è di nuovo "solid as a brick". Il corsivo ha senso solo per la voce fioca del ch14 (e del ch15 finché non torna solido).

### 1.7 Cronologia di riferimento (2026, controllata giorno per giorno)
*(È il calendario che vale **dopo** il fix 1. Le date reali del 2026 tornano: il 28 giugno è domenica, il 30 luglio giovedì, il 10 agosto lunedì, il 19 dicembre sabato.)*

| Data | Evento | Cap. |
|---|---|---|
| Un martedì di fine maggio | Telefonata di Rinaldi; la domenica dopo, Giulia | 01 |
| Inizio giugno | Arrivo; i limoni di Mattia la prima sera | 02–03 |
| Giorno dopo / dopo ancora | Scialle di Angela; Angela e Luisa al tavolino; i tre pacchi | 04 |
| ~5–7 giugno | Leonardo ("three weeks" alla Comunione); telefonata a Kwan, "until the middle of August" | 05 |
| Mer 24 giugno | Nicolò; la fodera cucita in una notte | 06 |
| Sab 27 / Dom 28 giugno | Prova; Prima Comunione ("Sunday the twenty-eighth") | 06 |
| Sab 4 luglio | Mercato, Chiara, cena in piazza | 07 |
| **Lun 6 luglio** | Mattino: terrazze (Mattia, "six days late"); pomeriggio: prima lezione di Chiara | 08–09 (fix 1) |
| Mar 7 – Dom 12 luglio | Grembiule di Pina → pansoti in piazza | 09 |
| **Lun 13 luglio** | Seconda lettera; sera da Don Aurelio, che il giorno prima si è perso i pansoti | 10 (fix 1) |
| Mar 14 – Gio 16 luglio | Mimmo disfa i lavori; la trappola. Sab 18: la terrazza di Franco | 11 |
| Lun 20 – Sab 25 luglio | Abito di Ornella ("the whole week"); passeggiata in piazza sabato 25; scommessa vinta domenica 26 | 12 (fix 1) |
| Mar 28 luglio | Beppe prevede la libecciata | 13 |
| Notte 29→30 luglio | Alluvione ("thirtieth of July, eleven days before…") | 13 |
| Ven 31 lug – Lun 3 ago | Elettricista, muratore, conto (18.400 €), Leonardo +20% | 14 |
| Gio 6 agosto | Chiavari, firma mancata ("four days") | 14 |
| Ven 7 agosto | La fila di 43 persone; Chiara usa il filo ("three more nights") | 15 |
| Sab 8 agosto | La camicia di Leonardo ("It's only the eighth") | 16 |
| Dom 9 agosto | Terrazze, lite con Mattia; Don Aurelio; terza lettera; giacca finita alle 2 | 17–18 |
| Lun 10 agosto | Festa; risposta a Leonardo; 00:12 dell'11 agosto | 19 |
| Notte dell'11 agosto | Giacca di Mattia rammendata; bacio | 20 |
| 14 agosto | Volo cancellato (Genoa–Frankfurt–Boston, 6:45 a.m.) | 18 |
| Fine agosto | Telefonata a Kwan (13:00 in Italia = 7:00 a Boston) | 20 |
| Ven 18 dicembre | Epilogo: neve, Giulia arriva alle 4 in treno, la Befana | 20 |
| Sab 19 dicembre | Matrimonio di Ornella e Silvio ("fifty-one years and three months") | 20 |

Altri dati controllati e coerenti: fusi orari (Italia–Boston 6 ore, Italia–Denver 8 ore); 1938 + 88 anni = 2026; Rinaldi nel 1971 + "six weeks" fino a San Lorenzo; caparra restituita "double" (ch10 = ch14); alluvioni del 1987 e del 2011; impianto elettrico del 1962; chiodo del 1903.

### 1.8 Immagini e frasi ricorrenti (conteggi)

| Immagine / frase | Occorrenze | Giudizio |
|---|---|---|
| "This one has the hands" | ch01, ch03, ch14 | Motivo voluto. OK |
| "the color of morning before the sun comes up" | ch02, ch14, ch15 | Motivo voluto. OK |
| "Warm like a hand" / "like a hand" | ch02, ch09, ch14, ch15 | Motivo voluto. OK |
| "the way you let a seam rest after pressing" | ch08, ch16, ch20 | Tre volte è il limite, va bene così. Non aggiungerne altre |
| "like water" (tessuto/abito) | ch05, ch09, ch16 ×2, ch18 ×3 | Motivo ("Like water", ch07). In ch18 tre volte sono tante, ma accettabile |
| "nineteen years only buys you so much" | ch01, ch05 | Richiamo voluto. OK |
| "rising in a well" | ch09, ch16 (rimando esplicito) | OK |
| "silk from rayon by touch" | ch05, ch18 | OK, è un'eco |
| "sewing machine" come similitudine | ch01 (motori), ch02 (cuore), ch19 (cuore, **stessa frase del ch01**) | **Fix 16** |
| "a room shut up all winter" | ch06 (Nicolò), ch20 (Mattia), quasi parola per parola | **Fix 19** |
| "inside of a (sea)shell" | ch12, ch19 | **Fix 18** |
| volto "like a walnut" | ch07 (Beppe, 3 volte), ch20 (Befana) | **Fix 17** |
| "tears running/pouring down" | ch09, ch12, ch13, ch19 ×2 | **Fix 20** (ch19) |
| "The shop was very quiet." | ch05, ch09, ch11, ch13 (identica) | **Fix 21** |
| "honey-colored" | 20 volte, di cui 7 in ch18 e 5 in ch19 | **Fix 22** (ch19) |
| "Mm" (Angela) | ch04, ch07, ch08 ×3, ch13 ×3, ch16 | Tormentone riuscito; da uniformare la grafia (fix 14) |
| "terrible wine" | ch10 ×2, ch17, ch19, ch20 | Tormentone. OK |
| "Mother of God" | ch04, ch12, ch14, ch16 (richiamo) | OK |
| "very" | 422 su 57.000 parole | Alto. Da sfoltire in una revisione di stile, non qui |
| pianto (cried/crying/wept/sob + tears) | circa 57 | Alto ma da genere cozy. Nota per l'autrice |

---

## PARTE 2: Correzioni da applicare (in ordine di importanza)

Formato: **file** · testo attuale → testo nuovo. Le stringhe sono esatte, da cercare e sostituire.

### A. Fatti che si contraddicono (alta priorità)

**1. Il calendario di luglio è impossibile (ch08, ch09, ch10, ch12).**
Così com'è oggi: il ch10 è "a Thursday in **late** July"; il ch11 si svolge il martedì-giovedì seguenti; il ch12 dura "nearly two weeks" e finisce "the last Saturday of July"; il ch13 è il 30 luglio. Tra il mercato (sabato 4 luglio, dopo la Comunione del 28 giugno) e il 25 luglio non ci stanno tutti questi giorni. In più, il ch10 finisce con "the last night… she would be able to say so", che non regge se il ch11 comincia cinque giorni dopo. Con le cinque modifiche qui sotto ogni giorno della settimana nominato nel libro torna (vedi tabella 1.7):

- 1a · `capitoli/08.md`
  - attuale: `"Three days late. Every Tuesday for twenty years Mattia Ferrando brings me lemons for the lemon focaccia, and now it is Friday and I have no lemons,`
  - nuovo: `"Six days late. Every Tuesday for twenty years Mattia Ferrando brings me lemons for the lemon focaccia, and now it is Monday and I have no lemons,`
- 1b · `capitoli/09.md`
  - attuale: `Chiara arrived fifteen minutes early for her first lesson on Monday,`
  - nuovo: `Chiara arrived fifteen minutes early for her first lesson that same afternoon,`
- 1c · `capitoli/10.md` (nel frattempo un'altra revisione ha cambiato "late July" in "the beginning of July". Non basta: un giovedì di inizio luglio, il 2 o il 9, viene **prima** dei pansoti del 12 luglio, eppure in questo capitolo Don Aurelio chiede a Rosa di raccontarglieli)
  - attuale: `It was a Thursday at the beginning of July,`
  - nuovo: `It was a Monday in the middle of July,`
  - (Il lunedì è giorno di lezione. Don Aurelio ha perso i pansoti "il giorno prima" e il ch11, martedì, comincia proprio "the next morning".)
- 1d · `capitoli/12.md`
  - attuale: `She spent nearly two weeks on it.`
  - nuovo: `She spent the whole week on it.`
- 1e · `capitoli/12.md`
  - attuale: `The buttons took her a week.`
  - nuovo: `The buttons took her three days.`
- 1f · `capitoli/12.md`
  - attuale: `for the second time in a month`
  - nuovo: `for the second time that week`

**2. Quante volte Nonna ha chiesto di rammendare la manica? (ch03 contro ch08 e ch17)**
In ch08 e ch17 è "every week for four years… every single week"; in ch03 è "a dozen times".
- `capitoli/03.md`
  - attuale: `She asked him a dozen times to let her mend the sleeve.`
  - nuovo: `She asked him every week for four years to let her mend the sleeve.`

**3. La marmellata di albicocche è della vedova, non di Angela (ch06 contro ch11).**
In ch06 la marmellata la regala la vedova della tovaglia; Angela non ha mai fatto marmellata.
- `capitoli/11.md`
  - attuale: `a slice of toast with Angela's apricot jam`
  - nuovo: `a slice of toast with the widow's apricot jam`

**4. "Exactly one person" (ch19), ma alle 3 di notte Rosa l'aveva già detto a Giulia (ch18).**
- `capitoli/19.md`
  - attuale: `Rosa had told exactly one person.`
  - nuovo: `Rosa had told exactly one person in Castellare.`

**5. Il notaio dice "Ms." (ch01), mentre in tutto il resto del libro dice "Signora Benedetti", anche nella stessa telefonata.**
- `capitoli/01.md`
  - attuale: `Your grandmother has left everything to you, Ms. Benedetti.`
  - nuovo: `Your grandmother has left everything to you, Signora Benedetti.`

**6. La lunghezza dello strappo (ch20).** In ch03 lo strappo arriva "from the cuff almost to the elbow"; in ch08 si allunga di "a few more inches". Il ch20 dice bene "a few inches longer", ma lascia la misura vecchia.
- `capitoli/20.md`
  - attuale: `the long rip down the right sleeve—from the cuff almost to the elbow, a few inches longer`
  - nuovo: `the long rip down the right sleeve—from the cuff to just past the elbow now, a few inches longer`
- `capitoli/20.md`
  - attuale: `running up the inside of it, from the cuff almost to the elbow`
  - nuovo: `running up the inside of it, from the cuff to just past the elbow`

### B. Voce dei personaggi

**7. Nonna non usa contrazioni (tutte le lettere), ma il biglietto per Mattia in ch20 sì.**
- `capitoli/20.md`
  - attuale: `Don't let that fool you. It's only that nobody has knocked properly in a long time.`
  - nuovo: `Do not let that fool you. It is only that nobody has knocked properly in a long time.`

**8. Nonna citata da Mattia (ch17).** In tutte le sue altre battute Nonna parla senza contrazioni: "it is called a cassock", "I am not making a jacket", "you are tiny".
- `capitoli/17.md`
  - attuale: `she says *I'm tired, Mattia, I think I'll sit in the window for a while.*`
  - nuovo: `she says *I am tired, Mattia. I think I will sit in the window for a while.*`
- `capitoli/17.md` (eco nella stessa battuta)
  - attuale: `They say *I need time* and *I'm tired*`
  - nuovo: `They say *I need time* and *I am tired*`

### C. Oggetti e terminologia

**9. Il filo non è d'argento: d'argento è il rocchetto (ch02: "gray with a ghost of gold").** Ci sono sei "silver thread":
- `capitoli/09.md`
  - attuale: `the silver thread running from her fingers into the faded cotton`
  - nuovo: `the gray-gold thread running from her fingers into the faded cotton`
- `capitoli/09.md`
  - attuale: `the silver thread pulled taut`
  - nuovo: `the gray-gold thread pulled taut`
- `capitoli/15.md`
  - attuale: `Chiara threaded the needle with the silver thread.`
  - nuovo: `Chiara threaded the needle from the silver spool.`
- `capitoli/16.md`
  - attuale: `She threaded the needle with silver thread.`
  - nuovo: `She threaded the needle from the silver spool.`
- `capitoli/18.md`
  - attuale: `set the sleeves properly, with the silver thread—`
  - nuovo: `set the sleeves properly, with the thread from the silver spool—`
- `capitoli/20.md`
  - attuale: `The silver thread went through the cloth like it had been waiting to.`
  - nuovo: `The gray-gold thread went through the cloth like it had been waiting to.`

**10. "Communion jacket": scritto in minuscolo 5 volte (ch15 ×2, ch17, ch18, ch19) e in maiuscolo una volta sola.**
- `capitoli/07.md`
  - attuale: `the Communion jacket had left her wrung out`
  - nuovo: `the communion jacket had left her wrung out`

**11. Cartello: in ch06 è "CLOSED" in tondo, in ch18 è in corsivo.**
- `capitoli/18.md`
  - attuale: `turned the sign to *OPEN*`
  - nuovo: `turned the sign to OPEN`

**12. Il titolo dell'ultimo capitolo riprende quello del libro, ma con "and" al posto di "&".** In copertina, nel README e nei file KDP c'è sempre "Lemons & Loose Threads".
- `capitoli/20.md`
  - attuale: `## Lemons and Loose Threads`
  - nuovo: `## Lemons & Loose Threads`

### D. Tipografia (coerenza da libro professionale)

**13. Battute del Lar e di Mimmo in corsivo dal ch15 al ch20.**
Fino al ch13 le loro voci sono in tondo. Nel ch14 il corsivo è giusto, perché la voce del Lar è "so faint it was barely a voice". Ma una volta che torna solido (ch15, "solid enough to cast a shadow") il corsivo resta per tutto il libro, compreso il trionfo del ch19, e si estende a Mimmo, che fino al ch13 era in tondo.
**Regola:** togliere gli asterischi che racchiudono **l'intera battuta** del Lar o di Mimmo e lasciare l'enfasi interna. Righe interessate (numeri del 19/12):
- `15.md`: 153, 157, 163, 191, 213
- `16.md`: 19, 23, 197, 201, 205, 211, 215, 223, 229
- `18.md`: 9, 13, 21, 25, 27, 31, 115, 119, 155
- `19.md`: 49, 53, 59, 149, 181, 185, 189, 191, 193, 225, 229
- `20.md`: 215, 221, 225, 254, 258, 262, 264, 268, e la battuta "Not her" (riga ~298)

Esempi esatti:
- `"*She can do it,*" he whispered. "*She is not a Benedetti, and she can do it.*"` → `"She can do it," he whispered. "She is not a Benedetti, and she can do it."`
- `"*Look,*" he said, in a voice of total, childlike wonder. "*Look, granddaughter. My toga. It is WHITE.*"` → `"Look," he said, in a voice of total, childlike wonder. "Look, granddaughter. My toga. It is *white*."`
- `"*Oh, no. Oh, Jupiter. Not* her."` → `"Oh, no. Oh, Jupiter. Not *her*."`
- `"*I see, I see, grandpa,*" said the little monk, wiping his eyes with his red cap. "*Is very white. Very nice. Very senator.*"` → `"I see, I see, grandpa," said the little monk, wiping his eyes with his red cap. "Is very white. Very nice. Very senator."`

**Da NON toccare:** ch14 (voce fioca); in ch15 la riga 79, "*Rosa?*", e la riga 175, "*Like water,*" (citazione voluta); in ch19 la riga 111, "*Good?*"; in ch20 la riga 141, "*Wait*". Sono enfasi, non convenzione.

**14. "Mm" detto ad alta voce: in tondo in ch04, ch07 e ch08, in corsivo in ch13 e ch16.** Il corsivo va tenuto solo quando la parola viene citata come parola ("You said *mm*", "*Mm* is not a word").
- `capitoli/13.md`: `"*Mm,*" said Angela.` → `"Mm," said Angela.`
- `capitoli/13.md`: `"*Mm,*" said Angela, and kept mopping.` → `"Mm," said Angela, and kept mopping.`
- `capitoli/16.md`: `"*Mm,*" she said, and went back to her button.` → `"Mm," she said, and went back to her button.`

**15. Parole italiane: corsivo alla prima occorrenza, poi tondo.** Oggi il trattamento è casuale: *farinata* è sempre in corsivo, pansoti a volte sì e a volte no, trofie mai.
- `capitoli/07.md`: `A plate of trofie with pesto` → `A plate of *trofie* with pesto`
- `capitoli/09.md`: `You know pansoti?` → `You know *pansoti*?`
- `capitoli/12.md`: `Beppe and the *pansoti*.` → `Beppe and the pansoti.`
- `capitoli/12.md`: `eating *farinata* with Beppe and Franco and Silvio` → `eating farinata with Beppe and Franco and Silvio`
- `capitoli/12.md`: `said "Disaster" and did not` → `said "*Disaster*" and did not` (così è uguale a ch07 e ch09)
- `capitoli/19.md`: `Beppe's *pansoti* day` → `Beppe's pansoti day`
- `capitoli/19.md`: `great copper pans of *farinata*,` → `great copper pans of farinata,`
- `capitoli/16.md` (seconda occorrenza): `the paper bag of *canestrelli* from the counter` → `the paper bag of canestrelli from the counter`

### E. Ripetizioni da alleggerire (migliorano il testo, priorità media)

**16. ch19 ripete parola per parola la similitudine del ch01** ("like a sewing machine on a long seam"), già usata anche per il cuore in ch02.
- `capitoli/19.md`
  - attuale: `began to beat very hard and very fast, like a sewing machine on a long seam.`
  - nuovo: `began to beat very hard and very fast, like a treadle under a hurried foot.`

**17. La Befana con la faccia "like a walnut", come Beppe ("the walnut man", ch07).**
- `capitoli/20.md`
  - attuale: `her face crinkled up like a walnut`
  - nuovo: `her face crinkled up like a winter apple`

**18. "Like the inside of a shell" (abito di Ornella, ch12) torna in ch19 per la facciata.**
- `capitoli/19.md`
  - attuale: `glowed like the inside of a seashell`
  - nuovo: `glowed like mother-of-pearl`

**19. ch20 riprende quasi alla lettera l'immagine di Nicolò al ch06** ("a window being opened in a room that had been shut up all winter"). La frase nuova si aggancia invece al "face like a closed door", che è proprio del ch20.
- `capitoli/20.md`
  - attuale: `His face was open. Not like a door. Like a window. Like a room that has been shut up all winter, with the shutters suddenly thrown back and the light pouring in.`
  - nuovo: `His face was open. Not a closed door anymore. A door standing wide on a summer morning, with the light pouring in.`

**20. "Tears running down his/her face" due volte nello stesso capitolo (ch19).**
- `capitoli/19.md`
  - attuale: `who played with his eyes closed and tears running down his face.`
  - nuovo: `who played with his eyes closed and his cheeks wet.`

**21. "The shop was very quiet." identica quattro volte (ch05, ch09, ch11, ch13).** Lascio quella del ch05 e cambio le altre:
- `capitoli/09.md`
  - attuale: `The shop was very quiet. In the niche, the little lamp had gone still, as though it were listening.`
  - nuovo: `Nothing in the shop moved. In the niche, the little lamp had gone still, as though it were listening.`
- `capitoli/11.md` (paragrafo isolato, dopo "So I unpick. So you see.")
  - attuale: `The shop was very quiet.`
  - nuovo: `For a moment, nobody said anything.`
- `capitoli/13.md`
  - attuale: `The shop was very quiet. The light coming through the wavy window`
  - nuovo: `The shop had gone hushed. The light coming through the wavy window`

**22. "Honey-colored" cinque volte nel ch19, dopo le sette del ch18.** Ne alleggerisco tre (restano quelle delle righe 71 e 179):
- `capitoli/19.md`
  - attuale: `at seven in the morning in her honey-colored jacket`
  - nuovo: `at seven in the morning in Nonna's jacket`
- `capitoli/19.md`
  - attuale: `and the honey-colored jacket on her shoulders`
  - nuovo: `and Nonna's jacket on her shoulders`
- `capitoli/19.md`
  - attuale: `wiping her eyes on the sleeve of the honey-colored jacket`
  - nuovo: `wiping her eyes on the sleeve of her new jacket`

---

### Note che NON richiedono correzioni (verificate)
- "tangerine" (Nonna, ch01) e "mandarin" (ch12): la differenza è voluta, è la battuta.
- "two thousand years" (Rosa, Nonna) e "nineteen centuries" (il Lar): l'approssimazione è credibile in bocca a chi parla.
- L'insegna "Since 1971", mentre nella lettera del ch10 nel 1971 al forno c'è "Angela's mother": compatibile (Angela aveva 19 anni). Si può lasciare.
- "Not Rinaldi; he'll make you sign six papers" (Leonardo, ch19) riprende la battuta di Angela del ch02. Leonardo conosce Rinaldi, quindi regge; l'epilogo ci gioca con "only four papers".
- Le battute di Mattia passano dal registro formale a quello con contrazioni (vedi 1.6): lasciate come arco del personaggio.
- Età, anni e fusi orari: tutti controllati e coerenti (vedi 1.7).
