import io,json,sqlite3,tempfile
from pathlib import Path
import unittest
from unittest.mock import patch
from demo_playback import serve_playback,VIDEO
from limited_live import make_wsgi,END

ORIGIN="https://playback-proof.pythonanywhere.com"
HOST="playback-proof.pythonanywhere.com"
def request(app,path,method="GET",headers=None):
    env={"PATH_INFO":path,"QUERY_STRING":"","REQUEST_METHOD":method,"HTTP_HOST":HOST,"CONTENT_LENGTH":"0","wsgi.input":io.BytesIO()}
    env.update(headers or {})
    result=[]
    body=b"".join(app(env,lambda status,h:result.extend([int(status.split()[0]),dict(h)])))
    return result[0],result[1],body
class DemoPlayback(unittest.TestCase):
    def test_fixed_single_range_and_head(self):
        with tempfile.TemporaryDirectory() as folder:
            file=Path(folder)/"fixture.mp4";file.write_bytes(bytes(range(100)))
            app=lambda e,start:serve_playback(e,start,ORIGIN,file)
            for value,expected,range_header in (("bytes=0-0",b"\x00","bytes 0-0/100"),("bytes=3-5",bytes(range(3,6)),"bytes 3-5/100"),("bytes=95-",bytes(range(95,100)),"bytes 95-99/100"),("bytes=-4",bytes(range(96,100)),"bytes 96-99/100"),("bytes=95-200",bytes(range(95,100)),"bytes 95-99/100")):
                code,h,body=request(app,"/demo/video.mp4",headers={"HTTP_RANGE":value})
                self.assertEqual((code,body,h["Content-Range"],h["Content-Length"],h["Content-Type"]),(206,expected,range_header,str(len(expected)),"video/mp4"))
                self.assertEqual(h["Accept-Ranges"],"bytes")
            for value in ("bytes=100-","bytes=5-3","bytes=-0","bytes=0-2,5-7","bytes=999999999999999999999999-","items=0-1","bytes=-"):
                code,h,body=request(app,"/demo/video.mp4",headers={"HTTP_RANGE":value})
                self.assertEqual((code,h["Content-Range"],body),(416,"bytes */100",b""))
            code,h,body=request(app,"/demo/video.mp4","HEAD",{"HTTP_RANGE":"bytes=1-2"})
            self.assertEqual((code,h["Content-Length"],body),(200,"100",b""))
            code,h,body=request(app,"/demo/video.mp4")
            self.assertEqual((code,h["Content-Length"],body),(200,"100",file.read_bytes()))
            self.assertNotIn("attachment",h["Content-Disposition"])
    def test_wsigi_path_does_not_touch_session_or_provider_before_after_cutoff(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);key=root/"synthetic-key";key.write_text("not-a-real-key");key.chmod(0o600)
            quota=root/"quota.sqlite"
            for clock in (END-1,END+1):
                app=make_wsgi(ORIGIN,quota,key,root/f"sessions-{clock}",clock=lambda:clock)
                with patch("limited_live.read_key",side_effect=AssertionError("must not inspect key")):
                    code,h,body=request(app,"/demo")
                    self.assertEqual(code,200);self.assertNotIn("Set-Cookie",h)
                    self.assertIn(b'<video id="demo-video" controls playsinline',body)
                    self.assertIn(b'src="/demo/video.mp4"',body);self.assertNotIn(b"app.js",body)
                    code,h,body=request(app,"/demo/video.mp4",headers={"HTTP_RANGE":"bytes=0-11"})
                    self.assertEqual((code,h["Content-Type"],body),(206,"video/mp4",VIDEO.read_bytes()[:12]))
                    self.assertNotIn("Set-Cookie",h)
                    self.assertEqual(request(app,"/demo","POST")[0],405)
                    self.assertEqual(request(app,"/demo/video.mp4",headers={"HTTP_HOST":"other.example"})[0],403)
                    self.assertEqual(request(app,"/demo/video.mp4",headers={"HTTP_ORIGIN":"https://other.example"})[0],403)
                self.assertEqual(request(app,"/demo/secret")[0],404)
                with sqlite3.connect(quota) as c:self.assertEqual(c.execute("SELECT count(*) FROM reservations").fetchone()[0],0)
