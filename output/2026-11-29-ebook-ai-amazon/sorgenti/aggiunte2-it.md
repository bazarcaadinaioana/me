@@CAPITOLO_NUOVO_DOPO: Come scrivere prompt efficaci
# Tecniche avanzate di prompt per lavori professionali {.chapter}

Il metodo RCOFE ti permette di ottenere buoni risultati in quasi tutte le situazioni. Quando però l'AI diventa uno strumento di lavoro quotidiano, per clienti o prodotti in vendita, servono tecniche più precise: per ottenere risultati **coerenti**, **verificabili** e **riutilizzabili**. Questo capitolo te ne presenta sette.

## 1. Gli esempi guidati

Invece di descrivere lo stile che vuoi, mostra due o tre esempi di input e output. È la tecnica più efficace per ottenere un formato preciso.

```text
Trasforma le caratteristiche di un prodotto in un beneficio per il cliente.
Esempio 1 — Caratteristica: "batteria da 5000 mAh" → Beneficio: "Arrivi a sera senza cercare una presa."
Esempio 2 — Caratteristica: "tessuto traspirante" → Beneficio: "Resti fresco anche nelle giornate più calde."
Ora fai lo stesso per: [elenco caratteristiche]
```

## 2. I criteri di valutazione

Prima di chiedere un testo, definisci come lo valuterai. Poi chiedi all'AI di autovalutarsi su quei criteri e di migliorare il risultato.

```text
Scrivi [testo]. Poi valutalo da 1 a 5 su questi criteri:
chiarezza per un principiante, specificità, assenza di frasi fatte,
presenza di un invito all'azione. Per ogni criterio sotto il 4,
riscrivi la parte debole e mostra la versione finale.
```

## 3. L'output strutturato

Quando il risultato deve finire in una tabella, in un foglio di calcolo o in un'automazione, chiedi un formato rigido: tabella con colonne precise, elenco numerato o formato dati come CSV.

```text
Restituisci SOLO una tabella con le colonne: Data | Formato | Titolo |
Testo (max 60 parole) | Hashtag. Nessun testo prima o dopo la tabella.
```

## 4. Le catene di prompt

Per lavori complessi, dividi il processo in fasi, ognuna con il suo prompt, e passa il risultato di una fase alla successiva:

1. **Ricerca**: raccogli i problemi del pubblico.
2. **Strategia**: scegli i 3 messaggi principali.
3. **Struttura**: crea la scaletta.
4. **Scrittura**: sviluppa una sezione alla volta.
5. **Revisione**: correggi con criteri di valutazione.

Ogni fase si controlla prima di passare alla successiva. È più lento di un unico prompt, ma il risultato è molto superiore.

## 5. Il "prompt modello" con variabili

Quando ripeti spesso lo stesso lavoro, crea un modello con parti variabili tra parentesi graffe e salvalo:

```text
Scrivi la descrizione Etsy per {prodotto}, destinato a {pubblico},
formato {formato}. Struttura fissa: 2 frasi sul beneficio, elenco
"Cosa ricevi", "Come si usa" in 3 passi, "Da sapere" (non incluso,
politica di rimborso). Tono: {tono}. Massimo {parole} parole.
```

In questo modo la qualità non dipende dalla giornata: dipende dal modello, che migliori nel tempo.

## 6. Il gioco di ruolo per prepararsi

Simulare clienti, obiezioni, colloqui e trattative è uno degli usi più sottovalutati. Dai all'AI un personaggio dettagliato e chiedile di restare nel ruolo:

```text
Sei la titolare di un ristorante di 40 coperti, molto impegnata,
diffidente verso i consulenti. Hai già pagato un'agenzia che non ha
portato risultati. Rispondi alle mie proposte in modo realistico,
una battuta alla volta, senza aiutarmi. Iniziamo: ti chiamo per
presentarti il mio servizio.
```

## 7. La richiesta di incertezza

Chiedi esplicitamente all'AI di segnalare ciò di cui non è sicura. Riduce le allucinazioni e ti dice dove concentrare le verifiche.

```text
Rispondi alla domanda. Alla fine aggiungi una sezione "Da verificare"
con le affermazioni di cui non sei sicuro o che potrebbero essere
cambiate dopo la tua data di aggiornamento.
```

## Costruire la tua libreria di modelli

| Categoria | Esempi di modelli da salvare |
|---|---|
| Vendita | Messaggio di primo contatto, follow-up, proposta |
| Contenuti | Piano editoriale, script video, carosello |
| Prodotti | Descrizione di vendita, istruzioni d'uso, FAQ |
| Clienti | Report mensile, risposta a un reclamo, onboarding |
| Qualità | Revisione da editor severo, verifica dei fatti |

Dai a ogni modello un nome chiaro, una data e una nota su quando funziona meglio. Rivedi la libreria una volta al mese.

::: {.recap}
### Cosa abbiamo imparato
- Esempi guidati e criteri di valutazione rendono i risultati precisi e costanti.
- L'output strutturato è indispensabile per tabelle, fogli di calcolo e automazioni.
- Le catene di prompt e i modelli con variabili trasformano l'AI in un processo affidabile.
- Il gioco di ruolo e la richiesta di incertezza migliorano preparazione e verifica.

### Errori da evitare
- Ripetere ogni volta prompt diversi per lo stesso lavoro.
- Chiedere lavori complessi in un unico passaggio.
- Non chiedere all'AI di segnalare ciò che non sa.

### Esercizio pratico
Scegli un compito che ripeti spesso. Crea un modello con variabili, aggiungi due esempi guidati e quattro criteri di valutazione. Usalo cinque volte in una settimana e migliora il modello dopo ogni uso.

### Checklist di verifica
- [ ] Ho almeno 3 modelli con variabili salvati.
- [ ] Uso criteri di valutazione per i lavori importanti.
- [ ] So dividere un lavoro complesso in una catena di prompt.
- [ ] Ho simulato almeno una conversazione con un cliente.
:::

@@CAPITOLO_NUOVO_DOPO: Truffe, diritti, privacy e trasparenza
# Gli errori più costosi e come evitarli {.chapter}

Questo capitolo raccoglie gli errori che, nella pratica, fanno perdere più tempo, denaro o reputazione a chi avvia un'attività con l'AI. Per ognuno trovi il segnale d'allarme e la contromisura. Usalo come lista di controllo ogni tre mesi.

## Errori di strategia

| Errore | Segnale d'allarme | Contromisura |
|---|---|---|
| Partire dallo strumento invece che dal problema | "Ho scoperto un tool fantastico, ora cerco a chi venderlo" | Torna alle interviste: quale problema risolvi, per chi? |
| Nicchia troppo ampia | I tuoi testi potrebbero andare bene per chiunque | Riscrivi la promessa nominando un pubblico preciso |
| Troppi progetti insieme | Nessun progetto arriva alla vendita | Uno solo fino alla prima vendita, poi il secondo |
| Copiare un concorrente di successo | Il tuo prodotto è "come quello, ma più economico" | Trova una differenza reale nelle recensioni negative |

## Errori economici

| Errore | Segnale d'allarme | Contromisura |
|---|---|---|
| Prezzi sotto il costo reale | Lavori molto e il conto non cresce | Calcola tariffa minima e netto per vendita (Parte 4) |
| Abbonamenti dimenticati | Addebiti mensili per strumenti che non usi | Revisione mensile degli abbonamenti |
| Pubblicità senza misura | Spendi in annunci senza sapere quanto rendono | Budget minimo, una metrica, verifica settimanale |
| Corsi costosi con promesse | "Guadagna X al mese con il mio sistema" | Valuta con la tabella delle truffe (capitolo precedente) |
| Ignorare tasse e contributi | Incassi senza accantonare nulla | Accantona una percentuale indicata dal commercialista a ogni incasso |

## Errori di qualità

| Errore | Segnale d'allarme | Contromisura |
|---|---|---|
| Pubblicare senza rileggere | Clienti che segnalano errori o frasi strane | Revisione umana obbligatoria prima di ogni consegna |
| Fatti non verificati | Numeri e norme senza fonte | Protocollo di verifica in sei passi |
| Stile riconoscibile e generico | Testi simili a migliaia di altri | Guida di stile, esempi reali, riscrittura con la tua voce |
| Immagini con difetti | Mani, testi o prodotti deformati | Controllo a ingrandimento, ritocco |

## Errori con i clienti

| Errore | Segnale d'allarme | Contromisura |
|---|---|---|
| Lavorare senza contratto | Richieste che crescono senza fine | Preventivo con attività incluse ed escluse, revisioni contate |
| Promettere risultati garantiti | Il cliente contesta i numeri dopo un mese | Prometti metodo, frequenza e trasparenza |
| Chiedere le password personali | Accessi condivisi via messaggio | Ruoli e accessi ufficiali delle piattaforme |
| Sparire dopo la consegna | Nessun cliente torna | Percorso dopo l'acquisto e assistenza |

## Errori con le piattaforme

| Errore | Segnale d'allarme | Contromisura |
|---|---|---|
| Non leggere le regole | Inserzioni rimosse senza capire perché | Leggi le regole ufficiali prima di pubblicare, rileggile ogni trimestre |
| Dichiarazioni mancanti o errate | Moduli compilati di fretta | Compila con calma le sezioni su AI, diritti e contenuti |
| Dipendere da un solo canale | Un cambio di algoritmo azzera le vendite | Lista email e almeno un secondo canale |
| Recensioni scorrette | Scambi di recensioni o compensi | Solo recensioni spontanee di clienti reali |

## La revisione trimestrale in 20 minuti

Ogni tre mesi rispondi a queste domande:

1. Quale attività mi ha portato più risultati con meno ore?
2. Quale attività posso eliminare o automatizzare?
3. I miei prezzi coprono costi, tasse e tempo?
4. Ho letto gli aggiornamenti delle regole delle piattaforme che uso?
5. I miei prodotti contengono informazioni da aggiornare?
6. Ho accantonato quanto serve per imposte e contributi?

::: {.recap}
### Cosa abbiamo imparato
- Gli errori più costosi riguardano strategia, economia, qualità, clienti e piattaforme.
- Ogni errore ha un segnale d'allarme riconoscibile e una contromisura concreta.
- Una revisione trimestrale di 20 minuti previene la maggior parte dei problemi.

### Errori da evitare
- Considerare questi errori "cose che capitano agli altri".
- Rimandare la revisione trimestrale.

### Esercizio pratico
Leggi le cinque tabelle e segna gli errori che stai già commettendo o rischi di commettere. Per ciascuno scrivi la contromisura e una data entro cui applicarla.

### Checklist di verifica
- [ ] Ho individuato i miei tre errori più probabili.
- [ ] Ho fissato nel calendario la revisione trimestrale.
- [ ] Accantono una parte di ogni incasso per imposte e contributi.
:::

@@SEZIONE: Progetto 1: creare un ebook e venderlo su Etsy
## Problemi comuni e soluzioni

| Problema | Soluzione |
|---|---|
| Molte visite, nessuna vendita | Rivedi prezzo, prima immagine e anteprime: il cliente deve capire subito cosa riceve |
| Nessuna visita | Titolo e tag troppo generici: usa le parole dei suggerimenti di ricerca |
| Clienti che non trovano il file | Aggiungi nella descrizione e nel PDF le istruzioni per scaricare e stampare |
| Richieste di rimborso | Specifica meglio formato e contenuto nelle anteprime |

@@SEZIONE: Progetto 2: creare un libro e pubblicarlo su Amazon KDP
## Problemi comuni e soluzioni

| Problema | Soluzione |
|---|---|
| KDP segnala testo fuori dai margini | Aumenta i margini interni secondo la tabella KDP per il numero di pagine |
| Copertina rifiutata | Ricalcola il dorso con il numero finale di pagine e scarica un nuovo modello |
| Il libro non compare nelle ricerche | Rivedi parole chiave e categorie; usa le parole reali dei lettori |
| Ebook con formattazione strana su alcuni dispositivi | Controlla con Kindle Previewer e semplifica tabelle e impaginazione |

@@SEZIONE: Progetto 3: creare un servizio di gestione Instagram con l'AI
## Problemi comuni e soluzioni

| Problema | Soluzione |
|---|---|
| Il cliente approva in ritardo | Fissa nel contratto i tempi di approvazione e un giorno fisso per le revisioni |
| Mancano foto e video reali | Pianifica una sessione mensile di riprese in sede |
| Risultati sotto le attese | Analizza i contenuti migliori, riduci i formati che non funzionano, rivedi l'obiettivo con il cliente |
| Richieste continue fuori dal pacchetto | Preventivo separato per le attività extra |

@@SEZIONE: Progetto 4: creare un prodotto digitale e promuoverlo sui social
## Problemi comuni e soluzioni

| Problema | Soluzione |
|---|---|
| Pochi iscritti alla risorsa gratuita | Rendi più specifica la promessa della risorsa e il gancio dei video |
| Iscritti che non comprano | Aggiungi un'email con un esempio d'uso reale e rispondi alle obiezioni |
| Clienti che non sanno usare il prodotto | Video breve di istruzioni e risposte alle domande più frequenti |
| Vendite solo durante il lancio | Inserisci il prodotto nella sequenza di benvenuto permanente |

@@SEZIONE: Progetto 5: creare una piccola attività di servizi AI per aziende
## Problemi comuni e soluzioni

| Problema | Soluzione |
|---|---|
| Il personale non usa lo strumento | Formazione pratica sui loro casi reali e una persona di riferimento interna |
| Risposte dell'assistente imprecise | Aggiorna il documento di conoscenza e aggiungi esempi di risposte corrette |
| Il cliente teme per la privacy | Mostra piani aziendali, impostazioni dei dati e regole d'uso scritte |
| Il progetto si allarga senza fine | Progetti pilota a perimetro chiuso, estensioni con nuovo preventivo |
