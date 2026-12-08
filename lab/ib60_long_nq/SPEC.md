# SPEC — IB60 long NQ (Stage 0)

> **Variante di `orb_breakout`** (madre morta fuori campione). Questa SPEC pre-registra **esattamente la regola
> dell'ipotesi v1 già misurata** dal codice della misura (`python v1`, `backtest-engine/strategie/ib60_long_nq.py`),
> con le sue scelte di lettura. Non cambia niente: niente tetto allo stop, niente filtri, nessun parametro nuovo.

**Ipotesi**: su NQ, nei giorni in cui il prezzo rompe il massimo della prima ora RTH (Initial Balance, 9:30-10:30
ET) fra le 10:30 e le 15:00 ET, un long aperto 1 tick sopra quel massimo, con lo stop sul minimo dell'IB e tenuto
fino alle 15:55 ET, rende in media più di zero al netto di commissioni e slippage.

**Perché**: due ragioni dalla fonte, nessuna delle due un flusso obbligato.
- *Teoria dell'asta (Market Profile)*: la prima ora fissa il range in cui la giornata cerca un prezzo accettato.
  Se il prezzo esce sopra e ci resta, la giornata diventa un trend day o una double distribution, e chi compra la
  rottura sta dalla parte giusta per il resto della seduta. Nei balance day la regola non entra.
- *Il Nasdaq tende a salire* (afflussi passivi, fondi pensione, buyback, megacap): spiega perché il long e non lo
  short. Da solo però non dice niente sulla rottura: il confronto che separa rottura e drift è nelle varianti.
- Un flusso possibile, senza fonte: gli stop di chi ha venduto il massimo della prima ora stanno poco sopra quel
  massimo. Il nostro buy stop sta nello stesso punto e compra mentre quegli stop scattano.

**Cosa la rende diversa da quello che è già morto** (`orb_breakout` su NQ: range di 30 minuti, ingresso sulla
chiusura a 5 minuti, stop all'estremo opposto, target 1R, flat nel pomeriggio, morta fuori campione;
`orb_breakout_es`: lo stesso su ES, senza edge già in IS): il range dura **60 minuti** (l'IB intero, non i primi 30);
si entra con un **ordine stop sul massimo**, non sulla chiusura di una barra; **solo long**; **nessun target**, il
trade si tiene fino alle 15:55 ET e quindi il profilo è da trend day (vince di rado e tanto), non da 1R. Resta della
famiglia la rottura del range d'apertura con lo stop all'estremo opposto. Il rischio che la critica scrive è che sia
di nuovo la madre su un NQ in salita: lo dico qui e non lo correggo, perché l'idea è di Mario (PORTA = user).

**Chi perde**: chi vende il massimo della prima ora aspettando una rotazione nel range (trader «responsive» del
Market Profile, mean reverter di breve). Vince spesso e poco nei giorni di equilibrio, perde tutto insieme nei trend
day, e per questo non cambia profilo. Una parte del guadagno non la perde nessuno: se viene dal drift del Nasdaq è
premio per il rischio azionario di qualche ora. Un perdente obbligato non lo so nominare.

**Fonte**: Xax, live «Blood, Sweat & Scalps» del 18/11/2026. Trascrizione in
`research-engine/idee/ib60_long_nq/fonti/trascrizione_live_18nov.md` (regola a voce 00:16:32-00:16:53), regole
complete dalla slide, riportata nella copia del desk `fonti/ib60_long.md`. Fonte `praticante`: nessun OOS separato,
backtest mostrati «solo i migliori» e «in parte col senno di poi» (live del 25/11), e per sua ammissione nel 2026 la
regola non è profittevole. I suoi numeri non sono i nostri.

| | |
|---|---|
| Famiglia | rottura del range d'apertura (ORB), Initial Balance 60 minuti, solo long, uscita a tempo |
| Strumento · TF · sessione | **@NQ · 1 minuto** · serie Globex 24h, grafico in **ora di Chicago (CT)**, orari con l'**etichetta di chiusura** della barra (come `Time` di EasyLanguage) |
| Armamento | IB = massimo e minimo delle barre con etichetta **08:31 … 09:30 CT** (9:30:00-10:29:59 ET), massimi e minimi compresi. Giorno valido solo se la seduta è completa (vedi «Mezze sedute») |
| Trigger | **buy stop a IBhigh + 1 tick (0,25)**, emesso alla chiusura di ogni barra da quella con etichetta **09:30** fino a quella con etichetta **13:59** compresa: è vivo nelle barre **09:31 … 14:00 CT** (10:30:00-14:59:59 ET). Se una barra apre già sopra il livello, fill all'apertura; se no al livello |
| Exit | **stop**: sell stop **esattamente sul minimo dell'IB**, preso al tocco, fisso (niente trailing, niente pareggio), emesso insieme al buy stop e quindi **attivo già nella barra del fill**; **nessun target**; **uscita a tempo** a mercato con l'ordine emesso alla chiusura della barra **14:55 CT**, eseguito all'apertura del minuto 14:55:00 CT (15:55 ET), che MultiCharts etichetta **14:56** |
| Guardrail | **al massimo 1 trade al giorno**, anche se chiuso dallo stop (niente rientro); solo long; flat la sera (mai oltre le 14:56 CT) |
| Trade/giorno | 0-1 |
| Profilo atteso | WR fra 45% e 55%, R:R realizzato sopra 1 (vincenti lunghi nei trend day, perdenti spesso parziali per l'uscita a tempo), t modesto. Vedi «Pre-registrazione» |

**IS**: 2020-01-01 → 2024-12-31 · **OOS**: 2025-01-01 → oggi. Le finestre standard: la fonte copre 2021-2026 in un
blocco solo, senza OOS, quindi nessun motivo per spostarle.

## La regola, riga per riga (come la applica il codice della misura)

Il riferimento è il codice della misura (`python v1`). Le scelte di lettura sono sue e restano così.

1. **Orari.** In ora di Chicago, con l'etichetta di chiusura del minuto: la barra «09:30» è il minuto
   09:29:00-09:29:59 CT. Input: `IBStart 831`, `IBEnd 930`, `LastEntry 1400`, `FlatTime 1455`, `TickSize 0.25`,
   `NumContracts 1`. Su un grafico in ora di New York gli stessi input sarebbero un'altra strategia: il grafico è in CT.
2. **Giorno.** Il giorno è la data di calendario della barra: IB, «trade fatto» e validità si azzerano alla prima
   barra con una data nuova (la mezzanotte, dentro la sessione Globex 17-16).
3. **Initial Balance.** Massimo e minimo delle barre con `IBStart ≤ Time ≤ IBEnd` (08:31-09:30). La validità del
   giorno si decide alla chiusura della barra 09:30: se quella barra non c'è, quel giorno non si tratta.
4. **Ingresso.** Da flat, se il giorno è valido e non c'è già stato un trade, alla chiusura di ogni barra con
   `IBEnd ≤ Time < LastEntry` si emette `Buy ("IB60.L") NumContracts next bar at IBhigh + TickSize stop`. L'ordine
   è rimesso a ogni minuto (in EasyLanguage un ordine stop vale una barra sola), e lo stesso livello per tutto il
   pomeriggio. Il livello è sulla griglia del tick (il massimo è un prezzo scambiato, più un tick).
5. **Stop.** Insieme al buy stop, da flat, si emette `Sell ("IB60.L.SL") next bar at IBlow stop`: è lo schema di
   `OBO-L-SL0` (calibrato), che rende lo stop attivo già nella barra in cui il buy stop viene eseguito. In posizione,
   lo stesso sell stop si rimette a ogni barra prima della 14:55. Se ingresso e stop cadono nello stesso minuto,
   decide il percorso della barra da 1 minuto (open → estremo più vicino → l'altro → close), come in MultiCharts.
6. **Uscita a tempo.** In posizione, alla chiusura della barra con `Time ≥ FlatTime` (la 14:55), si emette
   `Sell ("IB60.L.Flat") next bar at market`; in quella barra lo stop non si rimette.
7. **Un trade al giorno.** Dopo un ingresso (anche se chiuso nella stessa barra dallo stop, cosa che si riconosce
   dal numero di trade chiusi) non si emette più nessun ordine d'ingresso fino al giorno dopo.
8. **Mezze sedute escluse.** Il giorno si tratta solo se nei dati c'è la barra con etichetta **14:55 CT** (la prima
   barra con `Time ≥ 1455` di quella data deve essere proprio la 14:55). Il codice della misura lo controlla
   guardando avanti nei dati **solo per l'esistenza di quella barra**: è un controllo sul calendario, perché le
   chiusure anticipate sono note in anticipo. Il conteggio dei giorni esclusi **è da verificare con la meccanica**:
   oltre alle mezze sedute vere (venerdì dopo il Ringraziamento, vigilia di Natale, a volte il 3 luglio, chiusura
   12:15 CT) la regola del codice esclude anche ogni seduta in cui CME chiude gli indici a mezzogiorno CT, cioè le
   festività USA con Globex aperto (Martin Luther King, Presidents Day, Memorial Day, Juneteenth, 4 luglio, Labor
   Day, Ringraziamento), se nei dati ci sono le barre della mattina. Quindi probabilmente più delle «circa 3
   all'anno» dell'ipotesi.

### Cosa non si replica in EasyLanguage

Le prime sette righe si replicano una per una. **La riga 8 no**: EasyLanguage non può guardare avanti nei dati per
sapere, alle 9:30 CT, se oggi ci sarà la barra 14:55. La regola **non cambia**; l'implementazione fedele in
EasyLanguage è una **lista esplicita di date** escluse (tutte le sedute senza la barra 14:55 CT, dal 2020 a oggi,
dal calendario CME degli indici), e la replica trade per trade dice se la lista coincide con i giorni che il codice
della misura esclude. Come si costruisce quella lista (e chi la conferma) si decide col desk prima del codice. Le
alternative che non guardano avanti, come `SetExitOnClose` lasciato chiudere la mezza seduta, cambierebbero la regola
e sarebbero una variante.

`SetExitOnClose` nell'EasyLanguage si può tenere come rete: con la regola 8 non scatta mai.

## Conti (1 contratto NQ = $20 a punto; MNQ = un decimo, $2 a punto)

Lo stop è **largo quanto l'IB, senza tetto**: il rischio per trade non è fisso. Perdita piena su uno stop:
(ampiezza IB + 1 tick) × $20, più 2 tick di slippage ($10) e $15 di commissioni. Un trade al giorno, quindi la
giornata peggiore è il trade peggiore: lo stop pieno, più l'eventuale apertura di un minuto già sotto lo stop (fill
all'apertura, peggiore del livello). Non c'è target.

L'ampiezza dell'IB su NQ nel 2020-2024 **non l'ho misurata** (non ho i dati a 1 minuto in locale e non è compito
della SPEC): i numeri qui sotto sono **[stima]**.

| ampiezza IB | NQ, stop pieno con costi | MNQ, stop pieno con costi |
|---|---|---|
| 100 punti [stima, giornata tranquilla] | $2.030 | ~$203 |
| 150 punti [stima, giornata tipica] | $3.030 | ~$303 |
| **~248 punti (il limite della prova con il book)** | **~$4.990** | **~$500** |
| 400 punti [stima, giornate del 2020 e del 2022] | $8.030 | ~$803 |
| 600 punti [stima, la coda] | $12.030 | ~$1.203 |
| Target | nessuno | nessuno |
| **Worst day** | = worst trade, stop pieno sull'IB più largo del campione | idem ÷ 10 |

Per il micro la commissione è quella della prop, che mette il Lab; lo slippage è 1 tick MNQ per lato ($0,50).

**Il rischio previsto, scritto prima.** La prova d'ingresso nel book «con il book» chiede il **trade peggiore
dell'IS ≤ $500 per micro**, cioè un IB di circa 248 punti con i costi. Con uno stop senza tetto, nei giorni di
volatilità del 2020 (marzo) e del 2022 quel limite è a rischio, e una sola giornata con l'IB largo può consumare il
DLL ($1.200 su LucidFlex) e gran parte dell'MLL ($2.000) anche con 1 micro. Lo dichiaro come rischio atteso; **non
è un motivo per cambiare la regola**: il tetto è una variante.

## Cosa è congelato e cosa è libero

**Congelato** (tutto viene dalla fonte o è una scelta di lettura già misurata): IB 08:31-09:30 CT, buy stop a
IBhigh + 1 tick, finestra d'ingresso fino alla barra 14:00 CT, stop sul minimo dell'IB preso al tocco e attivo nella
barra del fill, nessun target, uscita a mercato dopo la barra 14:55 CT, 1 trade al giorno, solo long, esclusione dei
giorni senza la barra 14:55 CT.

**Libero**: solo gli input orari per far combaciare il fuso del grafico (gli stessi istanti, scritti nel fuso del
chart) e `NumContracts` per il sizing del conto. Nessun parametro da ottimizzare.

## Varianti pre-registrate (non applicate: ognuna sarebbe un'idea nuova con madre, e conta nel registro)

1. **Tetto allo stop** (in punti o in multipli di ATR, con il giorno saltato se l'IB lo supera): è la risposta al
   rischio dei conti qui sopra, e la causa di morte 4 del documento di ricerca. Non qui: cambia l'idea.
2. **Rottura o drift**: un long tenuto dalle 10:30 alle 15:55 ET tutti i giorni validi, con lo stesso stop sul
   minimo dell'IB, senza aspettare la rottura. Se la regola non fa meglio, la rottura dell'IB non aggiunge niente al
   drift. È il confronto che la critica chiede; se il desk lo gira è una misura in più.
3. **IVB30 long**: la stessa logica con un range di 30 minuti. È un'altra idea della stessa fonte (regole in
   `ivb30.md`), e il range di 30 minuti è quello della madre.

Lo short (IB60 short) non è una variante: la fonte stessa dice che non ha vantaggio.

## Pre-registrazione
- attesa: in IS 2020-2024 circa 700 trade (0,59 al giorno dichiarati dal venditore su circa 1.230 sedute valide),
  **WR fra 45% e 55%** e **t fra 0 e 1,7, al centro intorno a 1**. Il WR: con PF 1,24 dichiarato e un R:R realizzato
  vicino o sopra 1 (niente target, uscita a tempo che taglia molte perdite prima dello stop), WR ≈ PF/(PF + R:R)
  sta sul 50-55%, più in basso se il R:R realizzato è sopra 1. Il t: ai numeri del venditore (circa $185 a trade su
  1 NQ, dispersione per trade dell'ordine dell'ampiezza IB, circa $3.000) t ≈ 185/3.000 × √700 ≈ 1,6; ma i suoi
  numeri sono i migliori fra più varianti, col senno di poi, e senza OOS, quindi mi aspetto meno, e anche vicino a
  zero. Se il risultato viene dagli anni in salita e il 2022 è fortemente negativo, è il drift e non la rottura.
- costi: commissione **$7,50 per contratto per lato** nel report (MultiCharts e motore, $15 a giro). Slippage
  **1 tick per lato** (0,25 punti, $5 per lato su NQ, $10 a giro; $0,50 per lato su MNQ) su ogni ordine, anche sul
  buy stop d'ingresso, sullo stop e sull'uscita a tempo: **non sta né nel codice né nelle Settings di MultiCharts
  (Slippage 0)**, lo aggiunge il Lab quando valuta (`lab/slippage.py`, perimetro), così la replica confronta i
  punti. Costo totale a giro su 1 NQ: circa $25, non i $15 dell'ipotesi: sui numeri dichiarati il margine sul costo
  scende da circa 12 a circa 7 volte.
- micro: 1 micro (MNQ) per la prova d'ingresso nel book prop: lo stop senza tetto non lascia spazio per di più.
