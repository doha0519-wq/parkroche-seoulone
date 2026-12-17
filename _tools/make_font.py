"""사이트에 실제로 쓰인 글자만 담은 Pretendard 한 파일(fonts/pretendard-pr.woff2)을 만든다.
build.py 끝에서 자동 실행된다(fontTools·brotli 필요: pip install fonttools brotli).
원본: _tools/PretendardVariable.woff2 (Pretendard 1.3.9, SIL Open Font License 1.1)"""
import glob, os
from fontTools import subset

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def make():
    chars = set()
    for f in glob.glob(os.path.join(ROOT, '*.html')) + [os.path.join(ROOT, 'js', 'main.js'), os.path.join(ROOT, 'css', 'style.css')]:
        chars |= set(open(f, encoding='utf-8').read())
    chars |= set(chr(c) for c in range(0x20, 0x7F))           # 영문·숫자·기호 전체
    chars |= set('·…“”‘’–—→←↑↓×㎡○●■□▶▷◀✓✔※⋯원만억천')
    chars = {c for c in chars if ord(c) >= 0x20}
    opt = subset.Options()
    opt.flavor = 'woff2'
    opt.layout_features = ['*']
    opt.name_IDs = ['*']
    opt.notdef_outline = True
    font = subset.load_font(os.path.join(ROOT, '_tools', 'PretendardVariable.woff2'), opt)
    s = subset.Subsetter(opt)
    s.populate(text=''.join(sorted(chars)))
    s.subset(font)
    out = os.path.join(ROOT, 'fonts', 'pretendard-pr.woff2')
    subset.save_font(font, out, opt)
    print('font subset', len(chars), 'chars', os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__':
    make()
