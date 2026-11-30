import json,sys
spec=json.load(open(sys.argv[1]))
tpl=open('engine.html').read()
open(sys.argv[2],'w').write(tpl.replace('__THEME__',spec.get('theme','')).replace('__TAG__',spec['tag']).replace('__BODY__',spec['body']))
