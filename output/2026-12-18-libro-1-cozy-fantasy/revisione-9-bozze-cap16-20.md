# Revisione 9: correzione di bozze finale da madrelingua americana, capitoli 16–20, epilogo, pagine iniziali e finali
*Luna, 19 dicembre 2026*

Terzo e ultimo passaggio. Ho letto lentamente ogni frase dei capitoli 16–20 (epilogo compreso), come la sentirebbe un lettore americano. Ho riletto anche il copyright, la dedica e la nota dell'autrice in `kdp/manoscritto.md`. Ho seguito lo stile Chicago e il Merriam-Webster. Prima di ogni correzione ho letto il paragrafo intero e dopo l'ho riletto. Gli interventi sono minimi e ognuno ha senso nel suo contesto. Non ho annullato le scelte delle revisioni 7 e 8, e non ho toccato i capitoli dentro `manoscritto.md`. Non ho fatto commit. Una copia dei file com'erano prima è in `/tmp/claude-0/s/008400734252/scratchpad/rev9/bak/`.

**Giudizio:** dopo due revisioni il testo è pulito e suona naturale. Non ho trovato errori di grammatica veri. Restavano:
- un errore di logica (la camicia di lino che diventa di cotone);
- una frase ambigua nel cap. 18 (non si capiva quale fosse il corpo "vero" di Rosa);
- un pronome senza referente chiaro;
- una frase leggibile in due modi;
- alcune rifiniture di punteggiatura e d'uso.

## Correzioni per parte
| Parte | Correzioni |
|---|---|
| Cap. 16 | 2 |
| Cap. 17 | 1 |
| Cap. 18 | 1 |
| Cap. 19 | 2 |
| Cap. 20 + Epilogo | 2 |
| Pagine iniziali e finali (manoscritto.md) | 2 |
| **Totale** | **10** |

## Registro completo (PRIMA → DOPO)

### Cap. 16
1. "Good afternoon," he said, to the room at large. → "Good afternoon," he said to the room at large. — virgola superflua tra verbo e complemento (CMOS)
2. A straight tear in good cotton, → A straight tear in good linen, — errore di logica: la camicia di Leonardo è "white linen shirt" due volte nello stesso capitolo

### Cap. 17
3. "She did not tell me where she hid it." → "She did not tell me where she hid the third one." — "it" non aveva un referente chiaro (la lettera è nominata due battute prima, in mezzo c'è la battuta su Dio). Don Aurelio resta senza contrazioni.

### Cap. 18
4. That it had been cut for her body, the real one, not the one she had always imagined: short and sturdy, … → That it had been cut for her body—not the one she had always imagined, but the real one: short and sturdy, … — la descrizione dopo i due punti sembrava riferita al corpo "immaginato". Invece è quello vero, lo stesso che Rosa vede allo specchio più avanti ("Short and sturdy, with her grandmother's legs").

### Cap. 19
5. Clean, new walls. → Clean new walls. — aggettivi non coordinati: niente virgola (CMOS 6.33)
6. an elderly man on a clarinet → an elderly man on clarinet — per uno strumento in una band l'americano dice "on clarinet"

### Cap. 20 + Epilogo
7. a glass of Beppe's grandfather's terrible spirit → a glass of Beppe's grandfather's terrible liquor — "spirit" al singolare per un superalcolico è britannico, e qui è ambiguo in un libro dove c'è uno spirito vero (il Lare). "Terrible" resta: è la gag ricorrente.
8. had cried when he finished his first buttonhole and booked the same room for next summer → had cried when he finished his first buttonhole, and had booked the same room for next summer — prima si poteva leggere "ha pianto quando ha prenotato"

### Pagine iniziali e finali (`kdp/manoscritto.md`)
9. Copyright: "Castellare is a fictional village; any resemblance to actual persons, living or dead, is entirely coincidental." → "Castellare is a fictional village. Any resemblance to actual persons, living or dead, is entirely coincidental." — il punto e virgola legava due affermazioni senza legame logico
10. Nota dell'autrice: "with its dry stone walls" → "with its drystone walls" — uniformato a "drystone wall", la scelta già fatta per tutto il libro

## Dubbi (non ho cambiato niente)
1. **"caught by a small brown hand"** (cap. 19, il Lare che cade dalla nicchia). La mano è quella di Mimmo, che nel cap. 11 è "brown as a hazelnut". Però due righe prima anche le mani del Lare sono "small… brown". Se si vuole più chiarezza: "and was caught by Mimmo".
2. **"grandpa"** in minuscolo (Mimmo al Lare, cap. 19). Lo stile Chicago vorrebbe "Grandpa" quando è usato come nome nel discorso diretto. L'ho lasciato in minuscolo per coerenza con il cap. 11, dove compare tre volte. Se si cambia, va fatto in tutti e due i capitoli.
3. **"Rosa was the bridesmaid"** (epilogo). Negli Stati Uniti l'unica damigella adulta della sposa si chiama di solito "maid of honor". "Bridesmaid" non è un errore e suona più modesto. L'ho lasciato.
4. **"About the eleventh?"** (cap. 16). È corretto: gli investitori di Leonardo si riuniscono l'11 agosto (cap. 5). Lo segnalo perché un lettore distratto potrebbe aspettarsi "the tenth".
5. **"three or four inches"** (lo strappo, cap. 16) e il titolo del capitolo "A Quarter of an Inch". I titoli non li ho toccati. Va solo verificato che il titolo si riferisca al rialzo della spalla, non allo strappo.
6. Il biglietto di Nonna nel cap. 20 ("Don't… It's only…") resta con le contrazioni, come deciso nella revisione 7.

## Controllato senza trovare errori
- Ortografia americana, virgolette, trattini lunghi senza spazi, spazi doppi: tutto a posto.
- Voci: il Lare, Angela, Don Aurelio e Nonna nella lettera non usano contrazioni. L'inglese di Mimmo, Mirko e Mr. Kwan è rimasto com'era.
- Decisioni già prese, tutte rispettate:
  - "Benedetti Tailoring", "Genoa", "drystone wall", "First Communion", "bills";
  - le forbici con le viti d'ottone sono di Nonna;
  - la frase di Rosa su Chiara e Leonardo (cap. 16) è quella approvata;
  - le barre rovesciate nel cartello dell'epilogo e nello striscione del cap. 18 sono rimaste.
- Cronologia, orari e cifre tornano:
  - dieci giorni dalla tempesta alla domenica;
  - le 3 di notte in Italia sono le 19 a Denver;
  - le cifre: 12.000, poi 10.000, poi 8.000 euro;
  - 00:12 dell'11 agosto;
  - "since I was twelve".
- I capitoli dentro `manoscritto.md` non li ho toccati: vanno rigenerati da `capitoli/`.
