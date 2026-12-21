"""Bygg en fristående svensk rapportsida utan externa skript."""
import json
from datetime import timedelta,date
from pathlib import Path
from model import CONFIG,weekly,analyse,change,read
import csv


def build():
    w=weekly()
    asof=min(date.today(),date.fromisoformat(w[-1]['date'])+timedelta(days=7))
    out=Path('docs')
    out.mkdir(exist_ok=True)
    data={'weeks':w,'results':[],'date':asof.isoformat(),'messages':[],
          'last':{name:max(read(name)).isoformat() if read(name) else None for name in ('daily.csv','monthly.csv','sweden.csv')}}
    if json.loads(Path('data/status.json').read_text()):
        data['messages'].append('En kompletterande källa kunde inte uppdateras. Kontrollera körloggen och källdatumen.')
    if 'gap' not in w[-1]:
        data['messages'].append('Svensk tvåårsränta saknas för senaste veckan. Den separata jämförelsen av tvåårsräntor kräver Riksbankens data.')
    history=[]
    for c in CONFIG:
        a=analyse(w,c)
        for r in a.pop('stream'):
            i=r['i']
            history.append([w[i]['date'] if i<len(w) else asof.isoformat(),w[i-1]['obs'],c[0],r['state'],
                            ('Ned' if r['side']==-1 else 'Upp') if r['active'] else '–',
                            int(r['active'] and r['flags'][3]),int(r['active'] and r['flags'][5])])
        data['results'].append(a)
    with (out/'historik.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f,delimiter=';')
        writer.writerow(['Bedömningsdatum','Underlag t.o.m.','Horisont','Status','Bevakad USD-riktning','Varningsvillkor','Bekräftelsevillkor'])
        writer.writerows(sorted(history))
    payload=json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False)
    (out/'index.html').write_text(Path('template.html').read_text().replace('##DATA##',payload))
    (out/'latest.json').write_text(json.dumps({'date':data['date'],'last':w[-1],'signals':[a['now'] for a in data['results']]},indent=2,ensure_ascii=False)+'\n')
    print(asof,w[-1]['obs'],[a['now']['state'] for a in data['results']])


if __name__=='__main__':
    build()
