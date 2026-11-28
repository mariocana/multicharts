# Il laboratorio come desk di ricerca (12/11/2026)

**Stato: costruito il 12/11/2026, provato il 13/11 su quattro idee note.** La misura e il coder
reggono su sette idee note. Il critico, corretto dopo la prima prova, non uccide più le strategie
vive ma non filtra quasi niente (sezioni «Il giro di prova» e «La seconda prova»). Segue l'[audit del 12/11](audit_2026-11-12.md) e la
decisione di Mario di portare le strategie in live con MultiCharts e la pipeline live di
multicharts (`pipeline_live.md`, ancora in bozza). L'esecuzione ha tre vie: broker futures, bridge
MT5 e, se si vuole, bridge verso il desk Hyperliquid.

**In una riga: questo repository smette di validare e di scegliere, e fa tre cose a monte di
`/lab`: propone ipotesi, le contesta sulle fonti, e misura l'edge in Python prima che esista una
riga di EasyLanguage.** Il verdetto resta a multicharts.

## Lo schema

Tratteggiato = opzionale.

```mermaid
flowchart TB
    TU(["tu: un'idea, un paper,<br/>una strategia di un praticante"])
    TEMA(["un tema dato al ricercatore,<br/>o ricerca libera"])

    subgraph RIC["Ricerca: propone e scarta presto"]
        direction LR
        R["ricercatore<br/>ipotesi e fonti"]
        C["critico<br/>GO o KILL"]
        K["coder<br/>regola nel motore"]
        M["misura<br/>edge sul caso"]
        D["dossier<br/>decidi tu"]
        R --> C --> K --> M --> D
    end

    subgraph VAL["Validazione: la pipeline live, in multicharts"]
        direction LR
        S["SPEC e codice<br/>pre-registrata"]
        F14["motore e MultiCharts<br/>fasi 1-4"]
        F5["size e book<br/>fase 5"]
        F6["forward<br/>fase 6, per ogni via"]
        S --> F14 --> F5 --> F6
    end

    subgraph ESE["Esecuzione: tre vie"]
        MC["MultiCharts sul VPS<br/>segnale e posizione voluta"]
        B1["broker futures<br/>prop, poi IBKR"]
        B2["bridge MT5<br/>CFD delle prop"]
        B3["bridge Hyperliquid<br/>desk e perp"]
        MC --> B1
        MC --> B2
        MC -.-> B3
    end

    QL[("datalake<br/>dati per ricerca, misura e motore")]
    REG[("registro delle idee<br/>ogni idea, viva o morta")]
    CIM(["cimitero"])

    TU --> R
    TEMA --> R
    D --> S
    F6 --> MC
    C -. "KILL" .-> CIM
    M -. "sotto soglia" .-> CIM
    F14 -. "fallisce" .-> CIM
    QL -.-> R
    QL -.-> M
    QL -.-> F14
    R -.-> REG
    CIM -.-> REG

    classDef opt stroke-dasharray:5 5
    class B3 opt
```

- **Il segnale nasce in un posto solo**, MultiCharts. Le tre vie sono solo esecuzione.
- **Solo la prima via esegue lo strumento validato.** MT5 esegue un CFD e Hyperliquid un perp,
  con prezzo, costi e orari diversi, e sul perp il funding: il forward si rifà su ogni via.
- **Lo stesso segnale su tre conti è lo stesso rischio tre volte.** Il bilancio di rischio di
  `pipeline_live.md` si conta sulla somma delle vie.
- **Lo stop d'emergenza sta su ogni venue.** Nel bridge MT5 c'è; sul desk Hyperliquid oggi non
  viene piazzato (audit, sezione 2), e conta solo se si apre la terza via.

## Una correzione a quello che ho detto

Avevo scritto che nel tuo processo nessuno propone le idee. Non è vero: `prompt_ricerca_strategie.md`
descrive un ricercatore (`my-agents/researcher.py`, con `gate0.py` e un database delle fonti) e
dice com'è andata: **nove ricerche, zero candidate vive; dai paper zero su più di dieci; l'unica
viva su diciotto viene dai praticanti.** Il programma non è più su disco e non l'ho letto.

Quindi un agente che propone non basta: c'era già. Le cose che possono cambiare il risultato
sono altre quattro.

| # | cosa cambia | perché conta |
|---|---|---|
| 1 | **Lo spazio di ricerca.** La pipeline prop vuole intraday, flat a fine giornata, 2 segnali al giorno. `come_scegliere_un_paper.md` lo dice: «la letteratura solida è quasi tutta giornaliera o mensile», quindi lo spazio utile era stretto. La pipeline live toglie quei vincoli | è la differenza più grande, e non dipende dagli agenti |
| 2 | **La misura prima del codice.** L'eccesso sul caso oggi si misura con un indicatore EasyLanguage per idea, e tre volte su tre il bug era nell'indicatore | una funzione sola, testata, sugli stessi dati di `motore` |
| 3 | **Un critico separato che apre le fonti.** `gate0.py` ricalcola i filtri; non apre il paper alla pagina citata | è la difesa contro un ricercatore che attribuisce a un autore quello che non ha scritto |
| 4 | **Un conto solo di tutte le idee.** `pipeline_live.md` chiede un t sopra il massimo atteso per il numero totale di idee del programma (20 → 1,9 · 50 → 2,25) | quel numero oggi non lo tiene nessuno |

## Il percorso di un'idea

| passo | chi | cosa | esce |
|---|---|---|---|
| 1 | `/ricerca` | nome, orizzonte e mercato dell'idea; cosa è già stato fatto (`lab.py cerca`) | cartella e voce `idea` nel registro, o un rifiuto se è fuori perimetro |
| 2 | `ricerca-ricercatore` | ipotesi falsificabile, meccanismo, chi perde, fonti con pagina, regola eseguibile, soglia della misura | `hypothesis.md` |
| 3 | `ricerca-critico` | riapre le fonti, applica il filtro del tipo di fonte, fa il conto frequenza × edge contro i costi | `critique.md`: GO o KILL, con una riga `RISERVA` |
| 4 | `ricerca-coder` | scrive la regola come strategia Python del motore, senza vedere numeri | `backtest_engine/strategie/<id>.py` |
| 5 | codice | la misura sull'in-sample, contata nel registro | `misura.json`, SOPRA o SOTTO SOGLIA |
| 6 | `/ricerca` | mette in fila ipotesi, critica e misura | `dossier.md` |
| 7 | tu | decidi se vale una SPEC | il dossier passa a `/lab` |

- **Si ferma dopo 3, 5 e 6.** Un KILL o una misura sotto soglia chiude l'idea, e resta nel
  registro.
- **La soglia della misura si scrive al passo 2**, prima di misurare. Non può stare sotto i
  minimi del perimetro; può essere più severa.
- **Il passo 4 è il costo che il primo disegno non contava.** La misura parte dai trade del
  motore, quindi ogni idea che passa il critico va scritta in Python. Non sono più «secondi»:
  è il lavoro di un agente, e se arriva a una SPEC `lab-coder` riparte da quel file.
- **Ricercatore, critico e coder non vedono mai una misura**, né la propria né quelle delle
  altre idee.
- **L'ordine dei commit è la prova**: ipotesi prima della critica, critica prima del codice,
  codice prima della misura.

## Il perimetro

Sta in [`research-engine/perimetro.yaml`](../research-engine/perimetro.yaml) e si cambia con un commit. Lo
leggono gli agenti e lo fa rispettare il codice.

| cosa | oggi | chi lo fa rispettare |
|---|---|---|
| Orizzonti | **intraday acceso**; daily e swing spenti | `ricerca idea` rifiuta un orizzonte spento |
| Vincoli dell'orizzonte | intraday: flat a fine giornata | il critico |
| Mercati | NQ ed ES (hanno lo storico a 1 minuto); GC, CL e BTC senza dati | `ricerca idea` rifiuta un mercato senza dati |
| Destinazioni | `prop` e `live`, scelta alla nascita dell'idea; `prop` se non la dici | `ricerca idea` rifiuta una destinazione sconosciuta |
| Minimi della misura | dipendono dalla destinazione, vedi sotto | `ricerca measure` stampa SOPRA o SOTTO SOGLIA |
| Tetto mensile | 8 idee nuove alla misura, dalle due porte insieme | `ricerca measure` rifiuta la nona |

- **Per accendere daily o swing non basta cambiare `attivo`.** Serve anche una misura per
  quell'orizzonte (`misura:` nel file): oggi il motore legge barre a 1 minuto di una sessione,
  e non c'è uno storico giornaliero su molti mercati. Con l'orizzonte acceso e la misura
  mancante, `ricerca idea` rifiuta lo stesso.
- **Un perimetro cambiato vale per le idee nuove.** Quelle già nel registro restano con
  l'orizzonte e il mercato del loro giorno.

### Le destinazioni (aggiunte il 17/11)

Fino al 16/11 il desk aveva una sola coppia di minimi, pensata per la prop. Il perché della
differenza è in [`prop_vs_live.md`](prop_vs_live.md).

| | `prop` | `live` |
|---|---|---|
| A cosa serve | una eval o un conto funded | soldi propri, anche in demo |
| Errori standard | almeno 3,0 | almeno 3,0 |
| Dollari al giorno per micro | almeno $10 | nessun minimo |
| Media per trade | non guardata | stampata contro $7 per micro, non uccide |

- **Cosa non cambia.** Orizzonti, mercati e tetto mensile sono gli stessi. Il live oggi resta
  intraday e flat a fine giornata: per tenere una posizione overnight serve accendere daily, che
  non ha ancora una misura.
- **Cosa il desk non guarda nemmeno per il live.** Concentrazione per anno, robustezza al cambio
  di regime e drawdown a cinque anni restano criteri di `/lab`, non della misura preliminare.
- **Una destinazione per idea.** Non si cambia dopo la nascita: la stessa idea per l'altra
  destinazione è un'idea nuova con `--parent`, e conta una misura in più. Le idee nate prima
  del 17/11 (Monday Long) sono `prop`.
- **Il minimo del live è una scelta da rivedere.** Togliere i dollari al giorno e tenere i 3
  errori standard è il punto di partenza scelto il 17/11, non un numero derivato da un conto.

### Due controlli fatti dal codice (aggiunti il 17/11)

Sono nati da due errori del giro di Monday Long.

| controllo | comando | cosa fa |
|---|---|---|
| Il muro sulle fonti | `ricerca fonti <id>` | legge `idee/<id>/fonti/` prima che un agente la apra. Rifiuta se trova righe che parlano di una nostra misura; elenca le righe con numeri di performance, da controllare a mano |
| La meccanica | `python3 -m backtest_engine.meccanica <id>` | gira l'in-sample e stampa solo conteggi, giorni e orari. È il controllo che il coder può fare da solo |

- **L'errore del muro.** Il desk aveva passato al ricercatore la SPEC intera di Monday Long, con
  dentro una misura del 10/11. Sulla SPEC intera il comando trova 15 righe e rifiuta.
- **L'errore della meccanica.** Il controllo del coder passava da uno script suo, che i permessi
  hanno bloccato; l'ha fatto il desk. Il comando non stampa prezzi, punti o dollari, e non conta
  le uscite per segnale: target contro stop sarebbe un win rate.
- **Il limite.** `ricerca fonti` cerca parole e forme, non capisce il testo: una riga che passa
  può ancora dire troppo, e i PDF non li legge. Il muro resta una regola che il desk segue.
- **Strategia già in pipeline.** Se `lab.py cerca` trova la stessa strategia in `/lab`, il desk
  si ferma e chiede prima di registrarla.
- **Modelli.** Dal 17/11 critico e coder girano su Sonnet, il ricercatore su Opus.

## Le due porte

| | parte da | cosa fa il ricercatore |
|---|---|---|
| **Tu** | un'osservazione, un paper, una strategia di un praticante | la mette in forma: ipotesi falsificabile, meccanismo, chi perde, fonti con pagina, cosa la ucciderebbe |
| **Il ricercatore** | un tema che gli dai, o una ricerca libera nella letteratura | propone lui l'ipotesi, nella stessa forma |

Dal passo 2 in poi il percorso è identico.

- **Anche la tua idea passa dal critico e dalla misura.** Il critico non sa chi l'ha proposta.
- **Ogni idea entra nel registro appena nasce**, anche se muore dopo cinque minuti.
- **Il tetto mensile vale sulla somma** delle due porte.
- **Precedenza alle tue.** L'unica strategia viva su diciotto viene dai praticanti, e dalle nove
  ricerche automatiche nessuna. La ricerca libera serve soprattutto sullo spazio che la pipeline
  live apre: giornaliero e swing.
- **Una terza porta resta chiusa: la variante di un'idea morta.** È un'idea nuova, con il
  riferimento alla madre nel registro, e conta nel totale.

## Come si avvia un'idea

In una sessione Claude Code aperta in questo repository:

| cosa hai | cosa scrivi |
|---|---|
| un paper | `/ricerca nuova` e il PDF o il link |
| un'idea tua, o una strategia di un praticante | `/ricerca nuova` e l'idea con parole tue |
| un tema | `/ricerca tema flussi di fine mese sugli indici` |
| niente, vuoi una proposta | `/ricerca tema` |
| vuoi sapere a che punto sono le idee | `/ricerca stato` |

Il desk ti chiede nome, orizzonte e mercato, poi fa i passi 1-6 fermandosi dopo il critico,
dopo la misura e sul dossier.

- **Un paper può contenere più idee.** Il ricercatore scrive la migliore ed elenca le altre:
  ognuna, se la apri, è una cartella e una voce nel registro.
- **La regola eseguibile la scrive il ricercatore**, dalla fonte: cosa è un setup, quando si
  entra, stop, target, uscita a tempo. Senza parametri liberi. È il punto in cui un'idea vaga
  diventa falsificabile o muore.
- **Se il comando rifiuta**, l'idea non esiste: fuori perimetro, o tetto mensile raggiunto.

## Il dossier

È la fase 0 di `pipeline_live.md` («perché dovrebbe esistere, e continuare?») già compilata.

| sezione | chi la scrive |
|---|---|
| Ipotesi, meccanismo, chi perde e perché non smette | ricercatore |
| Fonti: autore, anno, rivista, pagina, cosa dice | ricercatore, verificate dal critico |
| I filtri di `come_scegliere_un_paper.md`, uno per riga, con sì / no / non stabilito | critico |
| Cosa la ucciderebbe, e la soglia della misura | ricercatore, prima della misura |
| Misura: eccesso sul caso, setup al giorno, dollari al giorno per micro, periodo, dati usati | codice |
| I due punti più deboli che la SPEC deve guardare | critico |

## La misura preliminare

- **Cosa misura.** Win rate osservato meno win rate di un random walk con la stessa geometria
  realizzata, più frequenza e dollari al giorno per micro. È il metro di
  `cosa_uccide_le_strategie.md`: non dipende dal rapporto target/stop.
- **Si calcola dai trade del motore**, non da un indicatore: stop e target risolti sul percorso
  a 1 minuto, ogni trade conta, R:R realizzato al netto dei costi. I tre bug degli indicatori
  di misura qui non hanno dove stare.
- **Calibrata su DriftPullback**, in-sample 2020-2024: WR 63,55% (SPEC 63,5%), R:R 0,641
  (0,640), caso 60,92% (61,0%), eccesso +2,62 punti (+2,6), t 3,03 (3,01). È un test
  (`backtest_engine/test_misura.py`). VWAP Fade e ON Reversal non sono calibrabili: non
  sono nel motore, e ON Reversal era su YM, che nel lake non c'è.
- **Solo in-sample.** Il comando non ha un'opzione per altri periodi: mai la riserva di
  `pipeline_live.md` né l'out-of-sample 2025-2026.
- **Ogni misura conta.** È uno sguardo ai dati: entra nel registro e nel totale delle idee.
- **Non autorizza una strategia**: «un indicatore di misura al massimo la propone».

Dati che ci sono oggi nel lake:

| per cosa | cosa c'è | cosa manca |
|---|---|---|
| Intraday su indici | ES e NQ a 1 minuto, fino all'08/10/2026 | GC e CL (in `motore` sono «da fare») |
| Contesto | COT, VIX, catena opzioni SPX, GEX, calendario utili | |
| Cripto | BTCUSDT a 1 minuto dal 2019, perp Hyperliquid giornalieri, funding orario | intraday Hyperliquid oltre 208 giorni |
| Giornaliero su molti futures | solo ES e NQ | **tutto il resto**: senza, la letteratura giornaliera non è misurabile |

L'ultima riga è il lavoro sui dati che questa proposta richiede davvero.

## Dove sta ogni pezzo

| pezzo | dove | stato |
|---|---|---|
| Skill del desk di ricerca | `.claude/skills/ricerca/` | nuova |
| Ricercatore, critico, coder | `.claude/agents/ricerca-*.md` | nuovi |
| Perimetro | `research-engine/perimetro.yaml`, `research-engine/src/ricerca/perimetro.py` | nuovo |
| Comandi `idea`, `measure`, `kill` | `research-engine/src/ricerca/cli.py` | nuovi |
| Voci `idea`, `measure`, `killed` | `research-engine/src/ricerca/registry.py` | nuove |
| Misura | `backtest_engine/misura.py` | nuova |
| `datalake/` | | resta, ed è il centro. Serve un backup (punto 3 della scaletta) |
| `alpha-quant/`, `/quant-factory`, agenti `factory-*` | | tolti il 12/11/2026: la fabbrica Hyperliquid è chiusa. Restano nella storia di git, fino al commit `7cc21f9` |
| `hyperliquid-bridge/` | | era `trading-desk/`: tolte strategie, ciclo e shadow, resta il connettore. Fermo finché il bridge MultiCharts → Hyperliquid non c'è; cosa manca è nel suo README |

## Il confine con `/lab`

Dal 12/11/2026 multicharts sta in questo repository, in `multicharts/`.

- **Passa un file solo**: il dossier, che va in `multicharts/strategies/<X>/`.
- **Il desk di ricerca non scrive `pipeline_status.json` e non lancia `lab.py`**: da lì in poi
  lavora `/lab`.
- **Il conto totale delle idee** sta nel registro. Come arriva a `lab.py` è una decisione aperta.

## Cosa non aspettarsi

- **La maggior parte delle idee morirà comunque.** Cambia dove: ai passi 3 e 4, in minuti.
- **Il risultato dipende più dal punto 1 che dagli agenti.** Se la ricerca resta su intraday
  con flat a fine giornata, lo spazio è quello di prima e le nove ricerche a zero dicono
  cosa aspettarsi.
- **Più idee alzano la soglia per tutte.** Con 50 idee misurate il t richiesto in fase 2 è
  2,25 contro 1,9 con 20. Un desk che ne propone dieci a settimana consuma quel margine in un mese.
- **Autonomo fino al dossier.** Dopo, il tempo è quello di MultiCharts, tranne per le famiglie
  su cui `motore` è calibrato.

## Da decidere (Mario)

| | oggi | alternativa |
|---|---|---|
| Quando accendere daily e swing | spenti: prima serve uno storico giornaliero e una misura per quell'orizzonte | |
| Mercati | NQ ed ES | esportare GC e CL da MultiCharts (in `motore` sono «da fare»); BTC da Binance |
| Tetto mensile | 8 | un altro numero in `perimetro.yaml` |
| Chi tiene il conto totale delle idee per la soglia t di `pipeline_live.md` | il registro di qui (`ricerca status`), letto a mano quando `/lab` scrive la SPEC | un conto in `lab.py` |
| Le idee dei praticanti | alla pari dei paper | solo paper |

## Il giro di prova (12-13/11/2026)

Quattro idee già note, rifatte da zero con gli agenti alla cieca (senza il cimitero, le cartelle
delle strategie e le misure). Registro a parte, `research-engine/registro/prova_impianto.jsonl`, per non
contare nel totale idee già guardate. Cartelle in `research-engine/idee/prova_*`.

| idea | esito vero | critico | misura | misura contro il noto |
|---|---|---|---|---|
| VWAP Pullback | morta al Gate 2 | **KILL**: 0,5-0,7 trade al giorno, sotto il minimo; $3 al giorno per micro anche con i numeri del corso | non misurata | |
| NQ First5 | morta al Gate 2 | **KILL**: non testata su futures, nessuna prova dopo il 2021 | **sotto soglia**: eccesso +1,81 pp, 1,3 errori standard, $8,52 al giorno | 1.291 trade, WR 51,43%, media $85,75. Il report MC: 1.291 trade, WR 51,4%, $86,83 |
| VWAP Fade | morta alla misura | **KILL**: nessuna fonte misura il fade, l'unica evidenza recente va al contrario | **sotto soglia**: eccesso −3,10 pp, −5,1 errori standard | la misura a primo tocco su NQ dava −1,67 pp: stesso segno |
| DriftPullback | **viva** | **KILL**: fonti non apribili, nessun flusso obbligato, nessuno che perde | **sopra soglia**: +2,62 pp, 3,18 errori standard, $15,05 al giorno | la SPEC: +2,6 pp, t 3,01 |

La misura è stata lanciata anche dopo un KILL, come diagnosi: nel flusso vero un KILL chiude l'idea.

**Cosa ha funzionato.**

- **La misura distingue le tre che ha visto**: due morte sotto soglia, la viva sopra.
- **Il coder regge.** Da una regola scritta in prosa ha rifatto NQ First5 con lo stesso numero di
  trade del report MultiCharts, 1.291, e la media a $1 di distanza.
- **Il ricercatore non abbellisce.** Su tutte e quattro ha scritto da solo che le fonti non
  avevano pagine verificate e, dove era vero, che non sapeva nominare chi perde.
- **Il critico ha ucciso VWAP Pullback per la ragione giusta**, con il conto: frequenza sotto
  il minimo per costruzione.

**Cosa non ha funzionato.**

- **Il critico ha ucciso anche DriftPullback, l'unica viva.** Così com'è uccide tutto: quattro
  KILL su quattro. Non distingue, quindi oggi non serve.
- **Le ragioni dicono dove sbaglia.** Applica i filtri dei paper a una strategia di un
  praticante: «testata su futures», «flusso obbligato», «t ≥ 3 dichiarato». DriftPullback non
  ne passa nessuno e funziona lo stesso. `prompt_ricerca_strategie.md` lo diceva già il 26/10:
  i praticanti entrano con un filtro loro, perché l'unica viva viene da lì.
- **Una fonte che non si può aprire è diventata un KILL.** Il tutorial di DriftPullback sta in
  `protocollo/`, che non è stato importato nell'unione. Il critico non poteva aprirlo.
- **Il conto dei costi dipende dalla frequenza attesa**, che prima della misura è una stima:
  per DriftPullback a 1 segnale al giorno non passava, a 2 sì. Quella vera è 2,7.

**Limiti della prova.**

- Quattro idee. Dice che il critico è troppo severo, non di quanto.
- Su DriftPullback non era alla cieca fino in fondo: `come_scegliere_un_paper.md`, lettura
  obbligata, dice che è «l'unica sopravvissuta». Il critico l'ha uccisa lo stesso.
- Per DriftPullback la misura ha usato la strategia già calibrata nel motore, non una
  riscritta dal coder: su quell'idea la misura sopra soglia era già nota.
- Due limiti del motore emersi dai coder: non esegue «alla chiusura di questa barra» (entra
  all'apertura della dopo), e quando stop e target cadono nello stesso minuto decide con il
  percorso della barra, non «vince lo stop».

**Il critico dopo la prova (16/11/2026).** Corretto guardando quattro idee: va riprovato su
idee diverse, e fino ad allora la correzione è un'ipotesi.

| | regola | perché |
|---|---|---|
| 1 | KILL solo per ragioni dure: fuori perimetro, regola non eseguibile, conto dei costi che non passa nemmeno nel caso favorevole, dati che non abbiamo, variante non dichiarata | sono le ragioni che la misura non può smentire |
| 2 | fonti deboli, nessun flusso obbligato, nessuno che perde: punti deboli nel dossier, non un KILL | la misura costa minuti e decide meglio; DriftPullback li ha tutti e tre |
| 3 | il filtro dipende dal tipo di fonte: quello dei paper, quello dei praticanti (P1-P6 di `prompt_ricerca_strategie.md`), nessuno per un'idea propria | quello dei paper uccide tutti i praticanti, e l'unica viva è una di loro |
| 4 | «non verificato» è un esito a sé, diverso da «no»: una fonte che non si apre non uccide | altrimenti decide cosa c'è nel repository, non cosa dice la fonte |
| 5 | una riga `RISERVA`: se manca una voce che il filtro chiama eliminatoria, il desk chiede a Mario prima di spendere una misura | i tuoi eliminatori restano una decisione tua, non un automatismo |

Il costo: più idee arrivano alla misura, e ogni misura conta nel totale che alza la soglia t. Il
tetto mensile e la riga `RISERVA` servono a questo.

## La seconda prova, con il critico corretto (16/11/2026)

Tre idee diverse dalle prime quattro, stesse regole: agenti alla cieca, registro di prova,
cartelle in `research-engine/idee/prova2_*`.

| idea | fonte | esito vero | critico | misura | misura contro il noto |
|---|---|---|---|---|---|
| Overnight Bias | praticante | **viva** | GO, riserva sì | **sopra soglia**: +12,96 pp, 5,62 errori standard, $14,06 al giorno | strategia già calibrata nel motore |
| ORB Breakout (base) | praticante | morta: la base al Gate 2, la variante fuori campione | GO, riserva sì | **sotto soglia**: +2,53 pp, 1,45 errori standard, $4,39 al giorno | 822 trade, t 1,19 |
| Last Half-Hour | paper | morta al Gate 2 | GO, riserva sì | **sotto soglia**: +1,24 pp, 0,87 errori standard, $1,57 al giorno | 1.249 trade, t 0,58. Il report MC: 1.247 trade, t 0,52 |

**Sulle due prove insieme, sette idee:**

- **La misura ha dato l'esito giusto su sei idee misurate su sei**: quattro morte sotto soglia,
  due vive sopra.
- **Il coder ha rifatto due report MultiCharts da una regola in prosa**: NQ First5 con 1.291
  trade su 1.291, Last Half-Hour con 1.249 su 1.247 e t 0,58 contro 0,52.
- **Il critico corretto non uccide più la strategia viva**, e i suoi punti deboli sono giusti:
  su ORB ha scritto che la regola è solo long su un periodo in cui NQ sale e che il nostro
  in-sample copre quello del corso. È il motivo per cui ORB è poi morta fuori campione.

**Cosa la seconda prova dice del critico.**

- **Ora non filtra quasi niente.** Tre GO su tre. In sette idee una sola ragione dura (VWAP
  Pullback, conto dei costi), e quella il critico corretto non l'ha rivista.
- **La riga `RISERVA` non distingue**: «sì» su tutte e tre, compresa quella viva. Con fonti che
  non si aprono è sempre «sì», quindi il desk si fermerebbe a chiedere ogni volta.
- **Quindi ogni idea arriva alla misura e consuma un posto.** Le due prove ne hanno consumati
  sei su otto, nel registro di prova. Il tetto mensile è il vero filtro, non il critico.
- **Il critico vale per il dossier**, non per la selezione: dice cosa guardare quando la
  misura passa.

**Tolto dal perimetro il 16/11: `segnali_al_giorno_min`.** Contraddiceva i fatti: Overnight Bias
fa 0,35 trade al giorno ed è viva, perché porta $14 al giorno per micro. Il vincolo che resta è
il minimo in dollari al giorno; la frequenza conta solo dentro quel conto.

**Limiti.**

- Sette idee, tutte su NQ, tutte intraday.
- Per le due strategie vive la misura ha usato il codice già calibrato, non quello di un coder.
- Il critico di Last Half-Hour ha visto per errore una riga con l'esito dell'idea e lo ha
  dichiarato.
- La misura dice se c'è un edge in-sample. ORB con la variante giusta in-sample passava (t 2,8)
  ed è morta dopo: quel tipo di morte resta al fuori campione della pipeline.

## Cosa manca

1. **Guardare la riga `RISERVA` sulle prossime idee vere.** Resta, per decisione di Mario del
   16/11; nella seconda prova era «sì» su tutte e tre.
2. **La misura per daily e swing**, il giorno in cui si accendono.
3. **Il conto delle idee dentro `lab.py`**, se si decide di non leggerlo a mano.
4. **Due cose nel motore**, se servono: l'ordine «alla chiusura di questa barra» e la regola
   prudente quando stop e target cadono nello stesso minuto.
