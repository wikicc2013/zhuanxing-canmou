"""Minimal evidence client; Python standard library only."""
import json, os, sys
from urllib.request import Request, urlopen
from urllib.error import HTTPError

def call(tool, arguments):
 base=os.environ.get('CASEAGENT_URL','https://caseagent.cn').rstrip('/')
 req=Request(base+'/api/caseagent/v1/call',data=json.dumps({'tool':tool,'arguments':arguments}).encode(),headers={'Content-Type':'application/json','Authorization':'Bearer '+os.environ['CASEAGENT_TOKEN']})
 try:
  with urlopen(req,timeout=60) as response:return json.load(response)
 except HTTPError as error:
  raise RuntimeError(error.read().decode('utf-8')) from None

if __name__=='__main__':
 print(json.dumps(call('search_projects',{'query':' '.join(sys.argv[1:]),'limit':3}),ensure_ascii=False,indent=2))
