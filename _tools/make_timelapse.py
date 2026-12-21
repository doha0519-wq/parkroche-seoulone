"""대문 배경 타임랩스: 공식 3D 조감도 CG(svis1) 한 장으로 낮 → 해질녘 → 야경 + 창문 불빛이 하나씩 켜지는 영상.
출력: media/hero-tl.mp4 (1600x800), media/hero-tl-m.mp4 (540x960), 무음 + 모바일 포스터 media/hero-poster-m.jpg(영상 첫 장면).
실행: python3 _tools/make_timelapse.py  (numpy, Pillow, ffmpeg 필요)"""
import os, subprocess
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, '_research', 'official_img', 'svis1.jpg')
FPS, SEC = 24, 10
N = FPS * SEC

src = Image.open(SRC).convert('RGB')
W, H = src.size  # 1920x960
base = np.asarray(src).astype(np.float32) / 255

# 불빛(창문·가로등) 찾기: 밝고 따뜻한 색
r, g, b = base[..., 0], base[..., 1], base[..., 2]
lum = 0.299 * r + 0.587 * g + 0.114 * b
warm = np.clip((r - b - 0.08) * 4, 0, 1) * np.clip((lum - 0.35) * 3, 0, 1)
warm_img = Image.fromarray((warm * 255).astype(np.uint8))
light = np.asarray(warm_img.filter(ImageFilter.GaussianBlur(0.8))).astype(np.float32) / 255

# 건물 유리창: 스카이라인 아래(하늘 제외) 건물 면에서 주변보다 어두운 유리 부분 → 밤에 일부를 따뜻한 불빛으로 켬
L = Image.fromarray((lum * 255).astype(np.uint8))
m1 = np.asarray(L.filter(ImageFilter.BoxBlur(2))).astype(np.float32) / 255
m2 = np.asarray(Image.fromarray((lum * lum * 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(2))).astype(np.float32) / 255
tex = np.sqrt(np.clip(m2 - m1 * m1, 0, 1))
texb = np.asarray(Image.fromarray(np.clip(tex * 255 * 4, 0, 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(12))).astype(np.float32) / 255
hz = int(H * 0.74)
bld = np.zeros((H, W), np.float32)
for x in range(W):                       # 위에서 내려오며 처음 촘촘한 무늬가 나오는 곳 = 스카이라인
    col = np.nonzero(texb[:hz, x] > 0.22)[0]
    if len(col):
        bld[col[0] + 2:hz, x] = 1
bld = np.asarray(Image.fromarray((bld * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(9))).astype(np.float32) / 255
local = np.asarray(L.filter(ImageFilter.BoxBlur(5))).astype(np.float32) / 255
glass = np.clip((local - lum - 0.015) * 14, 0, 1) * np.clip((0.55 - lum) * 6, 0, 1)
win_rng = np.random.default_rng(11)
win_on = np.kron((win_rng.random((H // 7 + 1, W // 5 + 1)) < 0.24).astype(np.float32), np.ones((7, 5), np.float32))[:H, :W]
win = np.asarray(Image.fromarray((glass * bld * win_on * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))).astype(np.float32) / 255
light = np.maximum(light, win * 0.55)
glow = np.asarray(Image.fromarray((light * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10))).astype(np.float32) / 255

# 창문 단위(8px 블록)로 켜지는 순서를 무작위로
rng = np.random.default_rng(7)
blocks = rng.random((H // 8 + 1, W // 8 + 1)).astype(np.float32)
order = np.kron(blocks, np.ones((8, 8), np.float32))[:H, :W]
# 하늘 영역(위쪽)일수록 1에 가까운 세로 그라데이션
ys = np.linspace(0, 1, H, dtype=np.float32)[:, None]
sky = np.clip((0.55 - ys) / 0.55, 0, 1)[..., None]


def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def grade(t):
    """t: 0(낮)~1(밤). 해질녘(원본)은 약 0.45."""
    day = base * 1.18 + 0.03
    day = day * np.array([0.97, 1.0, 1.06], np.float32)         # 맑은 낮: 약간 푸른 톤
    day = day * (1 - sky * 0.15) + sky * 0.15 * np.array([0.62, 0.78, 0.95], np.float32)
    dusk = base * np.array([1.04, 1.0, 0.96], np.float32)       # 원본 해질녘
    night = base * 0.34 * np.array([0.72, 0.82, 1.15], np.float32)  # 푸른 밤
    if t < 0.45:
        k = smooth(t / 0.45)
        img = day * (1 - k) + dusk * k
    else:
        k = smooth((t - 0.45) / 0.55)
        img = dusk * (1 - k) + night * k
    # 불빛: 해질녘부터 하나씩 켜짐
    on_prog = smooth((t - 0.3) / 0.6)
    on = (order < on_prog).astype(np.float32)
    lit = light * on
    strength = 0.15 + 0.85 * smooth((t - 0.35) / 0.65)
    add = (lit[..., None] * np.array([1.0, 0.78, 0.45], np.float32) * 1.05
           + (glow * on_prog)[..., None] * np.array([1.0, 0.65, 0.3], np.float32) * 0.55) * strength
    return np.clip(img + add, 0, 1)


def render(path, ow, oh, cx0, cx1, z0, z1, poster=None):
    """cx: 자를 중심 x(원본 비율), z: 확대(1=원본 높이 전체)."""
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{ow}x{oh}',
           '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '26' if ow > 1000 else '27',
           '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-an', path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(N):
        u = i / (N - 1)
        t = u  # 시간대 진행
        e = smooth(u)
        z = z0 + (z1 - z0) * e
        ch = H / z
        cw = ch * ow / oh
        cx = (cx0 + (cx1 - cx0) * e) * W
        cy = H * 0.5 - (H - ch) * 0.15 * e      # 살짝 올려다보는 느낌
        x0 = min(max(cx - cw / 2, 0), W - cw)
        y0 = min(max(cy - ch / 2, 0), H - ch)
        frame = Image.fromarray((grade(t) * 255).astype(np.uint8))
        frame = frame.resize((ow, oh), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))
        if i == 0 and poster:
            q = 70
            while True:
                frame.resize((450, 800), Image.LANCZOS).save(poster, quality=q, optimize=True, progressive=True)
                if os.path.getsize(poster) <= 68 * 1024 or q <= 50:
                    break
                q -= 4
        p.stdin.write(frame.tobytes())
    p.stdin.close()
    p.wait()
    print(path, os.path.getsize(path) // 1024, 'KB')


if __name__ == '__main__':
    out = os.path.join(ROOT, 'media')
    import sys
    only = sys.argv[1] if len(sys.argv) > 1 else ''
    if only in ('', 'pc'):
        render(os.path.join(out, 'hero-tl.mp4'), 1600, 800, 0.50, 0.53, 1.0, 1.12)
    if only in ('', 'm'):
        render(os.path.join(out, 'hero-tl-m.mp4'), 540, 960, 0.50, 0.52, 1.0, 1.10, poster=os.path.join(out, 'hero-poster-m.jpg'))
