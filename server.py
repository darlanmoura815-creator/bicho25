"""Bicho25: sincronização de registros publicados e armazenamento persistente."""
import os, re, json
from datetime import datetime, timezone, date
from pathlib import Path
from urllib.request import Request, urlopen
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parent
DATA=Path(os.environ.get('DATA_DIR',str(ROOT/'docs'/'data')))
DATA.mkdir(parents=True,exist_ok=True)
CACHE=DATA/'results.json'
RIO='https://www.eojogodobicho.com/deu-no-poste.html'
YESTERDAY='https://www.eojogodobicho.com/resultado-jogo-bicho-ontem.html'
FED='https://servicebus2.caixa.gov.br/portaldeloterias/api/federal'
HOURS={'PPT':'09:20','PTM':'11:20','PT':'14:20','PTV':'16:00','PTN':'18:20','CORUJA':'21:20','FEDERAL':'Variável'}

def fetch(url):
    req=Request(url,headers={'User-Agent':'Bicho25-Observatorio/1.0','Accept':'application/json,text/html;q=0.9'})
    with urlopen(req,timeout=25) as res:
        return res.read(12_000_000).decode('utf-8-sig')

def iso_date(text):
    m=re.search(r'\b(\d{2})/(\d{2})/(\d{4})\b',text)
    if not m:return None
    try:return date(int(m[3]),int(m[2]),int(m[1])).isoformat()
    except ValueError:return None

def row(d,mode,p,n):
    if not d or mode not in HOURS or p not in range(1,6) or not re.fullmatch(r'\d{4,6}',n):return None
    try:day=date.fromisoformat(d)
    except ValueError:return None
    hour='19:30' if mode=='PTN' and day.weekday()==5 else HOURS[mode]
    return [d,hour,mode,p,n[-4:]]

def parse_rio(html):
    soup=BeautifulSoup(html,'html.parser');out=[]
    for head in soup.find_all(['h3','h4']):
        label=head.get_text(' ',strip=True).upper()
        if 'RESULTADO' not in label or 'OUTROS ESTADOS' in label:continue
        m=re.search(r'\b(PPT|PTM|PTV|PTN|PT|CORUJINHA|CORUJA|COR)\b',label)
        if not m:continue
        mode='CORUJA' if m[1].startswith('COR') else m[1]
        d=iso_date(label);prev=head.find_previous_sibling('p')
        if not d and prev and re.search(r'\b'+re.escape(m[1])+r'\b',prev.get_text(' ',strip=True),re.I):
            d=iso_date(prev.get_text(' ',strip=True))
        table=None
        for sib in head.next_siblings:
            tag=getattr(sib,'name',None)
            if tag in ('h2','h3','h4'):break
            if tag=='p' and not d:d=iso_date(sib.get_text(' ',strip=True))
            if tag=='table':table=sib;break
            if tag=='div':
                if not d:d=iso_date(sib.get_text(' ',strip=True))
                table=sib.find('table')
                if table:break
        if not (table and d):continue
        block={}
        for tr in table.find_all('tr'):
            c=tr.find_all('td')
            if len(c)<2:continue
            p=re.match(r'^([1-5])(?:º|°|\b)',c[0].get_text(' ',strip=True))
            n=c[1].get_text(' ',strip=True)
            if p and re.fullmatch(r'\d{4}',n):
                r=row(d,mode,int(p[1]),n)
                if r:block[r[3]]=r
        if set(block)==set(range(1,6)):out.extend(block.values())
    return out

def parse_federal(obj):
    d=iso_date(str(obj.get('dataApuracao','')))
    nums=obj.get('listaDezenas') or obj.get('dezenasSorteadasOrdemSorteio')
    if not d or not isinstance(nums,list) or len(nums)!=5:return []
    result=[row(d,'FEDERAL',i,str(n).zfill(5)) for i,n in enumerate(nums,1)]
    return result if all(result) else []

def refresh():
    try:state=json.loads(CACHE.read_text(encoding='utf-8'))
    except FileNotFoundError:state={'rows':[]}
    if not isinstance(state.get('rows'),list):raise ValueError('Base persistente inválida')
    new=[];notes=[]
    if os.getenv('RIO_AUTORIZADO')=='1':
        for url in (YESTERDAY,RIO):
            try:
                rs=parse_rio(fetch(url));new.extend(rs)
                notes.append('RJ: '+str(len(rs))+' posições reconhecidas' if rs else 'RJ: sem bloco completo reconhecido')
            except Exception as e:notes.append('RJ: falha de consulta ('+type(e).__name__+')')
    else:notes.append('RJ: coleta não habilitada (RIO_AUTORIZADO)')
    try:
        rs=parse_federal(json.loads(fetch(FED)));new.extend(rs)
        notes.append('Federal: '+str(len(rs))+' posições reconhecidas' if rs else 'Federal: formato não reconhecido')
    except Exception as e:notes.append('Federal: falha de consulta ('+type(e).__name__+')')
    merged={(r[0],r[2],r[3]):r for r in state['rows'] if isinstance(r,list) and len(r)==5}
    merged.update({(r[0],r[2],r[3]):r for r in new})
    next_state={'rows':sorted(merged.values(),key=lambda r:(r[0],r[2],r[3])),
                'checked_at':datetime.now(timezone.utc).isoformat(),'status':' · '.join(notes)}
    temp=CACHE.with_suffix('.tmp')
    temp.write_text(json.dumps(next_state,ensure_ascii=False),encoding='utf-8')
    temp.replace(CACHE)
    print(next_state['status'],flush=True)

if __name__=='__main__':
    refresh()
