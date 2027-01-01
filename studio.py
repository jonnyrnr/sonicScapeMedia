#!/usr/bin/env python3
"""Local procedural animatic studio. Python 3.10+, Pillow, FFmpeg; optional espeak."""
import argparse, json, math, os, random, shutil, subprocess, tempfile, threading, wave
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'renders'
OUT.mkdir(exist_ok=True)
SCENES = json.loads((ROOT / 'scenes.json').read_text())
LOCK = threading.Lock()
STATUS = {'state': 'idle', 'scene': 0, 'message': 'Ready'}
W, H, FPS = 640, 360, 10


def font(size):
    for path in [
        '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
        '/system/fonts/Roboto-Regular.ttf',
        '/usr/share/fonts/TTF/DejaVuSans.ttf',
    ]:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default(size=size)


F = font(19)
SMALL = font(12)
BIG = font(30)


def frame(i, t, seconds):
    scene = SCENES[i]
    rng = random.Random(100 + i)
    bg = scene['bg']
    accent = scene['accent']
    im = Image.new('RGB', (W, H), bg)
    draw = ImageDraw.Draw(im)
    if i == 0:
        for x in range(0, W, 80):
            draw.line((x, 40, x, 310), fill='#263746', width=2)
        for y in range(55, 310, 45):
            draw.line((0, y, W, y), fill='#263746')
        draw.rectangle((110, 42, 530, 49), fill=accent if int(t * 5) % 9 else '#354653')
        draw.rectangle((160, 245, 475, 263), fill='#53606c')
        draw.rectangle((180, 263, 190, 300), fill='#364553')
        draw.ellipse((285, 146, 320, 182), fill='#798692')
        draw.polygon([(281, 182), (321, 182), (343, 245), (267, 245)], fill='#394856')
        for k in range(8):
            x = 410 + k * 9
            y = 100 + int(12 * math.sin(t + k))
            draw.line((x, y, x + 5, y + 18), fill=accent)
    elif i in (1, 3):
        for x in range(0, W, 35):
            top = rng.randint(65, 210) if i == 1 else rng.randint(35, 175)
            draw.rectangle((x, top, x + 31, 290), fill='#172332', outline='#39475b')
            for y in range(top + 9, 280, 15):
                if rng.random() > .35:
                    draw.rectangle((x + 5, y, x + 10, y + 3), fill=accent)
        for k in range(9):
            x = int((k * 93 + t * 35) % 700) - 30
            y = 80 + k * 15
            draw.line((x, y, x + 23, y), fill=accent, width=2)
        if i == 3:
            draw.ellipse((300, 190, 326, 216), fill='#8a96a1')
            draw.polygon([(297, 216), (330, 216), (346, 292), (280, 292)], fill='#384552')
    else:
        cx, cy = W // 2, 175
        for radius in range(25, 165, 18):
            draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), outline='#30415b', width=2)
        radius = 55 + int(6 * math.sin(t * 2))
        points = []
        for k in range(6):
            angle = t * .4 + k * math.pi / 3
            points.append((cx + radius * math.cos(angle), cy + radius * math.sin(angle)))
        draw.line(points + [points[0]], fill=accent, width=4)
        draw.line((cx - 22, cy, cx + 22, cy), fill=accent, width=3)
        for k in range(18):
            x = rng.randrange(W)
            y = (rng.randrange(260) + int(t * 25)) % 270
            draw.line((x, y, x + 7, y), fill=accent)
    draw.rectangle((0, 0, W, 31), fill='#10141c')
    draw.text((12, 7), 'SONICSCAPE  /  PREVIS', font=SMALL, fill='#c4ced9')
    draw.rectangle((0, 302, W, H), fill='#10141c')
    draw.text((12, 307), f"{i + 1:02d}  {scene['title']}", font=F, fill='#ffffff')
    draw.text((12, 335), 'FREEDOM IS A GLITCH', font=SMALL, fill=accent)
    return im


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def render(seconds=6, preview=True):
    global STATUS
    if not LOCK.acquire(False):
        raise RuntimeError('Render already running')
    try:
        STATUS = {'state': 'rendering', 'scene': 0, 'message': 'Starting'}
        if not shutil.which('ffmpeg'):
            raise RuntimeError('ffmpeg not found')
        with tempfile.TemporaryDirectory(dir=OUT) as tmp:
            tmp = Path(tmp)
            clips = []
            for i, scene in enumerate(SCENES):
                STATUS = {'state': 'rendering', 'scene': i + 1, 'message': scene['title']}
                clip = tmp / f'{i}.mp4'
                clips.append(clip)
                cmd = [
                    'ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo',
                    '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                    '-i', '-', '-an', '-c:v', 'libx264', '-preset', 'ultrafast',
                    '-crf', '25', '-pix_fmt', 'yuv420p', str(clip),
                ]
                with tempfile.TemporaryFile() as err:
                    process = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=err)
                    try:
                        for n in range(seconds * FPS):
                            process.stdin.write(frame(i, n / FPS, seconds).tobytes())
                        process.stdin.close()
                        rc = process.wait()
                        if rc:
                            err.seek(0)
                            raise RuntimeError(err.read().decode(errors='replace'))
                    finally:
                        if process.poll() is None:
                            process.kill()
                            process.wait()
            manifest = tmp / 'concat.txt'
            manifest.write_text(''.join(f"file '{clip.name}'\n" for clip in clips))
            dest = OUT / ('preview.mp4' if preview else 'master.mp4')
            staged = tmp / 'final.mp4'
            run([
                'ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0',
                '-i', str(manifest), '-c', 'copy', '-movflags', '+faststart', str(staged),
            ])
            speech = shutil.which('espeak-ng') or shutil.which('espeak')
            if speech:
                parts = []
                rate = None
                for i, scene in enumerate(SCENES):
                    wav = tmp / f'voice{i}.wav'
                    run([speech, '-s', '155', '-w', str(wav), scene['dialogue']])
                    with wave.open(str(wav), 'rb') as wav_file:
                        if wav_file.getnchannels() != 1 or wav_file.getsampwidth() != 2:
                            raise RuntimeError('Unexpected speech format')
                        if rate is None:
                            rate = wav_file.getframerate()
                        if rate != wav_file.getframerate():
                            raise RuntimeError('Speech sample rate changed')
                        data = wav_file.readframes(wav_file.getnframes())
                    size = seconds * rate * 2
                    if len(data) > size:
                        raise RuntimeError('Narration exceeds scene duration')
                    parts.append(data + b'\0' * (size - len(data)))
                audio = tmp / 'narration.wav'
                with wave.open(str(audio), 'wb') as wav_file:
                    wav_file.setnchannels(1)
                    wav_file.setsampwidth(2)
                    wav_file.setframerate(rate)
                    wav_file.writeframes(b''.join(parts))
                mux = tmp / 'voiced.mp4'
                run([
                    'ffmpeg', '-v', 'error', '-y', '-i', str(staged),
                    '-i', str(audio), '-c:v', 'copy', '-c:a', 'aac',
                    '-b:a', '96k', '-shortest', '-movflags', '+faststart', str(mux),
                ])
                staged = mux
            os.replace(staged, dest)
        STATUS = {'state': 'done', 'scene': 5, 'message': dest.name}
        return dest
    except Exception as error:
        STATUS = {'state': 'error', 'scene': 0, 'message': str(error)}
        raise
    finally:
        LOCK.release()


def worker(seconds):
    try:
        render(seconds, seconds != 18)
    except Exception:
        pass


class Handler(BaseHTTPRequestHandler):
    def send(self, code, data, typ):
        self.send_response(code)
        self.send_header('Content-Type', typ)
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == '/':
            return self.send(200, (ROOT / 'index.html').read_bytes(), 'text/html; charset=utf-8')
        if self.path == '/status':
            return self.send(200, json.dumps(STATUS).encode(), 'application/json')
        if self.path in ['/preview.mp4', '/master.mp4']:
            path = OUT / self.path[1:]
            if path.exists():
                return self.send(200, path.read_bytes(), 'video/mp4')
        self.send(404, b'Not found', 'text/plain')

    def do_POST(self):
        if self.path not in ['/render/preview', '/render/master']:
            return self.send(404, b'Not found', 'text/plain')
        origin = self.headers.get('Origin')
        host = self.headers.get('Host', '')
        if origin and origin != 'http://' + host:
            return self.send(403, b'Forbidden', 'text/plain')
        if LOCK.locked():
            return self.send(409, b'Busy', 'text/plain')
        seconds = 6 if self.path.endswith('preview') else 18
        threading.Thread(target=worker, args=(seconds,), daemon=True).start()
        self.send(202, b'Started', 'text/plain')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--serve', action='store_true')
    parser.add_argument('--render', choices=['preview', 'master'])
    parser.add_argument('--port', type=int, default=8877)
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        for i in range(5):
            assert frame(i, 0, 6).size == (W, H)
        assert len(SCENES) == 5 and shutil.which('ffmpeg')
        print('PASS: five scene frames and FFmpeg available')
    elif args.render:
        print(render(6 if args.render == 'preview' else 18, args.render == 'preview'))
    elif args.serve:
        print(f'Studio: http://127.0.0.1:{args.port}', flush=True)
        ThreadingHTTPServer(('127.0.0.1', args.port), Handler).serve_forever()
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
