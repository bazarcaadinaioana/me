# Pubblicare su Amazon KDP — scheda pronta da compilare

Autrice: **Irina B.** · Preparata il 29 novembre 2026. Le regole e i prezzi di KDP cambiano: in caso di dubbio vale quello che mostra il sito di KDP al momento della pubblicazione.

Per ogni lingua ci sono **due libri separati** su KDP: l'**ebook Kindle** e il **libro cartaceo** (copertina flessibile). KDP li collega da solo nella stessa pagina prodotto se titolo, autrice e dati coincidono.

## 1. I file da caricare

| Cosa | Edizione italiana | Edizione inglese |
|---|---|---|
| Ebook: manoscritto | `consegna/Guadagnare-con-AI-IT.epub` | `consegna/Make-Money-with-AI-EN.epub` |
| Ebook: copertina | `consegna/kdp/Guadagnare-con-AI-IT-copertina-ebook-1600x2560.jpg` | `consegna/kdp/Make-Money-with-AI-EN-copertina-ebook-1600x2560.jpg` |
| Cartaceo: interno | `consegna/kdp/Guadagnare-con-AI-IT-cartaceo-interno-6x9.pdf` (234 pagine) | `consegna/kdp/Make-Money-with-AI-EN-cartaceo-interno-6x9.pdf` (230 pagine) |
| Cartaceo: copertina completa | `consegna/kdp/Guadagnare-con-AI-IT-copertina-cartaceo-234pag.pdf` | `consegna/kdp/Make-Money-with-AI-EN-copertina-cartaceo-230pag.pdf` |

**Caratteristiche tecniche già impostate**
- Interno: formato 6 × 9 pollici (15,24 × 22,86 cm), **senza bleed** (nessun elemento arriva al bordo), margini interni sopra il minimo KDP, font incorporati, pagine di parte chiare per la stampa in bianco e nero.
- Copertina cartaceo: 300 dpi, bleed di 0,125" su ogni lato; dorso calcolato per **carta bianca, interno bianco e nero**: 0,527" (IT) e 0,518" (EN). Retro con descrizione; l'angolo in basso a destra è lasciato libero per il **codice a barre**, che KDP aggiunge da solo.
- ⚠️ Se scegli **carta crema** o cambi il numero di pagine, il dorso cambia: va rigenerata la copertina (`python3 build/kdp.py copertine`).

## 2. Ebook Kindle — scheda "Dettagli"

| Campo KDP | Edizione italiana | Edizione inglese |
|---|---|---|
| Lingua | Italiano | Inglese |
| Titolo | Guadagnare con l'Intelligenza Artificiale | Make Money with Artificial Intelligence |
| Sottotitolo | La guida pratica per principianti: guadagnare online con l'AI, creare prodotti digitali e avviare un business digitale anche partendo da zero | A Practical Beginner's Guide to Making Money Online with AI, Creating Digital Products and Starting a Digital Business from Scratch |
| Serie | lascia vuoto | lascia vuoto |
| Numero edizione | lascia vuoto (o 1) | lascia vuoto (o 1) |
| Autore | Nome: Irina · Cognome: B. | uguale |
| Collaboratori | nessuno | nessuno |
| Descrizione | vedi §5 (versione HTML) | vedi §5 (versione HTML) |
| Diritti di pubblicazione | "Possiedo il copyright e i diritti di pubblicazione" | uguale |
| Contenuti sessualmente espliciti | No | No |
| Fascia d'età | lascia vuoto | lascia vuoto |
| Marketplace principale | Amazon.it | Amazon.com |
| Categorie (fino a 3) | Economia → Piccole imprese e imprenditorialità · Informatica e Web → Intelligenza artificiale · Economia → Marketing e vendite | Business & Money → Small Business & Entrepreneurship · Computers & Technology → Artificial Intelligence · Business & Money → Marketing & Sales |
| Parole chiave (7 campi) | vedi §6 | vedi §6 |
| Data di uscita | "Rendi disponibile subito" | uguale |

**Titolo e sottotitolo vanno copiati esattamente** come sopra: coincidono con la copertina. Non aggiungere parole chiave al titolo: KDP blocca i libri con titoli diversi dalla copertina o pieni di parole chiave.

## 3. Ebook Kindle — scheda "Contenuto"

| Campo | Cosa scegliere |
|---|---|
| DRM | **Sì** (consigliato; non si può cambiare dopo la pubblicazione) |
| Manoscritto | carica l'EPUB indicato al §1 |
| Copertina | "Carica una copertina già pronta" → il JPG 1600×2560 |
| **Contenuti generati con l'AI** | **Sì**. Testo: generato con l'AI e poi rivisto. Immagini (copertina e diagrammi): generate con strumenti AI. Traduzioni: **sì solo per l'edizione inglese**. |
| ISBN ebook | facoltativo: non serve per Kindle |

Dopo il caricamento apri **"Avvia anteprima"** (Kindle Previewer online) e sfoglia almeno: indice, un capitolo con tabelle, la Parte 6 con i prompt, il glossario.

> La risposta sull'AI va data con sincerità anche se il libro non contiene più la nota all'interno: è una dichiarazione verso Amazon, non verso i lettori, e non viene mostrata nella pagina prodotto. Una risposta falsa può portare alla rimozione del libro.

## 4. Ebook Kindle — scheda "Prezzi"

| Campo | Cosa scegliere |
|---|---|
| KDP Select | **No** finché vendi l'ebook anche su Etsy (KDP Select richiede l'esclusiva del digitale su Amazon) |
| Territori | Tutti i territori (diritti mondiali) |
| Piano royalty | **70%** |
| Prezzo | IT: **9,99 €** su Amazon.it (marketplace principale). EN: **9,99 $** su Amazon.com. Gli altri marketplace si calcolano in automatico: controlla che restino nella fascia del 70%. |
| Prestito Kindle | lascialo attivo (obbligatorio con il 70%) |

Royalty stimata a 9,99 €: circa **6,60 €** per copia (70% dopo l'IVA del 4% e il costo di consegna, file di circa 1,1 MB). Il valore esatto lo mostra KDP nella stessa pagina.

## 5. Descrizioni in HTML (da incollare nel campo Descrizione)

KDP accetta grassetto, elenchi e a capo. Le stesse descrizioni valgono per ebook e cartaceo.

**Italiano**

```html
<p><b>Vuoi usare l'intelligenza artificiale per creare una nuova fonte di reddito, ma non sai da dove cominciare e diffidi delle promesse facili?</b></p>
<p>Questo libro è scritto per chi parte da zero. Niente gergo tecnico, niente screenshot di incassi impossibili, niente "metodi segreti": un percorso chiaro, onesto e pratico, accompagnato passo dopo passo.</p>
<p>Imparerai che cos'è davvero l'AI generativa, come si usano ChatGPT, Gemini e Claude, come scrivere prompt efficaci e soprattutto come trasformare questi strumenti in un'attività concreta, con aspettative realistiche su tempi, costi, commissioni e tasse.</p>
<p><b>Dentro il libro trovi:</b></p>
<ul>
<li><b>12 modi per guadagnare con l'AI</b>, analizzati con lo stesso schema: strumenti gratuiti e a pagamento, tempi, competenze, investimento, primi clienti, prezzi, prima vendita, errori, esempio completo e piano di 7 giorni</li>
<li><b>5 tutorial completi</b> dall'idea al lancio: ebook su Etsy, libro su Amazon KDP, gestione Instagram, prodotto digitale promosso sui social, piccola agenzia di servizi AI</li>
<li><b>Una guida agli strumenti</b> per categoria, con prezzi verificati a novembre 2026 e alternative gratuite</li>
<li><b>Il metodo per costruire un business digitale</b>: idea, nicchia, concorrenza, prezzo, negozio, marketing, primi clienti, fidelizzazione, automazione</li>
<li><b>55 prompt professionali</b> pronti da copiare</li>
<li><b>Un piano operativo di 30 giorni</b> per arrivare a un progetto testato sul mercato</li>
<li><b>Rischi e regole</b> spiegati con chiarezza: truffe, copyright, privacy, AI Act europeo, aspetti fiscali da chiarire</li>
</ul>
<p>Ogni capitolo si chiude con riepilogo, errori da evitare, esercizio pratico e checklist.</p>
<p><b>Per chi è:</b> principianti assoluti, dipendenti che cercano un'entrata aggiuntiva, freelance e piccoli imprenditori, creatori di contenuti.</p>
<p><b>Cosa non troverai:</b> promesse di guadagno garantito. Ogni simulazione economica è dichiarata come ipotetica.</p>
```

**English**

```html
<p><b>Want to use artificial intelligence to build a new source of income, but don't know where to start and don't trust the easy promises?</b></p>
<p>This book is written for complete beginners. No technical jargon, no impossible earnings screenshots, no "secret methods": just a clear, honest, practical path, with step-by-step guidance.</p>
<p>You'll learn what generative AI really is, how to use ChatGPT, Gemini and Claude, how to write effective prompts and, above all, how to turn these tools into real work, with realistic expectations about time, costs, fees and taxes.</p>
<p><b>Inside you'll find:</b></p>
<ul>
<li><b>12 ways to make money with AI</b>, each analyzed with the same framework: free and paid tools, time, skills, investment, first clients, pricing, first sale, mistakes, a complete example and a 7-day plan</li>
<li><b>5 complete tutorials</b> from idea to launch: an ebook on Etsy, a book on Amazon KDP, Instagram management, a digital product promoted on social media, a small AI services agency</li>
<li><b>A guide to AI tools</b> by category, with prices checked in November 2026 and free alternatives</li>
<li><b>A method for building a digital business</b>: idea, niche, competition, pricing, store, marketing, first clients, retention, automation</li>
<li><b>55 professional prompts</b>, ready to copy</li>
<li><b>A 30-day action plan</b> to reach a project tested on the market</li>
<li><b>Risks and rules</b> explained clearly: scams, copyright, privacy, the EU AI Act, tax questions to clarify</li>
</ul>
<p>Every chapter ends with a summary, mistakes to avoid, a practical exercise and a checklist.</p>
<p><b>Who it's for:</b> complete beginners, employees looking for extra income, freelancers and small business owners, content creators.</p>
<p><b>What you won't find:</b> guaranteed income promises. Every financial simulation is clearly labeled as hypothetical.</p>
```

## 6. Parole chiave (7 campi, uguali per ebook e cartaceo)

| # | Italiano | English |
|---|---|---|
| 1 | guadagnare online con intelligenza artificiale | make money online with ai |
| 2 | come usare chatgpt per lavoro principianti | how to use chatgpt for business beginners |
| 3 | business digitale da zero guida pratica | start a digital business from scratch |
| 4 | vendere prodotti digitali etsy amazon kdp | sell digital products etsy amazon kdp |
| 5 | prompt chatgpt marketing vendite | chatgpt prompts for marketing and sales |
| 6 | lavorare da casa entrata extra | ai side hustle work from home |
| 7 | libro intelligenza artificiale 2026 | ai business book 2026 |

Regole KDP rispettate: nessun nome di altri autori, nessun "bestseller" o "gratis", nessuna parola già nel titolo ripetuta inutilmente.

## 7. Cartaceo (copertina flessibile)

**Dettagli:** gli stessi dell'ebook (§2): stesso titolo, sottotitolo, autrice, descrizione, categorie e parole chiave.

**Contenuto**

| Campo | Cosa scegliere |
|---|---|
| ISBN | **"Ottieni un ISBN KDP gratuito"** (va scelto prima di caricare i file; il libro potrà essere stampato solo da KDP) |
| Data di pubblicazione | lascia vuoto (prende la data di uscita) |
| Opzioni di stampa | **Inchiostro: bianco e nero · Carta: bianca** · Formato: **6 × 9 in (15,24 × 22,86 cm)** · Bleed: **Senza bleed** · Finitura copertina: **Opaca** (più elegante con il fondo scuro) |
| Manoscritto | carica il PDF "cartaceo-interno-6x9" |
| Copertina | "Carica una copertina già pronta in formato PDF" → il PDF "copertina-cartaceo" |
| **Contenuti generati con l'AI** | come per l'ebook: **Sì** per testo e immagini; traduzione **sì solo per l'inglese** |
| Codice a barre | lascia che lo aggiunga KDP |

Poi apri l'**Anteprima del libro** di KDP e controlla che nessun avviso segnali margini o testo fuori zona. Prima di pubblicare, **ordina una copia di prova** (bozza): è il modo più sicuro per verificare margini, dorso e resa del bianco e nero.

**Prezzi del cartaceo**

| Campo | Cosa scegliere |
|---|---|
| Territori | Tutti |
| Marketplace principale | Amazon.it (IT) · Amazon.com (EN) |
| Prezzo consigliato | IT **22,90 €** · EN **22,99 $** |
| Distribuzione estesa | facoltativa: con il 40% di royalty su quei canali, al prezzo indicato rende poco; lasciala disattivata all'inizio |

Il costo di stampa per un libro di 234 pagine in bianco e nero lo calcola KDP nella stessa pagina: la royalty è il 60% del prezzo (al netto dell'IVA) meno quel costo. Su un libro di questa lunghezza, al prezzo indicato, resta in genere un margine di diversi euro per copia: verifica la cifra esatta nel calcolatore prima di confermare. Sotto i 9,99 la percentuale scende: non andare sotto.

## 8. Dopo la pubblicazione

- La revisione di Amazon richiede in genere fino a **72 ore**.
- Quando ebook e cartaceo sono online, verifica che siano **collegati** nella stessa pagina prodotto (se dopo qualche giorno non lo sono, si chiede il collegamento all'assistenza KDP).
- Crea la pagina autrice su **Author Central** (gratuita) con foto e bio di Irina.
- Per le prime recensioni: copie omaggio solo a lettori reali, senza chiedere recensioni positive né offrire compensi (regole Amazon).
- Se un giorno togli l'ebook da Etsy, puoi valutare **KDP Select** (Kindle Unlimited) per 90 giorni rinnovabili.

## 9. Checklist finale

- [ ] Titolo e sottotitolo copiati esattamente dalla copertina
- [ ] Autrice "Irina B." uguale su ebook e cartaceo
- [ ] Domande sull'AI compilate con sincerità
- [ ] Anteprima Kindle sfogliata
- [ ] ISBN gratuito KDP scelto prima di caricare il cartaceo
- [ ] Opzioni di stampa: B/N, carta bianca, 6×9, senza bleed, opaca
- [ ] Nessun avviso nell'anteprima del cartaceo
- [ ] Copia di prova ordinata e controllata
- [ ] KDP Select disattivato (finché il libro è su Etsy)
