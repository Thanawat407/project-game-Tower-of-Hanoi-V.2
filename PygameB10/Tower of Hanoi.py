import pygame
import time

# 1. ตั้งค่าเริ่มต้น
pygame.init()
WIDTH, HEIGHT = 900, 750
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Tower of Hanoi: Deluxe Edition")

# สี
WHITE, BLACK, GRAY = (248, 249, 250), (33, 37, 41), (173, 181, 189)
RED, GREEN, BLUE = (230, 57, 70), (42, 157, 143), (29, 53, 87)
GOLD = (255, 215, 0)
DISK_COLORS = [(69, 123, 157), (168, 218, 220), (140, 200, 180), (231, 111, 81), (244, 162, 97), (233, 196, 106), (38, 70, 83)]

# ฟอนต์
font_title = pygame.font.SysFont("Tahoma", 50, bold=True)
font_ui = pygame.font.SysFont("Tahoma", 22, bold=True)
font_manual = pygame.font.SysFont("Tahoma", 20, bold=True)
font_emoji = pygame.font.SysFont("Segoe UI Symbol", 35)

# ข้อมูลเกม
coins = 0
hint_cost = 50
num_disks = 5 
towers = []
selected_disk, source_tower, moves, state = None, None, 0, "MENU"
start_ticks = 0
paused_ticks = 0 
show_manual = False

def init_game(n):
    global towers, num_disks, moves, start_ticks, selected_disk, paused_ticks
    num_disks = n
    towers = [[i for i in range(num_disks, 0, -1)], [], []]
    moves = 0
    selected_disk = None
    start_ticks = pygame.time.get_ticks()
    paused_ticks = 0

def draw_button(text, x, y, w, h, color, hover_color, text_color=WHITE):
    mouse = pygame.mouse.get_pos()
    click = pygame.mouse.get_pressed()
    is_hover = x < mouse[0] < x + w and y < mouse[1] < y + h
    pygame.draw.rect(screen, hover_color if is_hover else color, (x, y, w, h), border_radius=12)
    txt = font_ui.render(text, True, text_color)
    screen.blit(txt, (x + (w // 2 - txt.get_width() // 2), y + (h // 2 - txt.get_height() // 2)))
    return is_hover and click[0] == 1

def draw_towers():
    pygame.draw.rect(screen, (50, 50, 50), (100, 600, 700, 25), border_radius=10)
    for i in range(3):
        x = 250 + i * 200
        pygame.draw.rect(screen, GRAY, (x - 8, 300, 16, 300), border_radius=8)
        for j, val in enumerate(towers[i]):
            w, h = 40 + (val * 25), 30
            y = 570 - (j * 35)
            pygame.draw.rect(screen, DISK_COLORS[val-1], (x - w//2, y, w, h), border_radius=6)
            txt = pygame.font.SysFont("Tahoma", 18, bold=True).render(str(val), True, WHITE if val != 2 else BLACK)
            screen.blit(txt, (x - txt.get_width()//2, y + 4))

def draw_manual_overlay():
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA); overlay.fill((0, 0, 0, 220))
    screen.blit(overlay, (0, 0))
    pygame.draw.rect(screen, WHITE, (150, 100, 600, 500), border_radius=20)
    title = font_ui.render("คู่มือการเล่น (Game Rules)", True, BLUE)
    screen.blit(title, (WIDTH//2 - title.get_width()//2, 130))
    
    rules = [
        "1. เป้าหมาย: ย้ายจานทั้งหมดไปที่เสาขวาสุด",
        "2. กฎ: ห้ามวางจานเลขมาก ทับบนจานเลขน้อย",
        "3. การควบคุม: คลิกเสาเพื่อหยิบ/วางจาน",
        "4. รางวัล: ชนะแล้วจะได้ Coins ตามจำนวนแผ่น",
        "5. ตัวช่วย: ใช้ 50 Coins เพื่อเดินลัด 1 ก้าว"
    ]
    for i, line in enumerate(rules):
        screen.blit(font_manual.render(line, True, BLACK), (200, 200 + (i * 50)))

    # แก้ไขตำแหน่งปุ่ม CLOSE ให้ต่ำลง (y=550) เพื่อไม่ให้ตำแหน่งทับกับปุ่มเลือกด่านในหน้าเมนู
    if draw_button("CLOSE", 375, 550, 150, 45, RED, (255, 100, 100)):
        return False
    return True

def main():
    global selected_disk, source_tower, moves, state, num_disks, coins, show_manual, start_ticks, paused_ticks
    running, clock = True, pygame.time.Clock()
    
    while running:
        screen.fill(WHITE)
        curr_ticks = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT: running = False
            # ตรวจสอบการคลิก: ห้ามคลิกด่านด้านหลังถ้าคู่มือเปิดอยู่ หรือเกมหยุดอยู่
            if event.type == pygame.MOUSEBUTTONDOWN and not show_manual and state != "PAUSED":
                mx, my = pygame.mouse.get_pos()
                if 20 < mx < 70 and 20 < my < 70: show_manual = True
                elif state == "MENU":
                    # ตรวจสอบการเลือกด่านในหน้าเมนู
                    for i in range(3, 8):
                        if 350 < mx < 550 and 270 + (i-3)*55 < my < 315 + (i-3)*55:
                            init_game(i); state = "PLAYING"; time.sleep(0.2)
                    if 350 < mx < 550 and 600 < my < 650: running = False

                elif state == "PLAYING":
                    t_idx = (mx - 150) // 200
                    if 0 <= t_idx <= 2 and my > 150:
                        if selected_disk is None:
                            if towers[t_idx]: selected_disk = towers[t_idx].pop(); source_tower = t_idx
                        else:
                            if not towers[t_idx] or towers[t_idx][-1] > selected_disk:
                                towers[t_idx].append(selected_disk); selected_disk = None; moves += 1
                                if len(towers[2]) == num_disks: coins += num_disks * 20; state = "WIN"
                            else: towers[source_tower].append(selected_disk); selected_disk = None

        # แสดงไอคอนคู่มือ
        pygame.draw.rect(screen, BLUE, (20, 20, 50, 50), border_radius=10)
        screen.blit(font_emoji.render("📖", True, WHITE), (25, 20))

        if state == "MENU":
            title = font_title.render("TOWER OF HANOI", True, BLUE)
            screen.blit(title, (WIDTH//2 - title.get_width()//2, 120))
            # แสดงเหรียญที่หน้าเมนู
            pygame.draw.rect(screen, BLACK, (350, 200, 200, 45), border_radius=10)
            coin_menu = font_ui.render(f"COINS: {coins}", True, GOLD)
            screen.blit(coin_menu, (450 - coin_menu.get_width()//2, 210))

            for i in range(3, 8):
                draw_button(f"{i} DISKS", 350, 270 + (i-3)*55, 200, 45, BLUE, (100, 150, 255))
            draw_button("EXIT GAME", 350, 600, 200, 50, RED, (255, 100, 100))

        elif state == "PLAYING" or state == "PAUSED" or state == "WIN":
            draw_towers()
            elapsed = (curr_ticks - start_ticks - paused_ticks) // 1000
            screen.blit(font_ui.render(f"MOVES: {moves}", True, BLACK), (730, 100))
            screen.blit(font_ui.render(f"TIME: {elapsed}s", True, BLACK), (730, 140))
            
            pygame.draw.rect(screen, BLACK, (340, 20, 220, 100), border_radius=15)
            coin_info = font_ui.render(f"COINS: {coins}", True, GOLD)
            screen.blit(coin_info, (450 - coin_info.get_width()//2, 35))
            
            if draw_button(f"HINT (-50)", 375, 70, 150, 35, GREEN if coins >= 50 else GRAY, (100, 255, 150)) and state == "PLAYING":
                if coins >= 50 and selected_disk is None:
                    coins -= 50
                    all_moves = []
                    def h_logic(n, s, t, a):
                        if n > 0: h_logic(n-1, s, a, t); all_moves.append((s, t)); h_logic(n-1, a, t, s)
                    h_logic(num_disks, 0, 2, 1)
                    for s, t in all_moves:
                        if towers[s] and (not towers[t] or towers[t][-1] > towers[s][-1]):
                            towers[t].append(towers[s].pop()); moves += 1
                            if len(towers[2]) == num_disks: state = "WIN"; coins += num_disks * 20
                            break
                    time.sleep(0.3)

            if state == "PLAYING":
                if draw_button("PAUSE", 20, 680, 120, 45, RED, (255, 100, 100)):
                    pause_start = pygame.time.get_ticks(); state = "PAUSED"; time.sleep(0.2)
            
            if state == "PAUSED":
                overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA); overlay.fill((0, 0, 0, 180))
                screen.blit(overlay, (0, 0))
                pygame.draw.rect(screen, WHITE, (300, 250, 300, 250), border_radius=20)
                screen.blit(font_ui.render("GAME PAUSED", True, BLACK), (380, 280))
                if draw_button("RESUME", 350, 340, 200, 50, GREEN, (100, 255, 150)):
                    paused_ticks += (pygame.time.get_ticks() - pause_start); state = "PLAYING"; time.sleep(0.2)
                if draw_button("EXIT TO MENU", 350, 410, 200, 50, RED, (255, 100, 100)):
                    state = "MENU"; time.sleep(0.2)

            if state == "WIN":
                overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA); overlay.fill((255, 255, 255, 210))
                screen.blit(overlay, (0, 0))
                screen.blit(font_title.render("MISSION CLEAR!", True, GREEN), (WIDTH//2 - 200, 250))
                if draw_button("CONTINUE", 375, 380, 150, 60, BLUE, (100, 150, 255)): state = "MENU"; time.sleep(0.2)

            if selected_disk and state == "PLAYING":
                mx, my = pygame.mouse.get_pos()
                dw = 40 + (selected_disk * 25)
                pygame.draw.rect(screen, DISK_COLORS[selected_disk-1], (mx-dw//2, my-15, dw, 30), border_radius=6)

        # แก้ไข: เพิ่มการหน่วงเวลา (Delay) เมื่อปิดหน้าคู่มือเพื่อป้องกันการคลิกทะลุ
        if show_manual:
            show_manual = draw_manual_overlay()
            if not show_manual: # ถ้ากดปุ่ม CLOSE (ทำให้ show_manual กลายเป็น False)
                time.sleep(0.2) # หน่วงเวลาเล็กน้อยเพื่อให้ระบบเคลียร์สถานะการคลิก

        pygame.display.flip()
        clock.tick(60)
    pygame.quit()

if __name__ == "__main__": main()