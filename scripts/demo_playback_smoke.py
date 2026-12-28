"""Real Chromium playback through the production WSGI route (no provider)."""
import hashlib,sqlite3,tempfile,threading,time
from pathlib import Path
from urllib.parse import urlsplit
from unittest.mock import patch
from wsgiref.simple_server import make_server,WSGIRequestHandler
from playwright.sync_api import sync_playwright,expect
from demo_playback import VIDEO
from limited_live import make_wsgi,END
ORIGIN="https://playback-proof.pythonanywhere.com"
HOST=ORIGIN.removeprefix("https://")
def until(check,seconds,debug):
    end=time.monotonic()+seconds
    while time.monotonic()<end:
        if check():return
        time.sleep(.1)
    raise AssertionError('Video did not reach required state: '+str(debug()))
class Quiet(WSGIRequestHandler):
    def log_message(self,*args):pass
with tempfile.TemporaryDirectory() as folder:
    root=Path(folder);quota=root/"quota.sqlite"
    app=make_wsgi(ORIGIN,quota,root/"missing-key",root/"sessions",clock=lambda:END+1)
    seen=[]
    def local_wsgi(env,start):
        # Production handler is unchanged; translate only the test transport's host.
        env["HTTP_HOST"]=HOST
        if env.get("HTTP_ORIGIN")==local:env["HTTP_ORIGIN"]=ORIGIN
        def result(status,headers):
            seen.append((env["PATH_INFO"],env.get("HTTP_RANGE"),int(status.split()[0])))
            return start(status,headers)
        return app(env,result)
    with make_server("127.0.0.1",0,local_wsgi,handler_class=Quiet) as server:
        local=f"http://127.0.0.1:{server.server_port}"
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        deny=AssertionError("provider calls forbidden in playback smoke")
        try:
            with patch("sarvam.plan",side_effect=deny) as plan,patch("sarvam.critique",side_effect=deny) as prism,patch("voice.transcribe",side_effect=deny) as stt,patch("voice.speak",side_effect=deny) as tts,patch("voice.transliterate",side_effect=deny) as translit,patch("result_translation.translate",side_effect=deny) as translate,patch("research.lookup",side_effect=deny) as lookup:
                with sync_playwright() as pw:
                    browser=pw.chromium.launch(channel="chrome",headless=True)
                    page=browser.new_page(viewport={"width":390,"height":844})
                    external=[];errors=[]
                    def route(r):
                        if not r.request.url.startswith(local+"/"):
                            external.append(r.request.url);r.abort()
                        else:r.continue_()
                    page.route("**/*",route)
                    page.on("pageerror",lambda e:errors.append(str(e)))
                    response=page.goto(local+"/demo")
                    assert response.status==200 and "set-cookie" not in response.headers
                    video=page.locator("#demo-video");expect(video).to_be_visible()
                    debug=lambda:{"media":video.evaluate("v=>({ready:v.readyState,network:v.networkState,error:v.error?{code:v.error.code,message:v.error.message}:null,mp4:v.canPlayType(\"video/mp4\"),h264:v.canPlayType(\"video/mp4; codecs=avc1.42E01E\"),duration:String(v.duration),paused:v.paused,time:v.currentTime})"),"requests":seen}
                    until(lambda:video.evaluate("v=>v.readyState>=1"),30,debug)
                    # A genuine user click on the native control; play() is only
                    # the test's fallback for headless control-hit variability.
                    video.click()
                    if video.evaluate("v=>v.paused"):video.evaluate("v=>v.play()")
                    until(lambda:video.evaluate("v=>!v.paused && v.currentTime>.5"),15,debug)
                    duration=video.evaluate("v=>v.duration")
                    assert duration>3 and video.evaluate("v=>!v.muted")
                    audio_decoded=video.evaluate("v=>v.webkitAudioDecodedByteCount||0")
                    target=duration*.65
                    video.evaluate("(v,t)=>{v.currentTime=t}",target)
                    until(lambda:video.evaluate("(v,t)=>!v.seeking && v.currentTime>=t",target),15,debug)
                    assert page.locator("html").evaluate("el=>el.scrollWidth<=window.innerWidth+1")
                    assert not errors,errors
                    assert not external,external
                    # Explicit range via browser HTTP client, in addition to native playback.
                    byte=page.request.get(local+"/demo/video.mp4",headers={"Range":"bytes=0-15"})
                    assert byte.status==206 and byte.body()==VIDEO.read_bytes()[:16]
                    assert byte.headers["content-range"]==f"bytes 0-15/{VIDEO.stat().st_size}"
                    assert not page.context.cookies()
                    browser.close()
                for provider in (plan,prism,stt,tts,translit,translate,lookup):provider.assert_not_called()
            assert any(path=="/demo/video.mp4" and status==206 for path,_,status in seen)
            with sqlite3.connect(quota) as c:assert c.execute("SELECT count(*) FROM reservations").fetchone()[0]==0
            print("PLAYBACK_PASS",f"duration={duration:.2f}",f"seek={target:.2f}","chrome-stable","mobile=390x844",f"audio_decoded_bytes={audio_decoded}","range=206","provider_attempts=0",f"bytes={VIDEO.stat().st_size}","SHA256="+hashlib.sha256(VIDEO.read_bytes()).hexdigest(),flush=True)
        finally:
            server.shutdown();thread.join(timeout=5)
