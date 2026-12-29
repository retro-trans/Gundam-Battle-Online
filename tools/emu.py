"""Drive the project's own portable Flycast. emu.py start IMAGE | run 'LUA' | shot NAME | stop
Only the process started here (pid file) is ever stopped."""
import os, subprocess, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = os.path.join(ROOT, 'work', 'emulator', 'flycast'); PID = os.path.join(E, 'pid')
SHOTS = os.path.join(ROOT, 'work', 'emulator', 'shots')
def alive(pid):
    if not pid.isdecimal():
        raise ValueError("Invalid Flycast PID")
    command = f"(Get-Process -Id {pid} -ErrorAction Ignore).Path"
    result = subprocess.run(['powershell', '-NoProfile', '-Command', command],
                            capture_output=True, text=True, check=True)
    return os.path.normcase(result.stdout.strip()) == os.path.normcase(os.path.join(E, 'flycast.exe'))
def start(image):
    if os.path.exists(PID) and alive(open(PID).read()): stop()
    if 'aica.Volume = 0' not in open(os.path.join(E, 'emu.cfg')).read().splitlines():
        raise ValueError("Flycast volume must be zero")
    for f in ('cmd.lua', 'reply.txt', 'started'):
        if os.path.exists(os.path.join(E, f)): os.remove(os.path.join(E, f))
    open(os.path.join(E, 'flycast.lua'), 'w').write(open(os.path.join(ROOT, 'tools', 'bridge.lua')).read())
    si = subprocess.STARTUPINFO(); si.dwFlags = 1; si.wShowWindow = 4      # show without taking focus
    p = subprocess.Popen([os.path.join(E, 'flycast.exe'), os.path.abspath(image)], cwd=E, startupinfo=si,
                         stdout=open(os.path.join(E, 'out.log'), 'w'), stderr=subprocess.STDOUT, creationflags=0x208)
    open(PID, 'w').write(str(p.pid)); t = time.time()
    while not os.path.exists(os.path.join(E, 'started')) and time.time() - t < 40: time.sleep(.1)
    return p.pid
def stop():
    if os.path.exists(PID):
        pid = open(PID).read()
        if alive(pid):
            subprocess.run(['taskkill', '/F', '/PID', pid], capture_output=True, check=True)
            for _ in range(50):
                if not alive(pid):
                    break
                time.sleep(.1)
            else:
                raise TimeoutError("Flycast did not stop")
        os.remove(PID)
def run(src, timeout=90):
    rp, cp = os.path.join(E, 'reply.txt'), os.path.join(E, 'cmd.lua')
    if os.path.exists(rp): os.remove(rp)
    open(cp + '.tmp', 'w', encoding='utf-8').write(src); os.replace(cp + '.tmp', cp)
    t = time.time()
    while time.time() - t < timeout:
        if os.path.exists(rp):
            time.sleep(.02); s = open(rp).read()
            if s.startswith('ERR'): raise RuntimeError(s)
            return s[3:]
        time.sleep(.03)
    raise TimeoutError(src[:80])
def shot(name, pre=''):
    from PIL import Image
    os.makedirs(SHOTS, exist_ok=True)
    if os.path.exists(os.path.join(SHOTS, name + '.png')):
        raise FileExistsError(name)
    base = os.path.join(E, 'fb'); run(pre + "\nshot('fb')")
    ctrl, s1, s2, w, h, span, scan = map(int, open(base + '.hdr').read().split())
    bpp = (ctrl >> 2) & 3; il = (scan >> 4) & 1
    f = [open(base + x, 'rb').read() for x in ('.f1', '.f2')]
    rows = []
    for y in range(h):
        for k in ((0, 1) if il else (0,)): rows.append(f[k][y * span:y * span + w])
    raw = b''.join(rows); H = len(rows)
    if bpp in (0, 1):
        W = w // 2; px = bytearray()
        for i in range(0, len(raw), 2):
            v = raw[i] | raw[i + 1] << 8
            if bpp == 1: px += bytes(((v >> 11) << 3, ((v >> 5) & 63) << 2, (v & 31) << 3))
            else: px += bytes((((v >> 10) & 31) << 3, ((v >> 5) & 31) << 3, (v & 31) << 3))
        im = Image.frombytes('RGB', (W, H), bytes(px))
    elif bpp == 2: im = Image.frombytes('RGB', (w // 3, H), raw, 'raw', 'BGR')
    else: im = Image.frombytes('RGB', (w // 4, H), raw, 'raw', 'BGRX')
    p = os.path.join(SHOTS, name + '.png'); im.save(p); return p, im.size
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'start': print(start(a[1]))
    elif a[0] == 'stop': stop()
    elif a[0] == 'run': print(run(a[1]))
    elif a[0] == 'shot': print(*shot(a[1], a[2] if len(a) > 2 else ''))
