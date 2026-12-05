import io, json, tempfile, unittest
from pathlib import Path
import install

class InstallTests(unittest.TestCase):
 def test_preview_does_not_write(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"mcp.json";install.configure(p);self.assertFalse(p.exists())
 def test_merge_backup_idempotent_no_secret(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"mcp.json";old='{"extra":1,"mcpServers":{"existing":{"url":"https://example.com"}}}'
   p.write_text(old);install.configure(p,True);data=json.loads(p.read_text())
   self.assertEqual(data['extra'],1);self.assertIn('existing',data['mcpServers'])
   self.assertEqual(list(Path(d).glob('*.backup-*'))[0].read_text(),old)
   self.assertEqual(data['mcpServers']['caseagent'],install.ENTRY)
   install.configure(p,True);self.assertEqual(len(list(Path(d).glob('*.backup-*'))),1)
 def test_conflict_preserved(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'mcp.json';p.write_text('{"mcpServers":{"caseagent":{"url":"other"}}}')
   old=p.read_bytes()
   with self.assertRaises(ValueError):install.configure(p,True)
   self.assertEqual(p.read_bytes(),old)
 def test_invalid_config_preserved(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'mcp.json';p.write_text('[]')
   with self.assertRaises(ValueError):install.configure(p,True)
   self.assertEqual(p.read_text(),'[]')
 def test_probe_only_discovers(self):
  class Opener:
   def __init__(self):self.methods=[]
   def open(self,req,timeout):
    self.assert_endpoint=req.full_url
    body=json.loads(req.data);self.methods.append(body['method'])
    if body['method']=='notifications/initialized':return io.BytesIO(b'')
    result={'protocolVersion':'2025-06-18'} if body['method']=='initialize' else {'tools':[{'name':'search_projects'},{'name':'detail_projects'}]}
    return io.BytesIO(json.dumps({'id':body['id'],'result':result}).encode())
  opener=Opener();result=install.check('fake-test-token',opener)
  self.assertEqual(opener.methods,['initialize','notifications/initialized','tools/list'])
  self.assertEqual(result['caseQueriesExecuted'],0)
  self.assertEqual(opener.assert_endpoint,install.ENDPOINT)
 def test_redirect_refused(self):
  self.assertIsNone(install.NoRedirect().redirect_request(None,None,302,'',{},'https://other.example'))
if __name__=='__main__':unittest.main()
