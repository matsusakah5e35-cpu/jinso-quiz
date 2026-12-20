import json,re
import sys; sys.path.insert(0,'tools')
from new_souron import NEW
raw=json.load(open('tools/raw.json'))
UNITS={
"1":["解剖学の成立ち","方向・位置の用語","発生生物学とは（相同・相似）","発生生物学の歴史1（前成説・後成説・反復説）","発生生物学の歴史2（発生砂時計）","発生の概念","発生の調節機構"],
"2":["成熟分裂と染色体","生殖子形成","卵巣周期と排卵","受精","着床","原腸形成","三胚葉の運命","外胚葉由来1（神経管・神経堤）","外胚葉由来2（プラコード）","中胚葉由来","内胚葉由来","脊椎動物の基本体制"],
"3":["第2か月中の外形","栄養膜の発達","胎盤","羊膜と臍帯","胎児期"],
"4":["双胎","先天異常","染色体異常","出生前診断"]}
PAGES={"1-1":1,"1-2":18,"1-3":40,"1-4":59,"1-5":78,"1-6":89,"1-7":101,"2-1":127,"2-2":143,"2-3":162,"2-4":192,"2-5":207,"2-6":223,"2-7":243,"2-8":249,"2-9":267,"2-10":289,"2-11":317,"2-12":330,"3-1":350,"3-2":360,"3-3":378,"3-4":393,"3-5":408,"4-1":422,"4-2":436,"4-3":460,"4-4":482}
def fixnum(s):
  try:
    v=float(s)
    if 0<v<1: return f"{round(v*100)}%"
  except: pass
  return s
qs=[];skipped=[]
for sh in ['総論1','総論2','総論3','総論4']:
  for r in raw[sh]:
    lab=str(r['label']); m=re.match(r'総(\d)_(\d+)(H|Y|M|画像)(\d+)$',lab)
    if not m or m.group(3)=='画像': skipped.append(lab);continue
    unit=f"{m.group(1)}-{m.group(2)}"
    if r['opts']==['1 - テキスト入力']:
      a=re.sub(r'^\(1\)\s*','',r['ans'][0]).split(' or ')
      qs.append(dict(id=lab,src='past',unit=unit,q=r['q'],type='text',accept=[x.strip() for x in a],shown=a[0].strip(),exp='',page=PAGES[unit]));continue
    opts=[];num={}
    for o in r['opts']:
      mm=re.match(r'(\d+)\.\s*(.*)',o); n,t=mm.group(1),fixnum(mm.group(2)); num[n]=len(opts); opts.append(t)
    ans=[]
    for a in r['ans']:
      mm=re.match(r'(\d+)\.\s*(.*)',a)
      if mm and mm.group(1) in num: ans.append(num[mm.group(1)])
    ans=sorted(set(ans))
    if not ans or any('解なし' in x for x in r['ans']): skipped.append(lab);continue
    qs.append(dict(id=lab,src='past',unit=unit,q=r['q'],type='choice',opts=opts,ans=ans,exp='',page=PAGES[unit]))
cnt={}
for unit,q,opts,ans,exp,page in NEW:
  cnt[unit]=cnt.get(unit,0)+1
  qs.append(dict(id=f"新{unit}-{cnt[unit]}",src='new',unit=unit,q=q,type='choice',opts=opts,ans=[a-1 for a in ans],exp=exp,page=page))
sections=[]
for s,names in UNITS.items():
  sections.append(dict(id=f"総論{s}",units=[dict(id=f"{s}-{i+1}",name=n) for i,n in enumerate(names)]))
out=dict(tests=[dict(id="t1",name="第1回 小テスト",date="2026-12-07",pdf="2025-人体構造総論-1～4.pdf",sections=sections)],questions=qs)
json.dump(out,open('data.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(qs),sum(q['src']=='past' for q in qs),'skipped',skipped)
import os;print(os.path.getsize('data.json'))
# ---- 解説の統合 ----
import importlib
EXP={}
for m in ['expl_s1','expl_s2p','expl_s2n','expl_s34']:
  EXP.update(importlib.import_module(m).EXP)
miss=[];bad=[]
for q in qs:
  e=EXP.get(q['id'])
  if not e: miss.append(q['id']);continue
  if e[0]: q['exp']=e[0]
  if q['type']=='choice':
    if len(e[1])!=len(q['opts']): bad.append((q['id'],len(e[1]),len(q['opts'])));continue
    q['why']=e[1]
# ---- 各論1〜4（第2回） ----
import kakuron
kq,ksec,kinfo=kakuron.build(raw)   # 以前の各論（エクセル過去問＋新規）。いまは解説の流用元としてだけ使う
sys.path.insert(0,'tools/pool')
import build_pool
pq,pinfo=build_pool.build(kq,kakuron.START)   # 小テストの出題プール（CSV）全問
qs.extend(pq)
kinfo=dict(pool=pinfo['total'],skipped=pinfo['skipped'],nowhy=pinfo['nowhy'])
out['tests'].append(dict(id="t2",name="第2回 小テスト",date=None,pdf="人体構造各論1～4原田先生追加後.pdf",sections=ksec))
print('各論',kinfo)
json.dump(out,open('data.json','w'),ensure_ascii=False,separators=(',',':'))
print('missing',miss);print('bad',bad);print(os.path.getsize('data.json'))
