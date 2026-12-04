import json,sys
d=json.load(open('data.json'))
pre=sys.argv[1]; src=sys.argv[2] if len(sys.argv)>2 else None
for q in d['questions']:
  if q['unit'].split('-')[0]==pre and (src is None or q['src']==src):
    if q['type']=='text': print(q['id'],'|',q['q'],'| TEXT',q['accept']);continue
    print(q['id'],'|',q['q'],'|',' ; '.join(('*' if i in q['ans'] else '')+o for i,o in enumerate(q['opts'])))
