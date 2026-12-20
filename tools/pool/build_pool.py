# 各論1〜4：小テストの出題プール（CSV）から問題データを作る。
# 解説は ①以前の過去問（tools/k1〜k4.py）で同じ問題・同じ正解のもの ②同じ文の選択肢 ③pool/d1, d23, d4 の選択肢ごとの説明 の順で付ける。
import csv,re,os,sys,unicodedata,collections
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);sys.path.insert(0,os.path.dirname(HERE))
import d1,d23,d4
D={};[D.update(m.D) for m in (d1,d23,d4)]
Q=d4.Q
N=lambda s:re.sub(r'[\s。．.、,，「」]','',unicodedata.normalize('NFKC',s))
def build(old,START):
  # old: 以前の各論の問題（解説つき）
  byq=collections.defaultdict(list);optwhy=collections.defaultdict(list)
  for q in old:
    if q['type']!='choice':continue
    byq[(q['unit'],N(q['q']))].append(q)
    for o,w in zip(q['opts'],q['why']):optwhy[(q['unit'],N(o))].append(w)
  qs=[];seen=set();skipped=[];nowhy=[]
  for s in '1234':
    cnt=collections.Counter()
    for r in csv.DictReader(open(os.path.join(HERE,f'kakuron{s}.csv'),encoding='utf-8-sig')):
      u=f"各{s}-{r['問題番号']}";o=[r['選択肢'+x] for x in 'abcdefg' if r['選択肢'+x]]
      note=r['備考'].strip().replace('｜','\n');m=re.search(r'p\.(\d+)',note);page=int(m.group(1)) if m else START[u[1:]]+1
      key=(u,N(r['問題文']),tuple(sorted(map(N,o))),r['正解の記号'])
      if key in seen:skipped.append(('重複',u,r['問題文']));continue
      seen.add(key);cnt[u]+=1;qid=f"{u}#{cnt[u]}"
      if r['形式']=='短答式':
        a=r['LMS表示の正解'].strip()
        qs.append(dict(id=qid,src='past',unit=u,q=r['問題文'],type='text',accept=[a],shown=a,exp='',note=note,page=page));continue
      if all(len(x)==1 and x in 'abcdefg' for x in o):skipped.append(('図が必要',u,r['問題文']));continue
      ans=['abcdefg'.index(c) for c in re.findall(r'[a-g]',r['正解の記号'])]
      anset={N(o[i]) for i in ans}
      same=[q for q in byq.get((u,N(r['問題文'])),[]) if {N(q['opts'][i]) for i in q['ans']}==anset]
      exp=same[0]['exp'] if same else ''
      why=[]
      for x in o:
        w=None
        for q in same:
          if x in q['opts']:w=q['why'][q['opts'].index(x)];break
        if w is None:w=Q.get((u,r['問題文']),{}).get(x)
        if w is None:w=D.get(u,{}).get(x)
        if w is None and len(N(x))>=8 and optwhy.get((u,N(x))):
          c=optwhy[(u,N(x))][0]
          if 'は' in x or not re.search(r'正しい|誤り|正解',c):w=c
        if w is None:  # 同じ問題文の以前の解説（正解が違う版）で、正誤を言っていないもの
          for q in byq.get((u,N(r['問題文'])),[]):
            if x in q['opts']:
              c=q['why'][q['opts'].index(x)]
              if not re.search(r'正しい|誤り|正解',c):w=c;break
        if w is None:nowhy.append((u,x))
        why.append(w or '')
      qs.append(dict(id=qid,src='past',unit=u,q=r['問題文'],type='choice',opts=o,ans=ans,exp=exp,note=note,why=why,page=page))
  return qs,dict(total=len(qs),skipped=skipped,nowhy=nowhy)
