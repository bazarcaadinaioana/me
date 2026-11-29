# Pubblicare su Amazon KDP — scheda pronta da compilare

Autrice: **Irina B.** · Edizione Amazon (diversa da quella venduta su Etsy) · Preparata il 29 novembre 2026. Le regole e i prezzi di KDP cambiano: in caso di dubbio vale quello che mostra il sito di KDP al momento della pubblicazione.

Per ogni lingua ci sono **due libri separati** su KDP: l'**ebook Kindle** e il **libro cartaceo** (copertina flessibile). KDP li collega da solo nella stessa pagina prodotto se titolo, autrice e dati coincidono.

## 1. I file da caricare

| Cosa | Edizione italiana | Edizione inglese |
|---|---|---|
| Ebook: manoscritto | `consegna/Intelligenza-Artificiale-per-Guadagnare-Online-IT.epub` | `consegna/Make-Money-Online-with-AI-EN.epub` |
| Ebook: copertina | `consegna/kdp/Intelligenza-Artificiale-per-Guadagnare-Online-IT-copertina-ebook-1600x2560.jpg` | `consegna/kdp/Make-Money-Online-with-AI-EN-copertina-ebook-1600x2560.jpg` |
| Cartaceo: interno | `consegna/kdp/Intelligenza-Artificiale-per-Guadagnare-Online-IT-cartaceo-interno-6x9.pdf` (267 pagine) | `consegna/kdp/Make-Money-Online-with-AI-EN-cartaceo-interno-6x9.pdf` (264 pagine) |
| Cartaceo: copertina completa | `consegna/kdp/Intelligenza-Artificiale-per-Guadagnare-Online-IT-copertina-cartaceo-268pag.pdf` | `consegna/kdp/Make-Money-Online-with-AI-EN-copertina-cartaceo-264pag.pdf` |

**Caratteristiche tecniche già impostate**
- Interno: formato 6 × 9 pollici (15,24 × 22,86 cm), **senza bleed** (nessun elemento arriva al bordo), margini interni sopra il minimo KDP, font incorporati, pagine di parte chiare per la stampa in bianco e nero.
- Copertina cartaceo: 300 dpi, bleed di 0,125" su ogni lato; dorso calcolato per **carta bianca, interno bianco e nero**: 0,604" (IT, 268 pagine per KDP) e 0,595" (EN). Retro con descrizione; l'angolo in basso a destra è lasciato libero per il **codice a barre**, che KDP aggiunge da solo.
- ⚠️ Se scegli **carta crema** o cambi il numero di pagine, il dorso cambia: va rigenerata la copertina (`python3 build/kdp.py copertine`).

## 2. Ebook Kindle — scheda "Dettagli"

| Campo KDP | Edizione italiana | Edizione inglese |
|---|---|---|
| Lingua | Italiano | Inglese |
| Titolo | Intelligenza Artificiale per Guadagnare Online | Make Money Online with AI |
| Sottotitolo | Il metodo completo per principianti per creare entrate extra, prodotti digitali e un business online con l'AI | The Complete Beginner's Blueprint to Side Income, Digital Products and an Online Business with Artificial Intelligence |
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
| KDP Select | **No**, almeno all'inizio. KDP Select richiede che il contenuto digitale sia disponibile solo su Amazon: questa edizione ha titolo e copertina diversi, ma gran parte del testo coincide con l'ebook venduto su Etsy, e Amazon potrebbe considerarlo lo stesso contenuto. Attivalo solo se togli da Etsy la versione digitale. |
| Territori | Tutti i territori (diritti mondiali) |
| Piano royalty | **70%** |
| Prezzo | IT: **9,99 €** su Amazon.it (marketplace principale). EN: **9,99 $** su Amazon.com. Gli altri marketplace si calcolano in automatico: controlla che restino nella fascia del 70%. |
| Prestito Kindle | lascialo attivo (obbligatorio con il 70%) |

Royalty stimata a 9,99 €: circa **6,60 €** per copia (70% dopo l'IVA del 4% e il costo di consegna, file di circa 1,0 MB). Il valore esatto lo mostra KDP nella stessa pagina.

## 5. Descrizioni in HTML (da incollare nel campo Descrizione)

KDP accetta grassetto, elenchi e a capo. Le stesse descrizioni valgono per ebook e cartaceo.

**Italiano**

```html
<p><b>Vuoi usare l'intelligenza artificiale per creare una nuova fonte di reddito, ma non sai da dove cominciare e diffidi delle promesse facili?</b></p>
<p>Questo libro è scritto per chi parte da zero. Niente gergo tecnico, niente screenshot di incassi impossibili, niente "metodi segreti": un percorso chiaro, onesto e pratico, accompagnato passo dopo passo.</p>
<p>Imparerai che cos'è davvero l'AI generativa, come si usano ChatGPT, Gemini e Claude, come scrivere prompt efficaci e soprattutto come trasformare questi strumenti in un'attività concreta, con aspettative realistiche su tempi, costi, commissioni e tasse.</p>
<p><b>Dentro il libro trovi:</b></p>
<ul>
<li><b>12 modi per guadagnare con l'AI</b>, analizzati con lo stesso schema: strumenti gratuiti e a pagamento, tempi, competenze, investimento, primi clienti, prezzi, prima vendita, errori, esempio completo, piano di 7 giorni, strategie di crescita e domande frequenti</li>
<li><b>5 tutorial completi</b> dall'idea al lancio: ebook su Etsy, libro su Amazon KDP, gestione Instagram, prodotto digitale promosso sui social, piccola agenzia di servizi AI</li>
<li><b>Una guida agli strumenti</b> per categoria, con prezzi verificati a novembre 2026 e alternative gratuite</li>
<li><b>Il metodo per costruire un business digitale</b>: idea, nicchia, concorrenza, prezzo, negozio, marketing, primi clienti, fidelizzazione, automazione</li>
<li><b>Tecniche di prompt avanzate</b>, uso dell'AI con documenti, dati e assistenti autonomi</li>
<li><b>55 prompt professionali</b> pronti da copiare e un'appendice di <b>modelli pronti</b> (preventivi, report, piani editoriali)</li>
<li><b>Un sistema di lavoro settimanale</b> e <b>un piano operativo di 30 giorni</b> per arrivare a un progetto testato sul mercato</li>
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
<li><b>12 ways to make money with AI</b>, each analyzed with the same framework: free and paid tools, time, skills, investment, first clients, pricing, first sale, mistakes, a complete example, a 7-day plan, growth strategies and FAQs</li>
<li><b>5 complete tutorials</b> from idea to launch: an ebook on Etsy, a book on Amazon KDP, Instagram management, a digital product promoted on social media, a small AI services agency</li>
<li><b>A guide to AI tools</b> by category, with prices checked in November 2026 and free alternatives</li>
<li><b>A method for building a digital business</b>: idea, niche, competition, pricing, store, marketing, first clients, retention, automation</li>
<li><b>Advanced prompting techniques</b> and how to use AI with documents, data and autonomous assistants</li>
<li><b>55 professional prompts</b>, ready to copy, plus an appendix of <b>ready-made templates</b> (quotes, reports, content plans)</li>
<li><b>A weekly work system</b> and <b>a 30-day action plan</b> to reach a project tested on the market</li>
<li><b>Risks and rules</b> explained clearly: scams, copyright, privacy, the EU AI Act, tax questions to clarify</li>
</ul>
<p>Every chapter ends with a summary, mistakes to avoid, a practical exercise and a checklist.</p>
<p><b>Who it's for:</b> complete beginners, employees looking for extra income, freelancers and small business owners, content creators.</p>
<p><b>What you won't find:</b> guaranteed income promises. Every financial simulation is clearly labeled as hypothetical.</p>
```

## 6. Parole chiave (7 campi, uguali per ebook e cartaceo)

Diverse da quelle dell'edizione Etsy e dal titolo, per coprire più ricerche.

| # | Italiano | English |
|---|---|---|
| 1 | come guadagnare con chatgpt principianti | how to make money with chatgpt for beginners |
| 2 | lavoro da casa entrate extra online | side hustle ideas work from home |
| 3 | creare prodotti digitali da vendere | create and sell digital products online |
| 4 | business online da zero guida pratica | start an online business from scratch |
| 5 | prompt chatgpt marketing social vendite | chatgpt prompts for marketing and social media |
| 6 | vendere ebook su amazon kdp ed etsy | sell ebooks on amazon kdp and etsy |
| 7 | libro intelligenza artificiale lavoro 2026 | ai business book for beginners 2026 |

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
| Prezzo consigliato | IT **24,90 €** · EN **24,99 $** |
| Distribuzione estesa | facoltativa: con il 40% di royalty su quei canali, al prezzo indicato rende poco; lasciala disattivata all'inizio |

Il costo di stampa per un libro di 267 pagine in bianco e nero lo calcola KDP nella stessa pagina: la royalty è il 60% del prezzo (al netto dell'IVA) meno quel costo. Su un libro di questa lunghezza, al prezzo indicato, resta in genere un margine di diversi euro per copia: verifica la cifra esatta nel calcolatore prima di confermare. Sotto i 9,99 la percentuale scende: non andare sotto.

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
- [ ] KDP Select disattivato (finché la versione Etsy è in vendita)
