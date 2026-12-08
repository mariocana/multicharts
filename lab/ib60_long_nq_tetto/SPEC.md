# SPEC — IB60 long NQ con tetto al rischio (Stage 0)

> **Variante di `ib60_long_nq`** (madre: SPEC v1 bloccata, EasyLanguage v1, Python v2), famiglia `orb_breakout`.
>
> **Cosa cambia, e solo questo**: un **tetto al rischio del trade**. Il giorno in cui l'ampiezza dell'Initial
> Balance (massimo meno minimo delle barre 08:31-09:30 CT) è tale che la perdita allo stop, dal prezzo d'ingresso
> (IBhigh + 1 tick) al minimo dell'IB, più i costi di un giro, supererebbe **$500 per micro** (MNQ, $2 a punto),
> **quel giorno non si entra**. Con i costi del Lab la soglia è **ampiezza IB ≤ 248,50 punti** (il conto è sotto, in
> «Il tetto»). Lo stop resta sul minimo dell'IB: non lo si accorcia, si salta il giorno.
>
> **Perché**: con lo stop sul minimo dell'IB senza tetto, il trade peggiore della madre supera il limite per micro
> della prova d'ingresso nel book prop «con il book» (verifica_prop v1: trade peggiore dell'IS ≤ $500 per micro).
> Il valore di $500 **non viene dai dati**: è quel limite, scritto nelle regole del Lab. È la variante 1 («tetto allo
> stop, con il giorno saltato») pre-registrata nella SPEC della madre.
>
> Tutto il resto è **identico alla madre**: orari, buy stop a IBhigh + 1 tick, stop sul minimo dell'IB attivo nella
> barra del fill, uscita a mercato alle 15:55 ET, un trade al giorno, solo long, mezze sedute escluse (la lista
> `HalfDays` dai dati nell'EasyLanguage, lo sguardo avanti sulla barra 14:55 nel motore).

> **Avvertenza: non è un primo sguardo.** La madre ha già girato IS 2020-2024 e OOS 2025-2026 sugli stessi dati, con
> la stessa regola tranne il tetto. I giorni in cui le due strategie entrano sono un sottoinsieme di quelli della
> madre, con gli stessi trade: IS e OOS di questa variante non sono indipendenti da quello che la madre ha mostrato
> (al desk, non a me: io non ho visto i numeri). Il **verdetto OOS è asimmetrico**: un OOS buono vale poco (la sorella
> l'ha già visto, e il tetto è stato scelto dopo i suoi risultati, anche se il valore viene dalle regole e non dai
> dati); un OOS cattivo vale per intero.

**Ipotesi**: su NQ, nei giorni in cui l'Initial Balance (9:30-10:30 ET) è ampio al più 248,50 punti e il prezzo ne
rompe il massimo fra le 10:30 e le 15:00 ET, un long aperto 1 tick sopra quel massimo, con lo stop sul minimo dell'IB
e tenuto fino alle 15:55 ET, rende in media più di zero al netto di commissioni e slippage, e il suo trade peggiore
pianificato non supera $500 per micro.

**Perché**: le ragioni della madre, invariate.
- *Teoria dell'asta (Market Profile)*: la prima ora fissa il range in cui la giornata cerca un prezzo accettato.
  Se il prezzo esce sopra e ci resta, la giornata diventa un trend day o una double distribution, e chi compra la
  rottura sta dalla parte giusta per il resto della seduta. Nei balance day la regola non entra.
- *Il Nasdaq tende a salire* (afflussi passivi, fondi pensione, buyback, megacap): spiega perché il long e non lo
  short. Da solo non dice niente sulla rottura.
- Un flusso possibile, senza fonte: gli stop di chi ha venduto il massimo della prima ora stanno poco sopra quel
  massimo. Il nostro buy stop sta nello stesso punto e compra mentre quegli stop scattano.

Il tetto **non è un filtro di edge**: non viene da un'idea su quali giorni rendono di più, ma dal rischio che una
prop accetta. Il suo effetto sull'edge non lo so prevedere con un segno: i giorni con l'IB larghissimo sono i giorni
di volatilità alta (marzo 2020, 2022), dove la rottura può valere di più (trend day ampi) o di meno (rotazioni
violente che prendono lo stop pieno). La variante toglie la coda sinistra pianificata e con lei una parte, ignota,
della coda destra.

**Cosa la rende diversa da quello che è già morto o già misurato**:
- `orb_breakout` (NQ, range di 30 minuti, ingresso sulla chiusura a 5 minuti, target 1R, morta fuori campione) e
  `orb_breakout_es` (lo stesso su ES, senza edge già in IS): qui il range è di **60 minuti**, l'ingresso è un **ordine
  stop sul massimo**, **solo long**, **nessun target** (uscita a tempo, profilo da trend day). È la stessa differenza
  della madre.
- `ib60_long_nq`, la madre: la differenza è **solo** il giorno saltato quando l'IB è più largo di 248,50 punti. Il
  rischio che la critica della madre scriveva (che sia la rottura del range d'apertura su un NQ in salita) resta
  intero: il tetto non lo affronta.

**Chi perde**: come nella madre. Chi vende il massimo della prima ora aspettando una rotazione nel range (trader
«responsive» del Market Profile, mean reverter di breve): vince spesso e poco nei giorni di equilibrio, perde tutto
insieme nei trend day. Una parte del guadagno non la perde nessuno: se viene dal drift del Nasdaq è premio per il
rischio azionario di qualche ora. Un perdente obbligato non lo so nominare.

**Fonte**: la regola è quella della madre: Xax, live «Blood, Sweat & Scalps» del 18/11/2026 (trascrizione in
`research-engine/idee/ib60_long_nq/fonti/trascrizione_live_18nov.md`, regole in `fonti/ib60_long.md`; fonte
`praticante`, backtest mostrati «solo i migliori», nessun OOS separato). Il tetto **non è della fonte**: viene dalla
regola del Lab «trade peggiore dell'IS ≤ $500 per micro» (verifica_prop v1, regola del desk) e dalla variante 1
pre-registrata nella SPEC della madre.

| | |
|---|---|
| Famiglia | rottura del range d'apertura (ORB), Initial Balance 60 minuti, solo long, uscita a tempo, **tetto al rischio con giorno saltato** |
| Strumento · TF · sessione | **@NQ · 1 minuto** · serie Globex 24h, grafico in **ora di Chicago (CT)**, orari con l'**etichetta di chiusura** della barra (come `Time` di EasyLanguage) |
| Armamento | IB = massimo e minimo delle barre con etichetta **08:31 … 09:30 CT** (9:30:00-10:29:59 ET), massimi e minimi compresi. Giorno valido solo se la seduta è completa (vedi «Mezze sedute» della madre, riga 8) **e se IBhigh − IBlow ≤ 248,50 punti** (`MaxIBWidth`), deciso alla chiusura della barra 09:30 |
| Trigger | **buy stop a IBhigh + 1 tick (0,25)**, emesso alla chiusura di ogni barra da quella con etichetta **09:30** fino a quella con etichetta **13:59** compresa: è vivo nelle barre **09:31 … 14:00 CT** (10:30:00-14:59:59 ET). Se una barra apre già sopra il livello, fill all'apertura; se no al livello |
| Exit | **stop**: sell stop **esattamente sul minimo dell'IB**, preso al tocco, fisso (niente trailing, niente pareggio), emesso insieme al buy stop e quindi **attivo già nella barra del fill**; **nessun target**; **uscita a tempo** a mercato con l'ordine emesso alla chiusura della barra **14:55 CT**, eseguito all'apertura del minuto 14:55:00 CT (15:55 ET), che MultiCharts etichetta **14:56** |
| Guardrail | **al massimo 1 trade al giorno**, anche se chiuso dallo stop (niente rientro); solo long; flat la sera (mai oltre le 14:56 CT); **nessun trade nei giorni con l'IB più largo di 248,50 punti** |
| Trade/giorno | 0-1 |
| Profilo atteso | come la madre (WR fra 45% e 55%, R:R realizzato sopra 1, t modesto), con **meno trade**: i giorni saltati sono quelli con l'IB largo. Il tetto è in punti fisso mentre il livello di NQ (e con lui l'ampiezza tipica della prima ora) è salito molto dal 2020 al 2026: [stima] nell'IS i giorni saltati stanno soprattutto nel 2020 (marzo-aprile) e nel 2022, e sono una minoranza; **nell'OOS 2025-2026 e nella finestra della s1 la quota dei giorni saltati è molto più alta**, quindi l'OOS sarà più sottile dell'IS. Vedi «Pre-registrazione» |

**IS**: 2020-01-01 → 2024-12-31 · **OOS**: 2025-01-01 → oggi. Le finestre standard, come la madre (con
l'avvertenza in cima: non sono un primo sguardo).

## Il tetto: il conto che porta a 248,50 punti

Per micro (MNQ, **$2 a punto**, tick 0,25 = $0,50), sul percorso pianificato: ingresso a IBhigh + 0,25, uscita allo
stop su IBlow.

- distanza in punti fra ingresso e stop: **(IBhigh − IBlow) + 0,25** = W + 0,25, con W l'ampiezza dell'IB;
- perdita di prezzo: (W + 0,25) × $2;
- commissione di un giro su MNQ: **$1,50** (`comm_micro_rt` di LucidFlex 50k in prop_eval, la prop del book; è anche
  la commissione del report, $15 a giro su NQ, diviso 10, cioè quello che fa il Lab quando prende «report / 10»);
- slippage del Lab: **1 tick per lato**, $0,50 per lato su MNQ, **$1,00 a giro**;
- costi di un giro: **$2,50 per micro**.

Condizione: (W + 0,25) × 2 + 2,50 ≤ 500 → W + 0,25 ≤ 248,75 → **W ≤ 248,50 punti**.

| ampiezza IB W | distanza ingresso-stop | MNQ, perdita allo stop con costi | NQ (×10) | si entra? |
|---|---|---|---|---|
| 248,25 | 248,50 | $499,50 | $4.995 | sì |
| **248,50** | **248,75** | **$500,00** | **$5.000** | **sì (non supera $500)** |
| 248,75 | 249,00 | $500,50 | $5.005 | no, giorno saltato |

La soglia è **inclusiva**: si entra con W ≤ 248,50, si salta da 248,75 in su (i prezzi stanno sulla griglia di
0,25). Nel codice il confronto è `ibHigh - ibLow <= MaxIBWidth + TickSize / 2` (con `MaxIBWidth = 248,5`): sulla
griglia del tick è la stessa cosa, e un errore di rappresentazione dei prezzi non può far decidere diversamente
MultiCharts e il motore in un giorno di confine.

**Il buco dichiarato del tetto.** Il tetto limita la perdita **pianificata**, non quella realizzata. Due casi possono
ancora portare un trade oltre $500 per micro, e quindi far fallire proprio il controllo per cui la variante nasce:
- il buy stop eseguito all'apertura di una barra che apre già sopra IBhigh + 0,25 (ingresso più alto del livello);
- il sell stop eseguito all'apertura di una barra che apre già sotto IBlow (uscita più bassa del livello).

Su NQ a 1 minuto, in RTH, sono salti di pochi tick nei casi normali: contano solo nei giorni con W vicino a 248,50.
**Non metto un margine** (la regola è quella del desk: dal prezzo d'ingresso pianificato al minimo dell'IB); lo
dichiaro come rischio. Nota: il controllo del Lab (`giudica_prop`) prende il trade peggiore del report IS diviso 10,
e il report ha lo slippage a 0; la mia soglia conta anche lo slippage, quindi è più prudente del controllo di circa
$1 per micro.

## La regola, riga per riga

Uguale alla madre (SPEC v1, «La regola, riga per riga»), con il tetto nella riga 3. Le scelte di lettura del codice
della misura restano così.

1. **Orari.** In ora di Chicago, con l'etichetta di chiusura del minuto: la barra «09:30» è il minuto
   09:29:00-09:29:59 CT. Input: `IBStart 831`, `IBEnd 930`, `LastEntry 1400`, `FlatTime 1455`, `TickSize 0.25`,
   **`MaxIBWidth 248.5`**, `NumContracts 1`. Su un grafico in ora di New York gli stessi input sarebbero un'altra
   strategia: il grafico è in CT.
2. **Giorno.** Il giorno è la data di calendario della barra: IB, «trade fatto» e validità si azzerano alla prima
   barra con una data nuova (la mezzanotte, dentro la sessione Globex 17-16).
3. **Initial Balance e tetto.** Massimo e minimo delle barre con `IBStart ≤ Time ≤ IBEnd` (08:31-09:30). La validità
   del giorno si decide alla chiusura della barra 09:30: se quella barra non c'è, quel giorno non si tratta; se è una
   mezza seduta (riga 8), nemmeno; **se `IBhigh − IBlow > MaxIBWidth` (più largo di 248,50 punti), nemmeno**. La
   decisione cade nello stesso istante in cui si emetterebbe il primo buy stop: non guarda avanti.
4. **Ingresso.** Da flat, se il giorno è valido e non c'è già stato un trade, alla chiusura di ogni barra con
   `IBEnd ≤ Time < LastEntry` si emette `Buy ("IB60.L") NumContracts next bar at IBhigh + TickSize stop`. L'ordine
   è rimesso a ogni minuto, allo stesso livello per tutto il pomeriggio.
5. **Stop.** Insieme al buy stop, da flat, si emette `Sell ("IB60.L.SL") next bar at IBlow stop` (attivo già nella
   barra del fill, schema `OBO-L-SL0`). In posizione, lo stesso sell stop si rimette a ogni barra prima della 14:55.
   Se ingresso e stop cadono nello stesso minuto, decide il percorso della barra da 1 minuto (open → estremo più
   vicino → l'altro → close), come in MultiCharts.
6. **Uscita a tempo.** In posizione, alla chiusura della barra con `Time ≥ FlatTime` (la 14:55), si emette
   `Sell ("IB60.L.Flat") next bar at market`; in quella barra lo stop non si rimette.
7. **Un trade al giorno.** Dopo un ingresso (anche se chiuso nella stessa barra dallo stop) non si emette più nessun
   ordine d'ingresso fino al giorno dopo.
8. **Mezze sedute escluse.** Il giorno si tratta solo se nei dati c'è la barra con etichetta **14:55 CT**. Il motore
   lo controlla guardando avanti nei dati solo per l'esistenza di quella barra (controllo sul calendario);
   l'EasyLanguage ha la **lista esplicita** `HalfDays` della madre (60 date dai dati, dal 2020 al 27/11/2026), da
   allungare a mano per le sedute corte future. Identico alla madre.

`SetExitOnClose` nell'EasyLanguage resta come rete: con la riga 8 non scatta mai.

I nomi dei segnali sono quelli della madre (`IB60.L`, `IB60.L.SL`, `IB60.L.Flat`): la strategia in MultiCharts è
un'altra (`Mario_IB60LongTetto`), la regola d'ordine è la stessa.

## Conti (1 contratto NQ = $20 a punto; MNQ = un decimo, $2 a punto)

Lo stop è largo quanto l'IB, **con il tetto**: la perdita pianificata allo stop pieno è al più **$500 per micro**
($5.000 su NQ), costi compresi. Un trade al giorno, quindi la giornata peggiore è il trade peggiore.

| | NQ (1 contratto) | MNQ (1 micro) |
|---|---|---|
| Stop, giornata tipica [stima, IB 150 punti] | (150,25 × $20) + $15 + $10 = $3.030 | $303 |
| Stop al tetto (IB 248,50 punti) | $5.000 | **$500** |
| Target | nessuno | nessuno |
| **Worst day** | = worst trade: al più $5.000 pianificati, di più solo con un fill all'apertura oltre il livello (sopra) | al più $500 pianificati, idem |

Con 1 micro su LucidFlex 50k: la giornata peggiore pianificata ($500) sta dentro il DLL ($1.200) e consuma un quarto
dell'MLL ($2.000). Due stop pieni di fila al tetto consumano metà dell'MLL.

## Cosa è congelato e cosa è libero

**Congelato**: tutto quello della madre (IB 08:31-09:30 CT, buy stop a IBhigh + 1 tick, finestra d'ingresso fino alla
barra 14:00 CT, stop sul minimo dell'IB preso al tocco e attivo nella barra del fill, nessun target, uscita a mercato
dopo la barra 14:55 CT, 1 trade al giorno, solo long, esclusione dei giorni senza la barra 14:55 CT) **e il tetto
`MaxIBWidth = 248,50 punti`**, che viene dal limite di $500 per micro e dai costi del Lab, non dai dati. Se il limite
della prova prop o i costi cambiano, la soglia nuova è un'altra variante.

**Libero**: solo gli input orari per far combaciare il fuso del grafico (gli stessi istanti, scritti nel fuso del
chart) e `NumContracts` per il sizing del conto. Nessun parametro da ottimizzare.

## Varianti pre-registrate (non applicate: ognuna sarebbe un'idea nuova con madre, e conta nel registro)

1. **Rottura o drift**: un long tenuto dalle 10:30 alle 15:55 ET tutti i giorni validi (con lo stesso tetto e lo
   stesso stop sul minimo dell'IB), senza aspettare la rottura. Se la regola non fa meglio, la rottura dell'IB non
   aggiunge niente al drift. È il confronto che la critica della madre chiede.
2. **IVB30 long**: la stessa logica con un range di 30 minuti (regole della stessa fonte in `ivb30.md`).
3. **Tetto in proporzione al prezzo** (per esempio in percentuale di NQ invece che in punti fissi): renderebbe la
   quota dei giorni saltati più stabile nel tempo, ma non garantirebbe più il limite in dollari per micro, che è il
   motivo di questa variante. La scrivo solo per dire perché qui non c'è.

Lo short non è una variante: la fonte stessa dice che non ha vantaggio.

## Pre-registrazione
- attesa: in IS 2020-2024 **meno trade della madre**, [stima] fra 550 e 680 (la madre ne dichiarava circa 700 a
  priori, 0,59 al giorno su circa 1.230 sedute valide): il tetto in punti fissi toglie soprattutto giorni del
  2020 (marzo-aprile) e del 2022, quando NQ stava fra 7.000 e 16.000 e una prima ora dell'1,5-2,5% supera i 248
  punti; negli altri anni dell'IS è raro. **WR fra 45% e 55%** (la regola d'uscita è la stessa: niente target,
  uscita a tempo che taglia molte perdite prima dello stop) e **t fra 0 e 1,7, al centro intorno a 1**, come la
  madre: togliere i giorni più volatili riduce la dispersione per trade (che sta sotto il t) ma toglie anche alcuni
  dei trend day più ampi, e non so quale effetto prevalga. Il trade peggiore dell'IS per micro atteso **≤ $500**,
  salvo un fill all'apertura oltre il livello in un giorno con W vicino al tetto. Nell'OOS 2025-2026 (NQ sopra
  20.000) mi aspetto una quota di giorni saltati molto più alta che nell'IS, quindi meno trade al giorno e un OOS
  più sottile. Non è un primo sguardo (avvertenza in cima): un t IS vicino a quello della madre non aggiunge prove.
- costi: commissione **$7,50 per contratto per lato** nel report (MultiCharts e motore, $15 a giro su NQ; sul micro
  $1,50 a giro, quella di LucidFlex in prop_eval). Slippage **1 tick per lato** (0,25 punti, $5 per lato su NQ, $10
  a giro; $0,50 per lato su MNQ) su ogni ordine, anche sul buy stop d'ingresso, sullo stop e sull'uscita a tempo:
  **non sta né nel codice né nelle Settings di MultiCharts (Slippage 0)**, lo aggiunge il Lab quando valuta
  (`lab/slippage.py`, perimetro), così la replica confronta i punti. Entrambi entrano nel conto del tetto (sopra):
  $2,50 a giro per micro.
- micro: 1 micro (MNQ) per la prova d'ingresso nel book prop: il tetto è fatto per 1 micro ($500 pianificati,
  dentro il DLL di $1.200 di LucidFlex), e con 2 micro la giornata peggiore pianificata ($1.000) starebbe al limite.
