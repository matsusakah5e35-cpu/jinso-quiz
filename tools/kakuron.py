# 各論1〜4（第2回小テスト）の問題データを作る。build.py から呼ばれる。
import re
import k1,k2,k3,k4
UNITS={
"1":["骨総論","骨組織の発生","体幹の骨の発生","体肢の骨の発生","四肢発生の分子機構1（肢芽の由来・前肢と後肢）","四肢発生の分子機構2（肢芽の形成とFGF）","四肢発生の分子機構3（四肢の軸形成）","四肢の先天異常の研究例","頭蓋骨の発生","関節総論"],
"2":["筋総論","骨格筋組織とその発生","骨格筋について（形と付属構造）","心筋","平滑筋"],
"3":["胸部（縦隔）","呼吸器系1","呼吸器系2（肺の発生と成熟）","体腔・膜系","横隔膜"],
"4":["循環総論1（動脈と静脈）","循環総論2（門脈・吻合）","脈管の発生","動脈系の発生","静脈系の発生","リンパ系","心臓総論（心臓ループの形成）","心房の発生","心臓の中隔","大血管・弁・冠状血管・刺激伝導系","胎児循環と生後循環","先天性心疾患"]}
# 各講義の表紙のページ（PDFのページ番号）。1-9,1-10 は 1-4 の後、1-5〜1-8 はその後にある。
START={"1-1":1,"1-2":20,"1-3":35,"1-4":52,"1-9":73,"1-10":90,"1-5":118,"1-6":131,"1-7":155,"1-8":169,
"2-1":175,"2-2":182,"2-3":204,"2-4":228,"2-5":233,"3-1":241,"3-2":249,"3-3":267,"3-4":281,"3-5":295,
"4-1":302,"4-2":324,"4-3":336,"4-4":346,"4-5":370,"4-6":387,"4-7":400,"4-8":430,"4-9":442,"4-10":460,"4-11":486,"4-12":497}
LAST=521
import os
TXT=os.path.join(os.path.dirname(__file__),'kakuron_pages.txt')  # pdftotext の出力（\fでページ区切り）。なければ表紙ページを使う
PAGES=[re.sub(r'\s+','',p) for p in open(TXT).read().split('\f')] if os.path.exists(TXT) else None
def rng(u):
  s=START[u];nxt=sorted(v for v in START.values() if v>s);e=(nxt[0]-1) if nxt else LAST
  return s,e
import json
CACHE=os.path.join(os.path.dirname(__file__),'kakuron_pagecache.json')  # スライド本文がない環境でも同じページになるよう結果を保存
_cache=json.load(open(CACHE)) if os.path.exists(CACHE) else {}
NOTFOUND=[]
def find_page(u,kw):
  key=u+'|'+(kw or '')
  if PAGES is None:return _cache.get(key,START[u]+1)
  s,e=rng(u);p=None
  if kw:
    k=re.sub(r'\s+','',kw)
    for i in range(s+1,e+1):
      if k in PAGES[i-1]:p=i;break
  if p is None:NOTFOUND.append(key);p=s+1
  _cache[key]=p;json.dump(_cache,open(CACHE,'w'),ensure_ascii=False,indent=0,sort_keys=True)
  return p
def build(raw):
  EXP={};FIX={};SKIP=set();NEW=[]
  for m in (k1,k2,k3,k4):
    EXP.update(m.EXP);FIX.update(m.FIX);SKIP.update(getattr(m,'SKIP',[]));NEW+= [(m.__name__,)+t for t in m.NEW]
  qs=[];skipped=[];seen=set();bad=[];notfound=[]
  for sh in ['各論1','各論2','各論3','各論4']:
    for r in raw[sh]:
      lab=str(r['label']);m=re.match(r'各(\d)-0?(\d+)(H|Y|M|画像)(\d+)$',lab)
      if not m or m.group(3)=='画像' or lab in SKIP:skipped.append(lab);continue
      if lab in seen or len(r['opts'])==1 and r['opts'][0]!='1 - テキスト入力':skipped.append(lab+'(重複/不備)');continue
      unit=f"{m.group(1)}-{m.group(2)}";uid='各'+unit;page=START[unit]+1
      if r['opts']==['1 - テキスト入力']:
        a=re.sub(r'^\(1\)\s*','',r['ans'][0]).split(' or ')
        seen.add(lab);qs.append(dict(id=lab,src='past',unit=uid,q=r['q'],type='text',accept=[x.strip() for x in a],shown=a[0].strip(),exp='',page=page));continue
      opts=[];num={}
      for o in r['opts']:
        mm=re.match(r'(\d+)\.\s*(.*)',o);num[mm.group(1)]=len(opts);opts.append(mm.group(2).strip())
      ans=[]
      for a in r['ans']:
        mm=re.match(r'(\d+)\.\s*(.*)',a)
        if mm and mm.group(1) in num:ans.append(num[mm.group(1)])
      ans=sorted(set(ans));fx=FIX.get(lab)
      if fx:
        opts=fx.get('opts',opts);ans=fx['ans']
      if not ans or any('解なし' in x for x in r['ans']):skipped.append(lab);continue
      e=EXP.get(lab)
      if not e:notfound.append(lab);continue
      if len(e[1])!=len(opts):bad.append((lab,len(e[1]),len(opts)));continue
      seen.add(lab)
      qs.append(dict(id=lab,src='past',unit=uid,q=r['q'],type='choice',opts=opts,ans=ans,exp=e[0] or '',why=e[1],page=page))
  # テキスト入力の解説
  TEXT_EXP={"各1-2M2":"軟骨内骨化：結合組織からいったん硝子軟骨の原型（軟骨原器）ができ、それが骨に置き換わる。大部分の骨でみられる。膜内骨化は頭蓋骨の大部分と鎖骨。",
            "各1-3M2":"哺乳類の頸椎は7個（キリンもヒトも7個）。頸神経は8対。",
            "各4-02Y2":"門脈＝毛細血管から静脈になり、再び毛細血管になる静脈。肝臓の門脈のほか下垂体門脈もある。"}
  for q in qs:
    if q['type']=='text':q['exp']=TEXT_EXP.get(q['id'],'')
  cnt={}
  for mod,unit,q,opts,ans,exp,kw,why in NEW:
    if len(why)!=len(opts) or not all(1<=a<=len(opts) for a in ans):bad.append(('NEW',unit,q[:20]));continue
    cnt[unit]=cnt.get(unit,0)+1
    qs.append(dict(id=f"新各{unit}-{cnt[unit]}",src='new',unit='各'+unit,q=q,type='choice',opts=opts,ans=[a-1 for a in ans],exp=exp,why=why,page=find_page(unit,kw)))
  missing_exp=[q['id'] for q in qs if q['type']=='text' and not q['exp']]
  sections=[dict(id=f"各論{s}",units=[dict(id=f"各{s}-{i+1}",name=n) for i,n in enumerate(names)]) for s,names in UNITS.items()]
  info=dict(pagekw_notfound=NOTFOUND,total=len(qs),past=sum(q['src']=='past' for q in qs),new=sum(q['src']=='new' for q in qs),skipped=skipped,bad=bad,noexp=notfound+missing_exp)
  return qs,sections,info
