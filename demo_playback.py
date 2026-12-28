"""Fixed public demo playback, independent of sessions and model quota."""
import re
from pathlib import Path

VIDEO=Path(__file__).resolve().parent/"evidence"/"KARYA_Voice_to_Work_Final_Demo.mp4"
MAX_BYTES=20*1024*1024
PAGE=b"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>KARYA | Demo video</title><link rel="stylesheet" href="/demo/style.css"></head>
<body><article><p class="brand">KARYA</p><h1>Watch the demo</h1>
<p>A recorded demonstration of the reviewed task, draft, approval and verified result workflow.</p>
<video id="demo-video" controls playsinline preload="metadata" aria-label="KARYA demo video" src="/demo/video.mp4">Your browser cannot play this video. <a href="/demo/video.mp4">Open the MP4.</a></video>
<p class="links"><a href="/demo/video.mp4" download="KARYA-Final-Demo.mp4">Download video</a> <a href="/">Try the interactive demo</a></p>
<p class="note">This is a recording, not a live AI request. Playback uses no Sarvam API credits.</p></article></body></html>"""
CSS=b"""*{box-sizing:border-box}body{margin:0;background:#080808;color:#f5f1e7;font:16px/1.5 system-ui,sans-serif}
article{max-width:960px;margin:0 auto;padding:clamp(20px,5vw,48px)}.brand{color:#d9bf81;letter-spacing:.12em;font-weight:750}
h1{font-size:clamp(28px,5vw,48px);line-height:1.1;margin:.4em 0}video{display:block;width:100%;max-height:75vh;background:#000;border:1px solid #544932;border-radius:12px}
a{color:#e4c78d}.links{display:flex;flex-wrap:wrap;gap:1.5rem}.note{color:#bdb7aa;font-size:14px}"""
SECURITY=[("Cache-Control","no-store"),("X-Content-Type-Options","nosniff"),("Referrer-Policy","no-referrer"),("Permissions-Policy","microphone=(), camera=(), geolocation=()"),("X-Frame-Options","DENY"),("X-Robots-Tag","noindex, nofollow"),("Strict-Transport-Security","max-age=86400"),("Content-Security-Policy","default-src 'none'; style-src 'self'; media-src 'self'; frame-ancestors 'none'; base-uri 'none'")]

def _response(start,status,body,ctype,method,extra=(),length=None):
    headers=[("Content-Type",ctype),("Content-Length",str(len(body) if length is None else length)),*SECURITY,*extra]
    start(status,headers)
    return [b"" if method=="HEAD" else body]

def serve_playback(environ,start,origin,video_path=VIDEO):
    """Return a WSGI response for only the fixed playback routes, or None."""
    path=environ.get("PATH_INFO")
    if path not in {"/demo","/demo/","/demo/style.css","/demo/video.mp4"}:return None
    method=environ.get("REQUEST_METHOD","GET")
    if environ.get("HTTP_HOST")!=origin.removeprefix("https://") or environ.get("HTTP_ORIGIN") not in (None,origin):
        return _response(start,"403 Forbidden",b"Invalid demo origin","text/plain; charset=utf-8",method)
    if method not in ("GET","HEAD"):
        return _response(start,"405 Method Not Allowed",b"Method not allowed","text/plain; charset=utf-8",method,[("Allow","GET, HEAD")])
    if path in ("/demo","/demo/"):
        return _response(start,"200 OK",PAGE,"text/html; charset=utf-8",method)
    if path=="/demo/style.css":
        return _response(start,"200 OK",CSS,"text/css; charset=utf-8",method)
    try:
        with Path(video_path).open("rb") as stream:
            size=stream.seek(0,2)
            if not 0<size<=MAX_BYTES:
                raise ValueError("Invalid video size")
            headers=[("Accept-Ranges","bytes"),("Content-Disposition",'inline; filename="KARYA-Final-Demo.mp4"')]
            if method=="HEAD":
                return _response(start,"200 OK",b"","video/mp4",method,headers,length=size)
            start_byte,end_byte=0,size-1
            supplied=environ.get("HTTP_RANGE")
            status="200 OK"
            if supplied is not None:
                match=re.fullmatch(r"bytes=(\d{0,12})-(\d{0,12})",supplied)
                if match and (match.group(1) or match.group(2)):
                    first,last=match.groups()
                    if first:
                        start_byte=int(first);end_byte=min(int(last),size-1) if last else size-1
                    else:
                        count=int(last);start_byte=max(0,size-count);end_byte=size-1
                    valid=0<=start_byte<=end_byte<size
                else:valid=False
                if not valid:
                    return _response(start,"416 Range Not Satisfiable",b"","video/mp4",method,headers+[("Content-Range",f"bytes */{size}")])
                status="206 Partial Content"
                headers.append(("Content-Range",f"bytes {start_byte}-{end_byte}/{size}"))
            stream.seek(start_byte)
            length=end_byte-start_byte+1
            data=stream.read(length)
            if len(data)!=length:raise OSError("Video changed while reading")
    except (OSError,ValueError):
        return _response(start,"404 Not Found",b"Demo video unavailable","text/plain; charset=utf-8",method)
    return _response(start,status,data,"video/mp4",method,headers)
