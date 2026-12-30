import json, os, secrets, shutil, subprocess, tempfile, threading, webbrowser
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = Path(__file__).resolve().parent
TOKEN = secrets.token_urlsafe()
LOCK = threading.Lock()


def compress(src, dest, limit, mute=False):
    info = json.loads(subprocess.check_output([
        'ffprobe','-v','error','-show_format','-show_streams','-of','json',src]))
    streams = info['streams']
    video = next(s for s in streams if s['codec_type']=='video' and not s['disposition']['attached_pic'])
    seconds = float(info['format']['duration'])
    budget = limit * 8 / seconds / 1000
    audio = (96 if budget > 700 else 48) if not mute and any(
        s['codec_type']=='audio' for s in streams) else 0
    rate = int(budget * .95 - audio - 6)
    for attempt in range(3):
        if rate < 70:
            raise ValueError('الحجم صغير جداً لمدة الفيديو. ارفع الحد أو احذف الصوت.')
        edge = 1920 if rate >= 3000 else 1280 if rate >= 1100 else 854 if rate >= 450 else 480
        scale = f"scale='min({edge},iw)':'min({edge},ih)':force_original_aspect_ratio=decrease:force_divisible_by=2,setsar=1"
        cmd = ['ffmpeg','-nostdin','-loglevel','error','-y','-i',src,
               '-map',f"0:{video['index']}",'-vf',scale,'-fpsmax','30','-c:v','libx264',
               '-preset','veryfast','-pix_fmt','yuv420p','-b:v',f'{rate}k',
               '-passlogfile',str(dest)+'.stats']
        sound = ['-map','0:a:0','-c:a','aac','-ac','2','-b:a',f'{audio}k'] if audio else ['-an']
        subprocess.run(cmd+['-pass','1','-an','-f','null',os.devnull], check=True)
        subprocess.run(cmd+['-pass','2']+sound+['-map_metadata','-1','-movflags','+faststart',dest],check=True)
        size = dest.stat().st_size
        if 0 < size <= limit:
            return
        rate = int(rate * limit / max(size,1) * .9)
    raise ValueError('تعذّر الوصول للحجم المطلوب. جرّب حداً أكبر.')


class App(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != '/' or self.headers.get('Host') != self.server.host:
            return self.send_error(404)
        self.send_response(200)
        self.send_header('Content-Type','text/html; charset=utf-8')
        self.send_header('X-Frame-Options','DENY')
        self.end_headers()
        self.wfile.write((ROOT/'index.html').read_bytes().replace(b'__TOKEN__',TOKEN.encode()))

    def do_POST(self):
        if (self.path != '/encode' or self.headers.get('Host') != self.server.host
                or self.headers.get('X-Key') != TOKEN):
            return self.send_error(403)
        if not LOCK.acquire(False):
            return self.send_error(409)
        try:
            with tempfile.TemporaryDirectory() as folder:
                src, dest = Path(folder)/'source', Path(folder)/'video.mp4'
                try:
                    remaining = int(self.headers['Content-Length'])
                    limit = int(self.headers['Limit'])
                    if not 0 < remaining <= 8*1024**3 or not 100000 <= limit <= 2000000000:
                        raise ValueError('تحقق من حجم الملف والحد المطلوب.')
                    with src.open('wb') as out:
                        while remaining:
                            block = self.rfile.read(min(remaining,1048576))
                            if not block:
                                return
                            out.write(block)
                            remaining -= len(block)
                    compress(src,dest,limit,self.headers.get('Mute')=='1')
                except Exception as err:
                    self.send_response(422)
                    self.end_headers()
                    self.wfile.write((str(err) if isinstance(err,ValueError) and str(err).startswith(('الحجم','تحقق','تعذّر'))
                                      else 'تعذّرت معالجة الفيديو. تحقق من الصيغة والمساحة المتاحة.').encode())
                    return
                self.send_response(200)
                self.send_header('Content-Type','video/mp4')
                self.send_header('Content-Length',str(dest.stat().st_size))
                self.end_headers()
                with dest.open('rb') as file:
                    shutil.copyfileobj(file,self.wfile)
        finally:
            LOCK.release()


if __name__ == '__main__':
    if not all(shutil.which(x) for x in ('ffmpeg','ffprobe')):
        raise SystemExit('Install FFmpeg with ffprobe and libx264 first.')
    server = ThreadingHTTPServer(('127.0.0.1',0), App)
    server.host = '127.0.0.1:%d' % server.server_port
    print('http://'+server.host,flush=True)
    webbrowser.open('http://'+server.host)
    server.serve_forever()
