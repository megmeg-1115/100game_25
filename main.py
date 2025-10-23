# main.py
import pygame

# --------------------------
# 設定
# --------------------------
WIDTH, HEIGHT = 900, 540
FPS = 60
BAR_MARGIN_X = 80
BAR_TOPS = [170, 260, 350]   # 3本の位置
BAR_HEIGHT = 14
TARGET_VALUE = 100.0
SPEEDS = [120.0, 150.0, 180.0]  # 各バーのスピード（順に速く）

# パステルカラー設定
BG_COLOR = (248, 247, 252)
BAR_COLOR = (232, 230, 244)
TARGET_LINE = (150, 150, 255)
MARKER_ACTIVE = (255, 190, 190)
MARKER_STOPPED = (190, 190, 190)
TEXT_MAIN = (50, 55, 70)
TEXT_SUB = (130, 130, 145)

def jp_font(size):
    path = pygame.font.match_font('meiryo,ms gothic,arial unicode ms')
    return pygame.font.Font(path, size)

def clamp(v, lo, hi):
    return max(lo, min(hi, v))

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("タイミングストップ（3本アベレージ）")
    clock = pygame.time.Clock()

    TITLE = jp_font(28)
    FONT = jp_font(20)
    SMALL = jp_font(16)

    # --------------------------
    # ゲーム状態変数
    # --------------------------
    state = "title"
    values = [0.0, 0.0, 0.0]
    dirs = [+1, +1, +1]
    stopped = [False, False, False]
    active_idx = 0
    last_stops = None
    last_avg = None
    last_diff = None
    best_diff = None
    rank = ""

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0

        # --------------------------
        # イベント処理
        # --------------------------
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False
            elif e.type == pygame.KEYDOWN:
                if state == "title":
                    if e.key == pygame.K_SPACE:
                        # ゲーム開始
                        state = "playing"
                        values = [0.0, 0.0, 0.0]
                        dirs = [+1, +1, +1]
                        stopped = [False, False, False]
                        active_idx = 0
                        last_stops = None
                        last_avg = None
                        last_diff = None
                elif state == "playing":
                    if e.key == pygame.K_SPACE:
                        if not stopped[active_idx]:
                            stopped[active_idx] = True
                            # 次のバーへ
                            active_idx += 1
                            if active_idx >= 3:
                                # 全部止めたら結果へ
                                state = "result"
                                last_stops = [round(v) for v in values]
                                last_avg = sum(values) / 3.0
                                last_diff = abs(TARGET_VALUE - last_avg)
                                if best_diff is None or last_diff < best_diff:
                                    best_diff = last_diff
                                d = last_diff
                                if d <= 1.0:
                                    rank = "PERFECT!"
                                elif d <= 3.0:
                                    rank = "GREAT!"
                                elif d <= 6.0:
                                    rank = "GOOD"
                                else:
                                    rank = "RETRY"
                elif state == "result":
                    if e.key in (pygame.K_r, pygame.K_SPACE):
                        state = "playing"
                        values = [0.0, 0.0, 0.0]
                        dirs = [+1, +1, +1]
                        stopped = [False, False, False]
                        active_idx = 0
                        last_stops = None
                        last_avg = None
                        last_diff = None

        # --------------------------
        # 更新処理
        # --------------------------
        if state == "playing":
            i = active_idx
            if i < 3 and not stopped[i]:
                values[i] += dirs[i] * SPEEDS[i] * dt
                if values[i] > TARGET_VALUE:
                    over = values[i] - TARGET_VALUE
                    values[i] = TARGET_VALUE - over
                    dirs[i] = -1
                elif values[i] < 0.0:
                    under = -values[i]
                    values[i] = 0.0 + under
                    dirs[i] = +1
                values[i] = clamp(values[i], 0.0, TARGET_VALUE)

        # --------------------------
        # 描画
        # --------------------------
        screen.fill(BG_COLOR)

        title = TITLE.render("タイミングストップ（3本アベレージ）", True, TEXT_MAIN)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 24))

        bar_left = BAR_MARGIN_X
        bar_right = WIDTH - BAR_MARGIN_X
        bar_width = bar_right - bar_left

        # 各バーの描画
        for idx, top in enumerate(BAR_TOPS):
            # 背景バー
            pygame.draw.rect(
                screen, BAR_COLOR,
                pygame.Rect(bar_left, top, bar_width, BAR_HEIGHT),
                border_radius=6
            )
            # 右端ライン（100の位置）
            pygame.draw.line(
                screen, TARGET_LINE,
                (bar_right, top - 6), (bar_right, top + BAR_HEIGHT + 6), 2
            )
            # マーカー位置
            x = bar_left + (values[idx] / TARGET_VALUE) * bar_width
            if stopped[idx]:
                color = MARKER_STOPPED
            elif idx == active_idx:
                color = MARKER_ACTIVE
            else:
                color = (255, 210, 210)
            pygame.draw.rect(
                screen, color,
                pygame.Rect(x - 6, top - 6, 12, BAR_HEIGHT + 12),
                border_radius=6
            )

            # 数値ラベル
            txt = SMALL.render(f"{idx+1}本目: {int(round(values[idx]))}", True, TEXT_MAIN)
            screen.blit(txt, (bar_left, top + 26))

        # 状態に応じた表示
        if state == "title":
            msg1 = FONT.render("スペースで開始。3本の平均が100に近いほど高評価。", True, TEXT_MAIN)
            msg2 = SMALL.render("右端が100。往復で動きます。", True, TEXT_SUB)
            screen.blit(msg1, (WIDTH//2 - msg1.get_width()//2, 80))
            screen.blit(msg2, (WIDTH//2 - msg2.get_width()//2, 104))

        elif state == "playing":
            tip = SMALL.render("スペースで現在のバーをストップ", True, TEXT_SUB)
            screen.blit(tip, (WIDTH//2 - tip.get_width()//2, 120))

        elif state == "result":
            r1 = TITLE.render(rank, True, (80, 180, 100) if rank != "RETRY" else (220, 80, 80))
            avg_txt = FONT.render(f"平均値: {last_avg:.1f}", True, TEXT_MAIN)
            diff_txt = FONT.render(f"100との差: {last_diff:.1f}", True, TEXT_MAIN)
            stops_txt = SMALL.render(f"止めた値: {last_stops[0]}, {last_stops[1]}, {last_stops[2]}", True, TEXT_SUB)
            info = SMALL.render("R または スペース で再挑戦", True, TEXT_SUB)

            screen.blit(r1, (WIDTH//2 - r1.get_width()//2, 140))
            screen.blit(avg_txt, (WIDTH//2 - avg_txt.get_width()//2, 180))
            screen.blit(diff_txt, (WIDTH//2 - diff_txt.get_width()//2, 208))
            screen.blit(stops_txt, (WIDTH//2 - stops_txt.get_width()//2, 236))
            screen.blit(info, (WIDTH//2 - info.get_width()//2, 266))

            if best_diff is not None:
                best_txt = SMALL.render(f"自己ベスト差: {best_diff:.1f}", True, (100, 110, 130))
                screen.blit(best_txt, (bar_left, BAR_TOPS[-1] + 58))

        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()
