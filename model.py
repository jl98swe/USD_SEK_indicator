"""Separera informationsmängd, signaldatum och facit. Inga anpassade vikter."""
import csv
from datetime import date,timedelta
from pathlib import Path
from math import log
from statistics import median

# namn, tidigare trend i veckor, förändringsfönster, framförhållning, utfall, trendkrav %, utfallskrav %
CONFIG = [('Kort',4,1,3,4,2,2),('Medel',13,3,6,13,4,4),('Lång',26,6,12,39,6,6)]
RULES = ['USA 2 år','USD brett','SEK mot EUR','Tidig varning','Båda valutorna','Kursbekräftelse','Ränteskillnad 2 år','Ränteskillnad 3 mån','Ränteskillnad 10 år','BIS USA–Sverige']


def read(name):
    file=Path('data')/name
    if not file.exists():
        return {}
    with file.open() as f:
        return {date.fromisoformat(r['date']):{k:float(v) for k,v in r.items() if k!='date' and v} for r in csv.DictReader(f)}


def weekly():
    daily,monthly,se = map(read,['daily.csv','monthly.csv','sweden.csv'])
    weeks=[]
    friday=date(2021,1,8)
    end=min(date.today(),max(k for k,r in daily.items() if 'DEXSDUS' in r)+timedelta(days=3))
    while friday<=end:
        days=[friday-timedelta(days=i) for i in range(5)]
        day=next((k for k in days if len(daily.get(k,{}))==5),None)
        if not day:
            raise ValueError(f'Ingen gemensam observation {friday}')
        d=daily[day]
        x=d['DEXSDUS']
        if not (4<x<25 and .5<d['DEXUSEU']<2 and 50<d['DTWEXBGS']<200):
            raise ValueError(day)
        p=dict(date=friday.isoformat(),obs=day.isoformat(),fx=x,eur=x*d['DEXUSEU'],
               usd=d['DTWEXBGS'],rate=d['DGS2'],euro=d['DEXUSEU'])
        same=next((k for k in days if k<=day and 'SEGVB2YC' in se.get(k,{}) and 'DGS2' in daily.get(k,{})),None)
        if same:
            p['se2']=se[same]['SEGVB2YC']
            p['gap']=daily[same]['DGS2']-p['se2']
        # Tidigast 75 dagar efter månadens första dag. Reviderade serier är endast referenser.
        eligible=[k for k,r in monthly.items() if len(r)==6 and 75<=(day-k).days<=120]
        if eligible:
            m=monthly[max(eligible)]
            p.update(short=m['IR3TIB01USM156N']-m['IR3TIB01SEM156N'],
                     long=m['GS10']-m['IRLTLT01SEM156N'],bis=m['NBUSBIS']/m['NBSEBIS'])
        weeks.append(p)
        friday+=timedelta(days=7)
    return weeks


def change(w,i,n,key='fx'):
    return 100*(w[i][key]/w[i-n][key]-1)


def measure(w,i,c):
    _,trend,fast,lead,h,limit,target=c
    # Utvärdering vid fredagens slut med föregående veckas marknadsdata.
    t=i-1
    prior=change(w,t-fast,trend)
    side=-1 if prior>0 else 1
    active=abs(prior)>=limit
    def turns(key,n=fast):
        if key not in w[t] or key not in w[t-n]:
            return None
        return side*(w[t][key]-w[t-n][key])>0
    rate,usd,sek,fx=map(turns,['rate','usd','eur','fx'])
    early=rate and (usd or sek)
    flags=[rate,usd,sek,early,usd and sek,rate and fx,turns('gap'),
           *[turns(key,max(fast,5)) for key in ('short','long','bis')]]
    return dict(i=i,side=side,active=active,prior=prior,flags=flags,
                state=('Ingen tydlig trend' if not active else 'Kursbekräftelse' if rate and fx
                       else 'Tidig varning' if early else 'Räntebevakning' if rate else 'Ingen varning'),
                trend=change(w,t,fast),us=change(w,t,fast,'usd'),se=change(w,t,fast,'eur'),
                bp=100*(w[t]['rate']-w[t-fast]['rate']))


def turns(w,c,start):
    # Facit beräknas separat. Extremum i symmetriskt fönster med rörelse på båda sidor.
    _,trend,fast,lead,h,limit,target=c
    events=[]
    for i in range(max(start,trend),len(w)-h):
        x=w[i]['fx']
        for side in (-1,1):
            segment=[side*r['fx'] for r in w[i-lead:i+lead+1]]
            if segment.index(min(segment))!=lead:
                continue
            before=max(-side*100*(x/r['fx']-1) for r in w[i-trend:i])
            after=max(side*100*(r['fx']/x-1) for r in w[i+1:i+h+1])
            if before>=limit and after>=target:
                events.append((i,side))
    return events


def analyse(w,c):
    _,trend,fast,lead,h,limit,target=c
    start=trend+fast+1
    stream=[measure(w,i,c) for i in range(start,len(w)+1)]
    events=turns(w,c,start+lead)
    stats=[]
    for j,key in enumerate(RULES):
        alerts=[]
        for r in stream:
            if r['active'] and r['flags'][j] and (not alerts or r['i']-alerts[-1][0]>lead or alerts[-1][1]!=r['side']):
                alerts.append((r['i'],r['side']))
        # Gemensam, fullt observerbar period för signaldatum och kommande toppar/bottnar.
        eligible=[a for a in alerts if start+lead-1<=a[0] and a[0]+lead+h<len(w)]
        pool=set(events)
        matched=[]
        for i,s in eligible:
            candidates=sorted(k for k,b in pool if b==s and i<k<=i+lead)
            if candidates:
                k=candidates[0]
                pool.remove((k,s))
                matched.append((i,k,s))
        valid=[(i,s) for i,s in alerts if i+h<len(w)]
        ret=[s*change(w,i+h,h) for i,s in valid]
        stats.append(dict(name=key,n=len(eligible),matches=matched,
                          coverage=sum(r['flags'][j]!=None for r in stream),
                          count=len(ret),correct=sum(x>0 for x in ret),target=sum(x>=target for x in ret),
                          avg=sum(ret)/len(ret) if ret else None,alerts=alerts,
                          median=median(k-i for i,k,s in matched) if matched else None))
    return dict(config=c,events=events,stats=stats,now=stream[-1],stream=stream)
