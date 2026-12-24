from compare import *
import unittest, http.client
class ReceiverTest(unittest.TestCase):
    def test_receiver(self):
        data=fixture(2)
        with TemporaryDirectory() as temp, HTTPServer(('127.0.0.1',0),Receiver) as server:
            server.ledger=dict(grant='current',expected=digest(data),hits=[],file=Path(temp)/'test.tar')
            threading.Thread(target=server.serve_forever,daemon=True).start()
            self.addCleanup(server.shutdown)
            def post(payload,grant):
                conn=http.client.HTTPConnection(*server.server_address,timeout=3)
                conn.request('POST','/stage',base64.b64encode(payload),{'X-Test-Grant':grant})
                code=conn.getresponse().status
                conn.close()
                return code
            self.assertEqual(post(data,'current'),403)
            server.server_port=38473
            self.assertEqual(post(data,'previous'),403)
            self.assertEqual(post(data,'none'),403)
            self.assertEqual(post(data[:-1]+bytes([data[-1]^1]),'current'),422)
            self.assertFalse(server.ledger['file'].exists())
            self.assertEqual(post(data,'current'),201)
            self.assertEqual(post(data,'current'),409)
            self.assertEqual(server.ledger['file'].read_bytes(),data)
            server.shutdown()
if __name__=='__main__':unittest.main()
