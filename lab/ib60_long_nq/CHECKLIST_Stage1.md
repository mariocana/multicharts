# CHECKLIST Stage 1 — IB60Long (ib60_long_nq)

Codice: `IB60Long.txt` (EasyLanguage), in MultiCharts **`Mario_IB60Long`** (Signal); gemello Python
`backtest-engine/strategie/ib60_long_nq.py`. SPEC: **v1 bloccata** nel Lab. Lo Stage 1 controlla solo la meccanica:
il risultato in dollari non conta.

## Chart

| | |
|---|---|
| Simbolo | **@NQ** continuo |
| Timeframe | **1 minuto** |
| Sessione | **CME Globex 17:00-16:00 CT senza pause** (non RTH, non un template con la pausa 15:15-15:30) |
| Timezone | **Exchange (CT)**. Gli input sono in ora di Chicago: su un chart in ora di New York sono un'altra strategia e nessun errore lo segnala |
| Barre | timbrate alla chiusura (la barra «09:30» è il minuto 09:29:00-09:29:59 CT) |
| Bar Magnifier | **spento, oppure 1 minuto** (su un chart da 1 minuto è lo stesso). **Mai tick**: il motore usa il percorso della barra da 1 minuto (open → estremo più vicino → l'altro → close); con il tick cambierebbero i casi di ingresso e stop nello stesso minuto |
| IOG | off |
| Commissione | **$7,50 per contratto per lato** |
| Slippage | **0** (lo aggiunge il Lab quando valuta, 1 tick per lato) |
| Point value | $20 (verificalo nel foglio Settings del report) |
| Max bars back | basso (1-5): il codice non ha riferimenti storici |
| Periodo del chart | **dal 26/08/2026 00:00 al 04/12/2026 23:59** (gli ultimi 100 giorni dei dati al 04/12/2026, come la s1 del motore). Non serve riscaldamento: l'IB si costruisce nello stesso giorno. **Il periodo giusto è la finestra della s1 del motore come la gira il desk** (ultimo giorno dei dati − 100 giorni): se quando si gira i dati vanno oltre il 04/12, sposta inizio e fine del chart sulla stessa finestra e, se nei giorni nuovi c'è una seduta corta (senza la barra 14:55 CT, per esempio la vigilia di Natale), aggiungila prima alla lista `HalfDays` |

Input ai default della SPEC: `IBStart 831`, `IBEnd 930`, `LastEntry 1400`, `FlatTime 1455`, `TickSize 0.25`.
Si cambiano solo `NumContracts` e `ShowLog`. Se MultiCharts non compila per un nome (per esempio `TickSize`
riservato), non rinominarlo da solo: dillo al desk.

**La lista delle mezze sedute** (array `HalfDays` in testa al codice) arriva al 27/11/2026, con i dati fino al
04/12/2026. Per periodi successivi va allungata a mano (la prossima seduta corta sarà da aggiungere quando
compare nei dati), altrimenti MultiCharts tratta un giorno che il motore salta.

## Run

| run | `NumContracts` | `ShowLog` | file da esportare (e caricare nel Lab come report s1) |
|---|---|---|---|
| A | 1 | **1** | `IB60_S1_x1.xlsx` + l'Output di PowerLanguage salvato come `IB60_S1_log.txt` |
| B | 10 | 0 | `IB60_S1_x10.xlsx` |

I report vanno esportati **dopo** il blocco della SPEC (fatto).

## Valori per i controlli automatici del judge

| controllo | valore |
|---|---|
| finestra degli orari d'ingresso, come li scrive MC (chiusura della barra del fill) | **`--entrata 0931-1400`**: il buy stop è vivo nelle barre 09:31 … 14:00 CT |
| trade massimi al giorno (per data d'ingresso) | **`--max-giorno 1`** |
| flat la sera | **sì: `--flat`**. Ogni uscita è nello stesso giorno dell'ingresso, al più tardi alle **14:56** CT |
| stop in punti | **non fisso**: è l'ampiezza dell'IB del giorno, cioè (IBhigh + 0,25) − IBlow, diversa per ogni trade. Il judge non deve cercare un valore unico; si controlla con il log (sotto) |
| target in punti | **nessuno** (non c'è target) |

## Cosa deve uscire

- **Segnali**: ingresso solo `IB60.L` (long); uscite solo `IB60.L.SL` e `IB60.L.Flat`. Nessuna uscita `EOD`/exit on
  close (la rete `SetExitOnClose` non deve scattare mai). Nessuno short.
- **Ingressi** con l'ora della barra del fill fra **09:31 e 14:00** CT, nei giorni lun-ven.
- **Uscite a tempo**: tutte con l'ora **14:56** (ordine emesso alla chiusura della 14:55, eseguito all'apertura del
  minuto 14:55:00); prezzo = apertura della barra 14:56.
- **Al massimo un trade al giorno**, anche quando lo stop chiude il trade presto (niente rientro dopo uno stop).
- **Giorni senza trade per regola**, nel periodo: **07/09/2026** (Labor Day), **26/11/2026** (Ringraziamento),
  **27/11/2026** (venerdì dopo). Nel log del run A ci devono essere **esattamente tre** righe `IB60 SKIP`, con
  queste date (1260907, 1261126, 1261127), e nessun trade in quei giorni.

## Controlli

| # | controllo (SPEC) | come si verifica |
|---|---|---|
| 1 | IB = massimo e minimo delle barre 08:31 … 09:30 CT | su 3 giorni a mano: `high=` e `low=` della riga `IB60 IB` del log = massimo e minimo delle barre da 08:31 a 09:30 sul chart (la 08:30 e la 09:31 **escluse**) |
| 2 | ingresso a IBhigh + 1 tick | prezzo d'ingresso = `buystop=` del log; se la barra del fill apre già sopra, prezzo = apertura di quella barra (da annotare, non è un bug) |
| 3 | stop esattamente sul minimo dell'IB, fisso | ogni `IB60.L.SL` esce a `low=` del log di quel giorno (o all'apertura della barra se apre già sotto). Perdita in punti = ingresso − IBlow |
| 4 | stop attivo già nella barra del fill | se capita un trade con ingresso e uscita nella stessa barra (durata 0-1 minuto): l'uscita è `IB60.L.SL`, ed è possibile. Non deve esserci un ingresso seguito da uno stop **mancato** nella barra del fill |
| 5 | uscita a tempo | tutte le `IB60.L.Flat` alle 14:56; nessuna posizione dopo le 14:56 |
| 6 | un trade al giorno | nessun giorno con due ingressi; in un giorno chiuso da uno stop, nessun nuovo ingresso anche se il prezzo torna sopra IBhigh |
| 7 | mezze sedute escluse | le tre righe `IB60 SKIP` sopra, nessun trade il 07/09, 26/11, 27/11 |
| 8 | scaling ×10 | run B: stessi trade, stessi prezzi e orari, P&L e commissioni esattamente ×10 |

## Cosa guardare sul grafico

- Un giorno qualsiasi: la freccia `IB60.L` sulla prima barra (dalla 09:31) il cui massimo tocca IBhigh + 0,25, non
  sulla barra 09:30 né prima.
- Un `IB60.L.SL`: sul livello del minimo della prima ora, non più in basso (salvo apertura della barra già sotto).
- Un `IB60.L.Flat`: sulla barra 14:56, all'apertura.
- Mercoledì 26/11 o venerdì 27/11, e lunedì 07/09: nessuna freccia anche se il prezzo rompe il massimo della prima ora.
- Il cambio dell'ora legale (domenica 01/11/2026): dal 02/11 l'IB resta sulle barre 08:31-09:30 del chart in CT.

## Replica col motore

La replica trade per trade si fa contro la s1 del motore sullo stesso periodo (26/08 → 04/12/2026). Il motore esclude
le mezze sedute guardando avanti nei dati (la barra 14:55 c'è o no); MultiCharts con la lista. Se un trade c'è in
uno solo dei due, il primo sospetto è la lista.
