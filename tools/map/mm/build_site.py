import json,sys,os
D=os.path.dirname(os.path.abspath(__file__))
mkv=sys.argv[1] if len(sys.argv)>1 else 'v71'
h=open(D+'/head2.html').read(); b=open(D+'/body2.html').read()
tree=open(D+'/tree.json').read()
cases=json.dumps(json.load(open(D+'/cases.json')),ensure_ascii=False).replace('<','\\u003c')
open(D+'/site/index.html','w').write(h+b.replace('__TREE__',tree).replace('__CASES__',cases).replace('__MKV__',mkv))
print('site ok',mkv)
