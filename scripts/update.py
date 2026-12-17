"""Collect daily published AGMARKNET prices, with a documented secondary mirror."""
import json, os, datetime as dt, re, concurrent.futures as cf
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import urlencode
P=Path('site/data.json')
MARKETS=[
('Maharashtra','Nagpur','Nagpur',['Nagpur','APMC Nagpur','Nagpur APMC','Kalamna','Kalamana']),
('Maharashtra','Pune','Pune',['Pune','Pune APMC']),
('Maharashtra','Nasik','Lasalgaon',['Lasalgaon','Lasalgaon APMC']),
('Maharashtra','Thane','Vashi',['Mumbai','Vashi','Mumbai APMC']),
('Madhya Pradesh','Indore','Indore',['Indore','Indore APMC']),
('Rajasthan','Kota','Kota',['Kota','Kota APMC']),
('Karnataka','Bangalore','Bengaluru',['Bangalore','Bengaluru','Bangalore APMC']),
('Delhi','Delhi','Azadpur',['Azadpur','Azadpur APMC','Delhi Azadpur']),
('Gujarat','Rajkot','Rajkot',['Rajkot','Rajkot APMC']),
('Gujarat','Junagarh','Gondal',['Gondal','Gondal APMC']),
('Punjab','Ludhiana','Ludhiana',['Ludhiana','Ludhiana APMC']),
('Haryana','Karnal','Karnal',['Karnal','Karnal APMC']),
('Uttar Pradesh','Agra','Agra',['Agra','Agra APMC']),
('Telangana','Hyderabad','Bowenpally',['Bowenpally','Bowenpally APMC']),
('Tamil Nadu','Chennai','Koyambedu',['Koyambedu','Koyambedu APMC']),
('West Bengal','Burdwan','Burdwan',['Burdwan','Bardhaman','Burdwan APMC']),
('Bihar','Patna','Patna',['Patna','Patna APMC'])]
# Queries are state/market scoped; exact normalized aliases prevent mixing distinct yards.
def get(url,q=None):
    if q:url+='?'+urlencode(q)
    with urlopen(Request(url,headers={'User-Agent':'MandiPulse educational dashboard/1.0','Accept':'application/json'}),timeout=15) as r:return json.load(r)
def norm(s):return re.sub(r'[^a-z0-9]','',str(s).lower())
def day(s):
    for f in ('%Y-%m-%d','%d/%m/%Y','%d-%m-%Y'):
        try:return dt.datetime.strptime(str(s)[:10],f).date().isoformat()
        except ValueError:pass
    raise ValueError('date')
def parse(r,m,source):
    state,district,label,aliases=m
    a={norm(k):v for k,v in r.items()}
    def v(*keys):
        return next((a[norm(k)] for k in keys if norm(k) in a and a[norm(k)] is not None),None)
    if norm(v('market','market_name')) not in set(map(norm,aliases)):return
    if v('state') and norm(v('state'))!=norm(state):return
    try:
        date=day(v('arrival_date','date','price_date'))
        low,modal,high=map(float,[v('min_price','min'),v('modal_price','modal'),v('max_price','max')])
        if not 0<low<=modal<=high<1e7 or date>dt.date.today().isoformat():return
        commodity,variety,grade=[str(v(x) or '').strip() for x in ('commodity','variety','grade')]
        if not all([commodity,variety,grade]):return
        return dict(state=state,market=label,source_market=v('market','market_name'),commodity=commodity,variety=variety,grade=grade,date=date,min=low,modal=modal,max=high,source=source)
    except (TypeError,ValueError):return
def fetch(m,key):
    state,district,label,aliases=m
    records=[]
    if key:
        try:
            for offset in (0,500,1000):
                d=get('https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070',{'api-key':key,'format':'json','limit':500,'offset':offset,'filters[state]':state,'filters[district]':district})
                rr=d.get('records',[])
                records.extend(x for r in rr if (x:=parse(r,m,'AGMARKNET / data.gov.in')))
                if len(rr)<500:break
        except Exception:pass
    if not records:
        # Secondary source, published daily observations only. No invented dates.
        try:
            d=get('https://api.dharun.dev/v1/mandi',{'state':state,'market':aliases[0],'limit':1000})
            rr=d.get('data',[])
            if isinstance(rr,dict):rr=rr.get('records',rr.get('rows',[]))
            if isinstance(rr,list):records.extend(x for r in rr if isinstance(r,dict) and (x:=parse(r,m,'AGMARKNET / India API mirror')))
        except Exception:pass
    return label,records
def k(r):return tuple(r[x] for x in ('state','market','commodity','variety','grade','date'))
def main():
    old={}
    try:old=json.loads(P.read_text())
    except Exception:pass
    try:
        remote=get(os.environ['PREVIOUS_DATA_URL'])
        if isinstance(remote.get('history'),list):old=remote
    except Exception:pass
    key=os.environ.get('MANDI_API_KEY','').strip()
    updates={}; coverage={}
    with cf.ThreadPoolExecutor(max_workers=4) as pool:
        for label,rows in pool.map(lambda m:fetch(m,key),MARKETS):
            coverage[label]={'records':len(rows),'status':'ok' if rows else 'unavailable'}
            if rows:updates[label]=rows
    now=dt.datetime.now(dt.timezone.utc);cutoff=(now.date()-dt.timedelta(days=365)).isoformat()
    hist={}
    for r in old.get('history',[])+old.get('rows',[])+[r for rows in updates.values() for r in rows]:
        try:
            if r['date']>=cutoff:hist[k(r)]=r
        except (KeyError,TypeError):pass
    latest={}
    for r in sorted(hist.values(),key=lambda r:r['date']):latest[k(r)[:-1]]=r
    P.write_text(json.dumps({'checked':now.isoformat(),'status':'ok' if updates else 'unavailable','rows':list(latest.values()),'history':list(hist.values()),'coverage':coverage,'source':'AGMARKNET; each row identifies retrieval source','unit':'INR/quintal'},ensure_ascii=False,separators=(',',':'))+'\n')
    print('Markets updated:',len(updates),'dated observations:',len(hist))
if __name__=='__main__':main()
