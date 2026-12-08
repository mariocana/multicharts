"""ib60_long_nq_tetto: variante di ib60_long_nq con il tetto al rischio (SPEC v1 bloccata).

UNICA differenza dalla madre: alla chiusura della barra IBEnd (09:30 CT) il giorno non si tratta se
ibHigh - ibLow > MaxIBWidth (248,50 punti): (248,50 + 0,25) x $2 + $2,50 di costi = $500 per micro.
Confronto con mezzo tick di margine (MaxIBWidth + TickSize/2), uguale nell'EasyLanguage. Stop sempre sul
minimo dell'IB: non si accorcia, si salta il giorno. Il resto e' la regola della madre, qui sotto.

Una serie: barre da 1 minuto di NQ, ora di Chicago, etichetta = ora di CHIUSURA del minuto.
Initial Balance 9:30-10:30 ET = 8:30-9:29:59 CT = barre con etichetta 08:31..09:30. Dalla barra dopo
la 09:30 (cioe' dalle 10:30:00 ET) buy stop a IBhigh + 1 tick, rimesso a ogni minuto, attivo fino alla
barra con etichetta 14:00 CT (= minuto 14:59 ET, ultimo in cui puo' scattare). Stop = sell stop sul minimo
dell'IB, messo insieme al buy stop (inattivo finche' non c'e' posizione, attivo gia' nella barra del
fill), fisso, preso al tocco. Nessun target. Uscita a mercato all'apertura del minuto 15:55 ET
(14:55 CT): ordine alla chiusura della barra con etichetta 14:55. Al massimo un trade al giorno
(anche se chiuso dallo stop). Solo long.

Scelte di esecuzione (la regola non le cambia):
- mezze sedute escluse (regola): il giorno si tratta solo se nei dati c'e' la barra con etichetta
  14:55 CT. E' un controllo sul calendario (le chiusure anticipate sono note in anticipo), fatto
  guardando avanti nei dati solo per l'esistenza di quella barra.
- il tick e' 0,25; il motore arrotonda il buy stop al tick per eccesso.

L'EasyLanguage gemello e' research-engine/idee/ib60_long_nq_tetto/IB60LongTetto.txt: stessi nomi dei
segnali (IB60.L, IB60.L.SL, IB60.L.Flat); al posto dello sguardo avanti ha la lista esplicita delle date
senza la barra 14:55 CT (research-engine/idee/ib60_long_nq/mezze_sedute_dai_dati.txt).
"""

DEFAULT = dict(IBStart=831, IBEnd=930, LastEntry=1400, FlatTime=1455, TickSize=0.25, MaxIBWidth=248.5,
               NumContracts=1)


class IB60_LONG_NQ_TETTO:
    def __init__(self, **inp):
        self.p = dict(DEFAULT, **inp)
        self.dataPrec = None
        self.ibHigh, self.ibLow = 0.0, 999999.0
        self.giornoOK = False
        self.nTrade = 0                   # total_trades visti
        self.fatto = False                # trade del giorno gia' preso

    def _seduta_completa(self, ctx):
        d, i = ctx.b().data, ctx.i + 1
        while i < len(ctx.barre):
            x = ctx.barre[i]
            if x.data != d:
                return False
            if x.ora >= self.p['FlatTime']:
                return x.ora == self.p['FlatTime']
            i += 1
        return False

    def su_barra(self, ctx):
        p, b = self.p, ctx.b()
        t = b.ora

        if b.data != self.dataPrec:
            self.ibHigh, self.ibLow = 0.0, 999999.0
            self.giornoOK = self.fatto = False
            self.dataPrec = b.data

        if ctx.total_trades > self.nTrade:
            self.nTrade = ctx.total_trades
            self.fatto = True
        mp = ctx.market_position
        if mp != 0:
            self.fatto = True

        if p['IBStart'] <= t <= p['IBEnd']:
            self.ibHigh = max(self.ibHigh, b.h)
            self.ibLow = min(self.ibLow, b.l)
            if t == p['IBEnd']:
                ibLargo = self.ibHigh - self.ibLow > p['MaxIBWidth'] + p['TickSize'] / 2
                self.giornoOK = self.ibHigh > 0 and not ibLargo and self._seduta_completa(ctx)

        if not self.giornoOK:
            return

        if mp == 0 and not self.fatto and p['IBEnd'] <= t < p['LastEntry']:
            ctx.buy('IB60.L', p['NumContracts'], self.ibHigh + p['TickSize'], 'stop')
            ctx.sell('IB60.L.SL', self.ibLow, 'stop')

        if mp == 1:
            if t >= p['FlatTime']:
                ctx.sell('IB60.L.Flat')
            else:
                ctx.sell('IB60.L.SL', self.ibLow, 'stop')
