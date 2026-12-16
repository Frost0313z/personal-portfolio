"""역량 칸 아이콘(48×44 도트)을 만든다.

돌리는 법: python tools/skill_icons.py [출력 폴더]   (기본: images/)

규칙
- 색은 사이트 팔레트(넷마블 노랑 · 갈색)와 포인트 빨강 하나만 쓴다.
- 빛은 오른쪽 위에서 온다(점 무대 js/stage.js 와 같은 방향).
  면마다 위 · 오른쪽 가장자리는 한 단계 밝게, 아래 · 왼쪽 가장자리는 한 단계 어둡게.
- 바깥 윤곽은 진한 갈색 한 줄. 겹친 물체 사이는 ring=True 로 윤곽을 한 줄 넣는다.
- 그림마다 실제 경험을 가리킨다: 게임 패드 · WBS 일정표(게임톤) · 터미널과 대화(Claude Code) · 계단과 깃발(비전공 → 개발).
"""
import sys
from pathlib import Path

from PIL import Image

W, H = 48, 44
OUTLINE = (46, 28, 23)


def rgb(code):
    return tuple(int(code[i:i + 2], 16) for i in (1, 3, 5))


def ramp(shade, base, light):
    return rgb(shade), rgb(base), rgb(light)


YELLOW = ramp('#e0a400', '#ffc90d', '#ffe680')
AMBER = ramp('#a8701f', '#d39a3a', '#efc070')
BROWN = ramp('#3d2620', '#543727', '#7a5440')
CREAM = ramp('#ecd9ad', '#fff3d6', '#fffbf0')
RED = ramp('#9e3b2a', '#c8553d', '#e07a5f')
SCREEN = ramp('#45291f', '#4f3127', '#5d3b2f')
TAN = ramp('#e8d4a8', '#e8d4a8', '#e8d4a8')
INK = (OUTLINE, OUTLINE, OUTLINE)


# ---------- 모양 ----------
def rect(x0, y0, x1, y1):
    return {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}


def rrect(x0, y0, x1, y1, r):
    """모서리를 r 칸 깎은 사각형"""
    cells = rect(x0, y0, x1, y1)
    for i in range(r):
        cut = r - i
        for x in range(cut):
            for y in (y0 + i, y1 - i):
                cells.discard((x0 + x, y))
                cells.discard((x1 - x, y))
    return cells


def disc(cx, cy, r):
    return {(x, y) for x in range(cx - r, cx + r + 1) for y in range(cy - r, cy + r + 1)
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r + r * 0.8}


def rows(*spans):
    """(y, x0, x1) 줄 목록으로 모양을 만든다"""
    return {(x, y) for y, x0, x1 in spans for x in range(x0, x1 + 1)}


def grow(cells):
    return cells | {(x + dx, y + dy) for x, y in cells for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))}


class Icon:
    def __init__(self):
        self.cell = {}
        self.looks = []

    def paint(self, cells, colors, flat=False, ring=False):
        if ring:  # 겹친 물체 둘레에 윤곽 한 줄
            self.paint(grow(cells) - cells, INK, flat=True)
        self.looks.append((colors, flat))
        for xy in cells:
            if 0 <= xy[0] < W and 0 <= xy[1] < H:
                self.cell[xy] = len(self.looks) - 1
        return self

    def erase(self, cells):
        for xy in cells:
            self.cell.pop(xy, None)
        return self

    def render(self):
        image = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        px = image.load()
        at = self.cell.get
        flat_ids = {i for i, (_, flat) in enumerate(self.looks) if flat}

        def same(xy, here):  # 납작한 무늬는 밑면과 같은 면으로 친다
            other = at(xy)
            return other == here or (other in flat_ids and other is not None)
        for y in range(H):
            for x in range(W):
                here = at((x, y))
                if here is None:
                    if any(at((x + dx, y + dy)) is not None for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                        px[x, y] = OUTLINE + (255,)
                    continue
                (shade, base, light), flat = self.looks[here]
                if flat:
                    color = base
                elif not same((x, y + 1), here) or not same((x - 1, y), here):
                    color = shade
                elif not same((x, y - 1), here) or not same((x + 1, y), here):
                    color = light
                else:
                    color = base
                px[x, y] = color + (255,)
        return image


# ---------- 그림 ----------
def game():
    """게임 이해 — 게임 패드"""
    icon = Icon()
    icon.paint(rrect(8, 10, 17, 14, 1), AMBER).paint(rrect(30, 10, 39, 14, 1), AMBER)  # 어깨 단추
    icon.paint(rrect(5, 13, 42, 28, 4) | disc(11, 29, 6) | disc(36, 29, 6), YELLOW)
    icon.paint(rect(8, 19, 16, 21) | rect(11, 16, 13, 24), BROWN, flat=True)  # 십자 키
    icon.paint(rect(34, 15, 36, 17), RED, flat=True)
    for x, y in ((31, 19), (37, 19), (34, 23)):
        icon.paint(rect(x, y, x + 2, y + 2), BROWN, flat=True)
    icon.paint(rect(20, 17, 21, 17), BROWN, flat=True).paint(rect(26, 17, 27, 17), BROWN, flat=True)
    return icon


def data():
    """분석 · 소통 — 게임톤에서 짠 WBS 일정표"""
    icon = Icon()
    icon.paint(rrect(6, 6, 41, 42, 2), BROWN)  # 받침판
    icon.paint(rect(9, 10, 38, 39), CREAM)  # 종이
    icon.paint(rrect(18, 3, 29, 9, 1), YELLOW, ring=True).erase(rect(22, 5, 25, 6))  # 집게
    bars = ((17, 25, YELLOW), (21, 30, AMBER), (26, 34, YELLOW), (29, 36, AMBER))
    for row, (x0, x1, color) in enumerate(bars):
        y = 13 + row * 5
        icon.paint(rect(11, y + 1, 14, y + 1), TAN, flat=True)  # 할 일 이름
        icon.paint(rect(x0, y, x1, y + 2), color)
    icon.paint(rect(11, 34, 14, 34), TAN, flat=True)
    icon.paint(rows((32, 34, 34), (33, 33, 35), (34, 32, 36), (35, 33, 35), (36, 34, 34)), RED, flat=True)  # 출시 마일스톤
    return icon


def ai():
    """AI 활용 — Claude Code 터미널과 대화 말풍선"""
    icon = Icon()
    icon.paint(rrect(2, 5, 39, 34, 2), BROWN)  # 창
    icon.paint(rect(4, 10, 37, 32), SCREEN, flat=True)
    for x, color in ((5, RED), (8, YELLOW), (11, CREAM)):
        icon.paint(rect(x, 7, x + 1, 8), color, flat=True)
    chevron = lambda y: rows((y, 7, 7), (y + 1, 8, 8), (y + 2, 9, 9), (y + 3, 8, 8), (y + 4, 7, 7))
    icon.paint(chevron(13), YELLOW, flat=True).paint(rect(12, 15, 25, 15), CREAM, flat=True)
    icon.paint(rect(7, 20, 28, 20), AMBER, flat=True).paint(rect(7, 23, 21, 23), AMBER, flat=True)
    icon.paint(chevron(26), YELLOW, flat=True).paint(rect(12, 27, 14, 29), YELLOW, flat=True)  # 깜박이는 커서
    bubble = rrect(26, 24, 45, 37, 3) | rows((38, 30, 33), (39, 30, 31), (40, 30, 30))
    icon.paint(bubble, CREAM, ring=True)
    for x in (31, 35, 39):
        icon.paint(rect(x, 30, x + 1, 31), BROWN, flat=True)
    return icon


def web():
    """빠른 학습 — 차곡차곡 쌓은 책(C# · Unity · JavaScript ...)과 책갈피"""
    icon = Icon()
    books = ((6, 33, 41, 40, BROWN), (9, 25, 39, 32, AMBER), (7, 17, 37, 24, YELLOW), (11, 10, 33, 16, RED))
    for x0, y0, x1, y1, cover in books:
        icon.paint(rect(x0, y0, x1, y1), cover)
        icon.paint(rect(x1 - 6, y0 + 1, x1 - 1, y1 - 1), CREAM)  # 책장
        for y in range(y0 + 2, y1 - 1, 2):
            icon.paint(rect(x1 - 6, y, x1 - 2, y), TAN, flat=True)
        icon.paint(rect(x0 + 3, y0 + 3, x0 + 10, y0 + 3), CREAM, flat=True)  # 책등 글씨 자리
    icon.paint(rect(22, 24, 23, 30) | rows((31, 22, 22)), RED, flat=True)  # 맨 위 책에서 늘어뜨린 책갈피
    return icon


ICONS = {'game': game, 'data': data, 'ai': ai, 'web': web}

if __name__ == '__main__':
    out = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent.parent / 'images')
    out.mkdir(parents=True, exist_ok=True)
    for name, make in ICONS.items():
        make().render().save(out / f'skill-{name}.png')
        print(out / f'skill-{name}.png')
