"""Renders every sound for the portfolio site from scratch (no recordings, no samples).
Usage: python3 render_audio.py OUTDIR   -> writes WAV files to OUTDIR"""
import sys, os, json
import numpy as np
from scipy import signal
SR = 44100
rng = np.random.default_rng(7)
OUT = sys.argv[1]

def t_(dur): return np.arange(int(dur*SR))/SR
def white(n): return rng.standard_normal(n)
def pink(n):
    X = np.fft.rfft(white(n)); f = np.fft.rfftfreq(n, 1/SR); f[0] = f[1]
    return norm(np.fft.irfft(X/np.sqrt(f), n))
def brown(n):
    X = np.fft.rfft(white(n)); f = np.fft.rfftfreq(n, 1/SR); f[0] = f[1]
    return norm(np.fft.irfft(X/f, n))
def norm(x, peak=1.0):
    m = np.max(np.abs(x)) or 1
    return x/m*peak
def sos(kind, f, order=2, q=None):
    if kind == 'bp':
        return signal.butter(order, [f[0], f[1]], btype='bandpass', fs=SR, output='sos')
    return signal.butter(order, f, btype={'lp':'lowpass','hp':'highpass'}[kind], fs=SR, output='sos')
def filt(x, kind, f, order=2): return signal.sosfilt(sos(kind, f, order), x)
def reson(x, f, q):
    b, a = signal.iirpeak(f, q, fs=SR); return signal.lfilter(b, a, x)
def smooth_rand(n, rate, lo=0, hi=1):
    """slowly wandering random curve, rate = changes per second"""
    k = max(4, int(n/SR*rate)+4); pts = rng.uniform(lo, hi, k)
    xs = np.linspace(0, n, k); return np.interp(np.arange(n), xs, pts)

def shape(x, gain):
    """time-varying spectral shaping. gain(tc, f) -> matrix of linear gains (frames x bins)"""
    N = 2048; H = N//4; w = np.hanning(N)
    pad = np.concatenate([np.zeros(N), x, np.zeros(N)])
    nf = (len(pad)-N)//H + 1
    idx = np.arange(N)[None, :] + H*np.arange(nf)[:, None]
    F = np.fft.rfft(pad[idx]*w, axis=1)
    tc = (H*np.arange(nf) + N/2 - N)/SR
    f = np.fft.rfftfreq(N, 1/SR)
    F *= gain(tc[:, None], f[None, :])
    y = np.fft.irfft(F, N, axis=1)*w
    out = np.zeros(len(pad)); ws = np.zeros(len(pad))
    for i in range(nf):
        out[i*H:i*H+N] += y[i]; ws[i*H:i*H+N] += w*w
    out /= np.maximum(ws, 1e-6)
    return out[N:N+len(x)]

def lp_curve(f, fc, slope=2):  # smooth lowpass response
    return 1/np.sqrt(1+(f/np.maximum(fc, 1))**(2*slope))
def hp_curve(f, fc, slope=2):
    return 1/np.sqrt(1+(np.maximum(fc, 1)/np.maximum(f, 1))**(2*slope))

def bubble(dur, r, amp=1.0):
    """Minnaert bubble: a damped sine whose pitch rises a little as it nears the surface (van den Doel model)."""
    f0 = 3.26/r; d = 0.043*f0 + 0.0014*f0**1.5; sig = 0.1*d
    n = int(min(dur, 6/d)*SR); t = np.arange(n)/SR
    ph = 2*np.pi*f0*(t + sig*t*t/2)
    env = np.exp(-d*t)*(1-np.exp(-t*4000))
    return amp*np.sin(ph)*env

def add(dst, src, at):
    i = int(at*SR)
    if i < 0: src = src[-i:]; i = 0
    j = min(len(dst), i+len(src))
    if i < len(dst): dst[i:j] += src[:j-i]

def ir(rt60, dur=None, damp=6000, stereo=False, pre=0.012):
    dur = dur or rt60*1.2; n = int(dur*SR); t = np.arange(n)/SR
    chans = []
    for c in range(2 if stereo else 1):
        e = white(n)*np.exp(-6.91*t/rt60)
        e = shape(e, lambda tc, f: lp_curve(f, damp*np.exp(-tc*2.2), 1.5))
        e[:int(pre*SR)] = 0; chans.append(e/np.sqrt(np.sum(e**2)))
    return chans

def reverb(x, rt60, wet, damp=6000, pre=0.012):
    h = ir(rt60, damp=damp, pre=pre)[0]
    y = signal.fftconvolve(x, h)[:len(x)]
    return x*(1-wet*0.5) + y*wet

def loopify(x, xf):
    """make a seamless loop: the extra tail (xf seconds) is crossfaded into the head"""
    n = int(xf*SR); body = x[:-n].copy(); tail = x[-n:]
    a = np.sin(np.linspace(0, np.pi/2, n))**2
    body[:n] = body[:n]*a + tail*(1-a)
    return body

def write(name, x, peak=0.89, stereo=None):
    import wave
    if stereo is not None:
        L, R = x, stereo; m = max(np.max(np.abs(L)), np.max(np.abs(R))) or 1
        data = np.stack([L/m*peak, R/m*peak], 1)
    else:
        data = (norm(x, peak))[:, None]
    pcm = (np.clip(data, -1, 1)*32767).astype('<i2')
    with wave.open(os.path.join(OUT, name+'.wav'), 'wb') as w:
        w.setnchannels(pcm.shape[1]); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    print(name, round(len(data)/SR, 2), 's')
    return len(data)

LENS = {}

# ---------------- splash: a body entering the sea from height ----------------
def splash():
    D = 3.2; n = int(D*SR); t = np.arange(n)/SR; y = np.zeros(n)
    # 1 impact: a low body thump as he breaks the surface
    th = t_(0.35); thump = np.sin(2*np.pi*(52*th - 18*th*th))*np.exp(-th/0.07)
    thump += filt(white(len(th)), 'lp', 220)*np.exp(-th/0.05)*0.6
    add(y, thump*0.9, 0.0)
    # 2 the sheet of water thrown up: broadband, with a watery flutter, highs closing down fast
    body = white(n)
    flutter = 0.55 + 0.45*filt(white(n), 'lp', 35)/0.05
    flutter = np.clip(flutter, 0.15, 1.6)
    env = (1-np.exp(-t/0.006))*(np.exp(-t/0.33)*0.85 + np.exp(-t/1.1)*0.15)
    body = shape(body*flutter*env, lambda tc, f: lp_curve(f, 9500*np.exp(-np.maximum(tc, 0)*1.6)+1400, 1.6)*hp_curve(f, 260, 1.5)*(1+0.9*np.exp(-((f-1600)/1400)**2)))
    y += body*0.55
    # 3 the air cavity behind him collapsing: a deep, short gulp, mixed low
    cav = bubble(0.5, 0.024, 1.0); add(y, filt(cav, 'lp', 400)*0.5, 0.16)
    # 4 thousands of small bubbles, densest right after entry
    for _ in range(520):
        at = 0.04 + rng.exponential(0.32)
        if at > 2.6: continue
        r = np.exp(rng.uniform(np.log(0.0009), np.log(0.009)))
        a = (r/0.009)**0.6 * rng.uniform(0.3, 1.0) * (0.25 + 0.75*np.exp(-at/0.6))
        add(y, bubble(1.0, r, a*0.12), at)
    # 5 drops raining back onto the surface
    for _ in range(90):
        at = rng.uniform(0.38, 1.6)
        g = filt(white(int(rng.uniform(0.003, 0.012)*SR)), 'hp', 1800)
        g *= np.exp(-np.arange(len(g))/SR/0.004)
        a = rng.uniform(0.15, 0.6)*np.exp(-(at-0.4)/0.9)
        add(y, g*a*0.35, at)
        if rng.random() < 0.6: add(y, bubble(0.2, rng.uniform(0.0006, 0.0018), a*0.08), at+0.002)
    # 6 the water settling
    wash = shape(pink(n), lambda tc, f: lp_curve(f, 2200, 2)*hp_curve(f, 200))*np.clip((t-0.3)/0.4, 0, 1)*np.exp(-np.maximum(t-0.6, 0)/0.9)
    y += wash*0.12
    y = reverb(y, 0.9, 0.18, damp=5000)
    y *= np.clip((D-t)/0.25, 0, 1)
    write('splash', y)

# ---------------- underwater bed (loop) ----------------
def under():
    D = 12; X = 2; n = int((D+X)*SR); t = np.arange(n)/SR
    rumble = shape(brown(n), lambda tc, f: lp_curve(f, 180, 2.5)*hp_curve(f, 22))*(0.7+0.3*smooth_rand(n, 0.4))
    hiss = shape(pink(n), lambda tc, f: lp_curve(f, 900, 2)*hp_curve(f, 120))*0.25*(0.6+0.4*smooth_rand(n, 0.7))
    y = rumble + hiss
    # muffled bubble streams from his mouth and the water around
    for k in range(60):
        at = rng.uniform(0, D+X-0.5)
        for j in range(rng.integers(3, 12)):
            r = rng.uniform(0.0015, 0.006)
            add(y, filt(bubble(0.4, r, rng.uniform(0.2, 0.6)), 'lp', 1300)*0.25, at+j*rng.uniform(0.03, 0.09))
    y = reverb(y, 1.4, 0.3, damp=1500)
    write('under', loopify(y, X)); LENS['under'] = int(D*SR)

# ---------------- shore surf (loop) ----------------
def waves():
    D = 16; X = 2; n = int((D+X)*SR); t = np.arange(n)/SR
    far = shape(pink(n), lambda tc, f: lp_curve(f, 700, 2)*hp_curve(f, 60))*0.35
    y = far.copy()
    for at, size in [(0.6, 1.0), (8.3, 0.85), (16.3, 1.0)]:
        L = 7.5; m = int(L*SR); tt = np.arange(m)/SR
        build = np.clip(tt/2.2, 0, 1)**2*np.exp(-np.maximum(tt-2.2, 0)/0.35)
        crash = (tt > 2.2)*np.exp(-np.maximum(tt-2.2, 0)/1.3)*(1-np.exp(-np.maximum(tt-2.0, 0)/0.22))
        fc = lambda tc, f: lp_curve(f, np.where(tc < 2.2, 300+500*np.clip(tc/2.2, 0, 1), 5200*np.exp(-np.maximum(tc-2.2, 0)*0.9)+500), 1.7)*hp_curve(f, 70)
        w = shape(white(m)*(build*0.5+crash), fc)
        fizz = shape(white(m), lambda tc, f: hp_curve(f, 2500, 2)*lp_curve(f, 9000))*np.clip((tt-3.0)/0.8, 0, 1)*np.exp(-np.maximum(tt-3.8, 0)/1.6)*0.25
        fizz *= 0.6 + 0.4*np.clip(filt(white(m), 'lp', 25)/0.03, -1, 1)
        add(y, (w+fizz)*size, at)
    y = reverb(y, 1.2, 0.12, damp=5000)
    write('waves', loopify(y, X)); LENS['waves'] = int(D*SR)

# ---------------- wind at altitude (loop) ----------------
def wind():
    D = 12; X = 2; n = int((D+X)*SR)
    gust = smooth_rand(n, 0.8, 0.4, 1.0)
    centre = smooth_rand(n, 0.5, 350, 1100)
    base = pink(n)
    c_frames = lambda tc: np.interp(np.clip(tc, 0, (n-1)/SR)*SR, np.arange(n), centre)
    y = shape(base, lambda tc, f: np.exp(-((np.log(np.maximum(f, 20))-np.log(c_frames(tc)))/0.9)**2)+0.25*lp_curve(f, 160, 2))*gust
    whistle = shape(white(n), lambda tc, f: np.exp(-((f-c_frames(tc)*1.9)/60)**2))*0.25*smooth_rand(n, 0.4, 0, 1)**2
    y += whistle
    write('wind', loopify(y, X)); LENS['wind'] = int(D*SR)

# ---------------- campfire (loop) ----------------
def fire():
    D = 10; X = 1.5; n = int((D+X)*SR)
    roar = shape(brown(n), lambda tc, f: lp_curve(f, 380, 2)*hp_curve(f, 40))*(0.75+0.25*smooth_rand(n, 3))
    y = roar*0.5
    k = rng.poisson(14*(D+X))
    for _ in range(k):
        at = rng.uniform(0, D+X-0.1); big = rng.random() < 0.08
        m = int((0.05 if big else 0.02)*SR)
        g = white(m)*np.exp(-np.arange(m)/SR/(0.012 if big else 0.003))
        fr = rng.uniform(600, 1400) if big else rng.uniform(1600, 6500)
        g = reson(g, fr, rng.uniform(3, 9))
        a = min(rng.pareto(2.2)+0.3, 2.5)*(0.5 if big else 0.25)
        add(y, g*a, at)
    y = reverb(y, 0.5, 0.1)
    write('fire', loopify(y, X)); LENS['fire'] = int(D*SR)

# ---------------- night: crickets and still air (loop) ----------------
def night():
    D = 12; X = 1.5; n = int((D+X)*SR); y = shape(pink(n), lambda tc, f: lp_curve(f, 1200, 2)*hp_curve(f, 80))*0.05
    for carrier, gain, period, lp in [(4400, 0.5, 1.05, 12000), (4950, 0.3, 1.3, 6000), (4100, 0.18, 0.85, 3500)]:
        at = rng.uniform(0, period)
        while at < D+X-0.3:
            for s in range(3):
                m = int(0.016*SR); tt = np.arange(m)/SR
                syl = np.sin(2*np.pi*carrier*tt)*np.sin(np.pi*tt/0.016)**2*(1+0.3*np.sin(2*np.pi*90*tt))
                add(y, filt(syl, 'lp', lp)*gain*rng.uniform(0.7, 1), at+s*0.034)
            at += period*rng.uniform(0.85, 1.2)
    y = reverb(y, 1.6, 0.25, damp=4000)
    write('night', loopify(y, X)); LENS['night'] = int(D*SR)

# ---------------- camera shutter ----------------
def shutter():
    D = 0.45; n = int(D*SR); y = np.zeros(n)
    def clack(a, modes):
        m = int(0.09*SR); tt = np.arange(m)/SR
        tr = filt(white(m), 'hp', 1500)*np.exp(-tt/0.0015)
        res = sum(np.sin(2*np.pi*f*tt)*np.exp(-tt/d)*g for f, d, g in modes)
        body = np.sin(2*np.pi*170*tt)*np.exp(-tt/0.012)*0.5
        return (tr*0.8 + res*0.35 + body)*a
    add(y, clack(1.0, [(2150, .03, 1), (3720, .02, .7), (5300, .012, .5), (7900, .008, .4)]), 0.01)
    whir = filt(white(int(0.07*SR)), 'bp', (1400, 3200))*0.08; add(y, whir*np.hanning(len(whir)), 0.03)
    add(y, clack(0.75, [(1900, .025, 1), (3300, .018, .6), (6100, .01, .5)]), 0.105)
    y = reverb(y, 0.25, 0.08)
    write('shutter', y)

# ---------------- parachute opening ----------------
def chute():
    D = 1.6; n = int(D*SR); t = np.arange(n)/SR; y = np.zeros(n)
    snap = shape(white(n)*(1-np.exp(-t/0.004))*np.exp(-t/0.28), lambda tc, f: np.exp(-((np.log(np.maximum(f, 20))-np.log(260+1300*np.clip(tc/0.15, 0, 1)))/0.7)**2))
    y += snap*0.9
    flut = shape(white(n), lambda tc, f: np.exp(-((f-650)/380)**2))*(0.5+0.5*np.sign(np.sin(2*np.pi*19*t)))*np.exp(-t/0.45)*np.clip(t/0.08, 0, 1)
    y += filt(flut, 'lp', 2500)*0.4
    tt = t_(0.4); wh = np.sin(2*np.pi*(68*tt-25*tt*tt))*np.exp(-tt/0.09); add(y, wh*0.7, 0.02)
    y = reverb(y, 0.6, 0.1)
    y *= np.clip((D-t)/0.2, 0, 1)
    write('chute', y)

# ---------------- air whoosh ----------------
def whoosh():
    D = 1.0; n = int(D*SR); t = np.arange(n)/SR
    env = np.exp(-((t-0.42)/0.2)**2)
    y = shape(pink(n)*env, lambda tc, f: np.exp(-((np.log(np.maximum(f, 20))-np.log(300+1600*np.exp(-((tc-0.42)/0.22)**2)))/0.8)**2))
    write('whoosh', y)

# ---------------- footsteps on a road: four variants, 0.3 s apart ----------------
def steps():
    D = 1.2; y = np.zeros(int(D*SR))
    for v in range(4):
        m = int(0.16*SR); tt = np.arange(m)/SR
        heel = np.sin(2*np.pi*(95+8*v)*tt)*np.exp(-tt/0.022)*0.8 + filt(white(m), 'lp', 500)*np.exp(-tt/0.015)*0.6
        grit = filt(white(m), 'hp', 1800)*np.exp(-tt/0.03)*(0.5+0.5*(rng.random(m) > 0.7))*0.25
        toe = np.zeros(m); toe[int(0.035*SR):] = (filt(white(m), 'bp', (300, 2500))*np.exp(-tt/0.012))[:m-int(0.035*SR)]*0.35
        add(y, heel+grit+toe, v*0.3)
    write('steps', reverb(y, 0.35, 0.08))

# ---------------- score: a warm keys + strings bed, and a soft pulse stem, both 48 s ----------------
def mtof(m): return 440*2**((m-69)/12)
def table_osc(freq, dur, harmonics):
    N = 4096; ph = np.arange(N)/N
    tab = sum(a*np.sin(2*np.pi*h*ph) for h, a in harmonics)
    n = int(dur*SR); idx = (np.arange(n)*freq/SR*N) % N
    return np.interp(idx, np.arange(N), tab)
def strings(m, dur, vel=1.0):
    f = mtof(m); hs = [(h, 1/h) for h in range(1, int(7000/f)+1)]
    x = sum(table_osc(f*2**(d/1200), dur, hs)*(1/5) for d in (-9, -4, 0, 4, 9))
    t = np.arange(len(x))/SR
    env = np.clip(t/0.9, 0, 1)**1.5*np.clip((dur-t)/1.4, 0, 1)
    return filt(x*env*vel, 'lp', 1700, 2)
def keys(m, dur, vel=1.0):
    f = mtof(m); n = int(dur*SR); t = np.arange(n)/SR; x = np.zeros(n)
    for h in range(1, 12):
        fh = f*h*np.sqrt(1+0.0004*h*h)
        if fh > 12000: break
        x += np.sin(2*np.pi*fh*t)*(1/h**1.3)*np.exp(-t*(0.9+h*0.55))
    x += filt(white(n), 'bp', (1500, 5000))*np.exp(-t/0.004)*0.05
    return x*vel*np.clip(t/0.003, 0, 1)*np.clip((dur-t)/0.05, 0, 1)
def score():
    BPM = 80; beat = 60/BPM; bar = beat*4
    prog = [[53, 57, 60, 64], [52, 55, 59, 62], [50, 53, 57, 60], [48, 52, 55, 59],
            [53, 57, 60, 64], [52, 55, 59, 62], [50, 53, 57, 60], [43, 50, 53, 57]]
    bars = 16; D = bars*bar; X = 3.0; n = int((D+X)*SR)
    soft = [np.zeros(n), np.zeros(n)]; pulse = np.zeros(n)
    def put(buf, x, at, pan=0.0):
        if isinstance(buf, list):
            add(buf[0], x*np.cos((pan+1)*np.pi/4), at); add(buf[1], x*np.sin((pan+1)*np.pi/4), at)
        else: add(buf, x, at)
    arp = [0, 1, 2, 3, 2, 1, 2, 3]
    for b in range(bars):
        ch = prog[b % 8]; at0 = b*bar
        for i, m in enumerate(ch):
            put(soft, strings(m, bar+1.6, 0.075), at0, pan=(i-1.5)*0.35)
        # keys: gentle eighth-note figure, an octave up; second time round it climbs higher
        up = 12 if b < 8 else 24
        for s in range(8):
            if b >= 8 and s in (5, 7): continue
            m = ch[arp[s]] + up
            vel = (0.55 if s % 2 else 0.8)*rng.uniform(0.85, 1.0)
            put(soft, keys(m, 2.4, vel*(0.2 if b < 8 else 0.15)), at0 + s*beat/2 + rng.normal(0, 0.006), pan=rng.uniform(-0.4, 0.4))
        # bass on 1 and 3
        for s in (0, 2):
            m = ch[0]-12 if ch[0] > 45 else ch[0]
            tt = t_(beat*2); bs = (np.sin(2*np.pi*mtof(m)*tt)+0.25*np.sin(4*np.pi*mtof(m)*tt))*np.exp(-tt/0.9)*np.clip(tt/0.01, 0, 1)
            put(pulse, bs*0.32, at0+s*beat)
        # soft kit: kick, brushed snare, shaker
        for s in (0, 2.5):
            tt = t_(0.35); kk = np.sin(2*np.pi*(62*tt-30*tt*tt))*np.exp(-tt/0.09)
            put(pulse, kk*0.55, at0+s*beat)
        for s in (1, 3):
            tt = t_(0.25); sn = filt(white(len(tt)), 'bp', (900, 5000))*np.exp(-tt/0.07)
            put(pulse, sn*0.12, at0+s*beat)
        for s in range(16):
            tt = t_(0.06); sh = filt(white(len(tt)), 'hp', 6000)*np.exp(-tt/0.018)
            put(pulse, sh*(0.05 if s % 2 else 0.08), at0+s*beat/4 + (0.03 if s % 2 else 0))
    hL, hR = ir(2.6, stereo=True, damp=5500, pre=0.02)
    wetL = signal.fftconvolve(soft[0]+soft[1]*0.3, hL)[:n]; wetR = signal.fftconvolve(soft[1]+soft[0]*0.3, hR)[:n]
    L = soft[0]*0.8 + wetL*0.45; R = soft[1]*0.8 + wetR*0.45
    L, R = loopify(L, X), loopify(R, X)
    pulse = loopify(reverb(pulse, 0.8, 0.15), X)
    write('score', L, peak=0.8, stereo=R); write('pulse', pulse, peak=0.8)
    LENS['score'] = LENS['pulse'] = int(D*SR)


# ---------------- intro: a cinematic riser and the impact when the comic slams in ----------------
def riser():
    D = 7.5; n = int(D*SR); t = np.arange(n)/SR; y = np.zeros(n); ramp = (t/D)**2.2
    for base in (55, 82.4, 110, 164.8):
        f = base*(1+ramp*1.0)
        ph = 2*np.pi*np.cumsum(f)/SR
        y += sum(np.sin(ph*h + h*0.7)/h**1.2 for h in range(1, 9))*0.18
    y = shape(y, lambda tc, f: lp_curve(f, 300+5200*np.clip(tc/D, 0, 1)**2, 2))
    sw = shape(white(n), lambda tc, f: np.exp(-((np.log(np.maximum(f, 20))-np.log(400+5000*np.clip(tc/D, 0, 1)**1.6))/0.9)**2))*ramp*0.9
    y = (y + sw)*np.clip(t/1.0, 0, 1)*np.clip((D-t)/0.06, 0, 1)
    y = reverb(y, 2.2, 0.3, damp=6000)
    write('riser', y)
def boom():
    D = 4.0; n = int(D*SR); t = np.arange(n)/SR; y = np.zeros(n)
    sub = np.sin(2*np.pi*(58*t - 9*t*t))*np.exp(-t/0.9)*(t < 3.5); y += sub*0.9
    hit = shape(white(n)*np.exp(-t/0.12), lambda tc, f: lp_curve(f, 2500, 2)*hp_curve(f, 40)); y += hit*0.7
    crack = filt(white(int(0.03*SR)), 'hp', 2500)*np.exp(-np.arange(int(0.03*SR))/SR/0.006); add(y, crack*0.5, 0)
    y = reverb(y, 3.0, 0.4, damp=3500)
    y *= np.clip((D-t)/0.4, 0, 1)
    write('boom', y)

for fn in [splash, under, waves, wind, fire, night, shutter, chute, whoosh, steps, score, riser, boom]:
    fn()
json.dump(LENS, open(os.path.join(OUT, 'lens.json'), 'w'))
print(LENS)
