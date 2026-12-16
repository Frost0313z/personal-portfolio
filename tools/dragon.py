"""초록 용(tools/dragon-green.png)을 사이트 색 노랑 용으로 바꿔 세 그림을 만든다.

돌리는 법: python tools/dragon.py
만드는 것
- images/dragon.png   첫 화면 용 (34×35, 점 자리는 원본 그대로라 js/stage.js 의 입 위치 MOUTH 도 그대로)
- images/favicon.png  브라우저 탭 아이콘 (용을 5배로 키워 180×180 가운데)
- images/profile.webp 소개 칸 그림 (갈색 바탕에서 불을 뿜는 용, 한 점 = 10px)
규칙: 모양은 바꾸지 않고 색만 바꾼다. 빛은 오른쪽 위에서 와서, 몸통 중 위나 오른쪽이 윤곽인 칸에 한 점 빛.
"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).parent.parent
rgb = lambda code: tuple(int(code[i:i + 2], 16) for i in (1, 3, 5))

LINE, BODY = (27, 32, 38), (110, 152, 66)
RECOLOR = {  # 원본 색 → 새 색
    LINE: rgb('#2e1c17'),
    BODY: rgb('#ffc90d'),
    (66, 104, 52): rgb('#d39a3a'),   # 몸 그늘
    (226, 196, 122): rgb('#fff3d6'),  # 배
    (176, 160, 84): rgb('#ecd9ad'),   # 배 줄무늬
}
LIGHT = rgb('#ffe680')


def gold_dragon():
    src = Image.open(ROOT / 'tools' / 'dragon-green.png').convert('RGBA')
    w, h = src.size
    s = src.load()
    out = Image.new('RGBA', (w, h))
    px = out.load()
    for y in range(h):
        for x in range(w):
            color = s[x, y]
            if color[3] == 0:
                continue
            new = RECOLOR[color[:3]]
            if color[:3] == BODY and any(0 <= x + dx < w and 0 <= y + dy < h and s[x + dx, y + dy][:3] == LINE
                                         for dx, dy in ((0, -1), (1, 0))):
                new = LIGHT
            px[x, y] = new + (255,)
    return out


def favicon(dragon):
    icon = Image.new('RGBA', (180, 180))
    big = dragon.resize((dragon.width * 5, dragon.height * 5), Image.NEAREST)
    icon.paste(big, (5, 5))
    return icon


def profile(dragon):
    """46×46 칸에 그려 10배로 키운다"""
    grid = Image.new('RGBA', (46, 46), rgb('#543727') + (255,))
    px = grid.load()
    for x in range(5, 39):  # 발밑 그림자
        px[x, 41] = rgb('#3d2620') + (255,)
    grid.alpha_composite(dragon, (4, 6))
    red, yellow, light = rgb('#c8553d'), rgb('#ffc90d'), rgb('#ffe680')
    mouth_y = 6 + 14  # 원본 입 높이(stage.js MOUTH.y = 14/35)
    for x in range(4 + 27, 46):  # 벌린 입 안쪽에서 시작해 오른쪽으로 넓어지는 불
        reach = 1 + (x - 31) // 3
        for dy in range(-reach, reach + 1):
            if dragon.getpixel((x - 4, mouth_y + dy - 6))[3] if x - 4 < dragon.width else 0:
                continue  # 용의 이빨 · 턱은 덮지 않는다
            edge = abs(dy)
            px[x, mouth_y + dy] = (red if edge == reach else yellow if edge > reach // 2 else light) + (255,)
    for x, y in ((40, 15), (43, 13), (44, 27)):  # 튄 불티
        px[x, y] = yellow + (255,)
    return grid.resize((460, 460), Image.NEAREST).convert('RGB')


if __name__ == '__main__':
    dragon = gold_dragon()
    dragon.save(ROOT / 'images' / 'dragon.png')
    favicon(dragon).save(ROOT / 'images' / 'favicon.png')
    profile(dragon).save(ROOT / 'images' / 'profile.webp', lossless=True)
    print('images/dragon.png, images/favicon.png, images/profile.webp')
