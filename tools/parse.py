import openpyxl,json,re,sys
wb=openpyxl.load_workbook(sys.argv[1])
out={}
for ws in wb.worksheets[1:]:
  qs=[]
  for r in ws.iter_rows(values_only=True):
    if not r[1]: continue
    label=r[0]; q=str(r[1]).strip()
    opts=[];ans=[]
    for c in r[2:]:
      if c is None: continue
      s=str(c)
      if s.startswith('\xa0'): opts.append(s.replace('\xa0',' ').strip())
      elif s.strip(): ans.append(s.replace('\xa0',' ').strip())
    qs.append(dict(label=label,q=q,opts=opts,ans=ans))
  out[ws.title]=qs
json.dump(out,open('raw.json','w'),ensure_ascii=False,indent=0)
for k,v in out.items(): print(k,len(v))
