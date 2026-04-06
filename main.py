import pygame
import sys
import random
import math
from setting import *

# Import Mekanisme & NPC
from mechanism import CombatManager, SpawnManager, AIController, DungeonManager
from npc_system import VillageChief, DialogBox

# Import Karakter
from character_assassin import Assassin
from character_knight import Knight
from character_tank import Tank
from character_wizard import Wizard
from character_support import Support

# Import Lantai & Musuh
from floor_0 import Floor0  # <--- MAP DESA BARU
from floor_1 import Floor1
from enemy_floor_1 import EnemyFloor1
from floor_2 import Floor2
from enemy_floor_2 import EnemyFloor2
from floor_3 import Floor3
from enemy_floor_3 import EnemyFloor3
from floor_4 import Floor4
from enemy_floor_4 import EnemyFloor4
from floor_5 import Floor5
from enemy_floor_5 import EnemyFloor5

class Game:
    def __init__(self):
        pygame.init()
        pygame.mixer.init() # <--- INISIALISASI AUDIO
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("DUNGEON FLOOR - The Epic Journey")
        self.clock = pygame.time.Clock()
        
        self.font_title = pygame.font.SysFont("Courier New", 70, bold=True)
        self.font_menu = pygame.font.SysFont("Courier New", 35, bold=True)
        self.font_ui = pygame.font.SysFont("Courier New", 20, bold=True)
        
        # Game States
        self.state = "MENU"
        self.current_floor_idx = 0 
        self.selected_mc_index = 0
        self.camera = pygame.math.Vector2(0, 0)
        self.current_music = None # <--- TRACKER MUSIK
        self.state_timer = 0      # <--- TIMER UNTUK AUTO-RETURN
        
        self.char_classes = [Assassin, Knight, Tank, Wizard, Support]
        self.char_names = ["ASSASSIN", "KNIGHT", "TANK", "WIZARD", "SUPPORT"]
        self.char_stats = {
            "ASSASSIN": {"HP": 45, "ATK": 95, "SPD": 95, "DESC": "Cepat, damage tinggi, HP tipis."},
            "KNIGHT":   {"HP": 75, "ATK": 65, "SPD": 55, "DESC": "Ksatria seimbang untuk pemula."},
            "TANK":     {"HP": 100, "ATK": 45, "SPD": 30, "DESC": "Darah raksasa. Tahan badan paling depan."},
            "WIZARD":   {"HP": 55, "ATK": 85, "SPD": 45, "DESC": "Serangan sihir jarak jauh luas."},
            "SUPPORT":  {"HP": 65, "ATK": 35, "SPD": 65, "DESC": "Wajib ada di tim untuk healing HP."}
        }

        self.combat = CombatManager()
        self.spawn_mgr = SpawnManager()
        self.ai_ctrl = AIController(self.combat)
        self.dungeon = DungeonManager()
        self.dialog_box = DialogBox() 
        
        self.all_sprites = pygame.sprite.Group()
        self.player_team = []
        self.enemies = pygame.sprite.Group()
        self.player = None
        self.npc = None
        self.player_ref_holder = [None]

    def play_music(self, track_name):
        """Fungsi pintar untuk memutar musik tanpa memicu error jika file tidak ada"""
        if self.current_music == track_name:
            return # Jangan putar ulang jika musik yang sama sedang main
        
        self.current_music = track_name
        try:
            pygame.mixer.music.load(track_name)
            pygame.mixer.music.play(-1) # -1 artinya loop tanpa henti
        except Exception as e:
            print(f"[AUDIO WARNING] Tidak bisa memutar '{track_name}'. Pastikan file ada di folder yang sama!")

    def load_floor_data(self):
        floor_map = {
            0: (Floor0, None), 
            1: (Floor1, EnemyFloor1), 
            2: (Floor2, EnemyFloor2), 
            3: (Floor3, EnemyFloor3), 
            4: (Floor4, EnemyFloor4), 
            5: (Floor5, EnemyFloor5)
        }
        f_class, e_class = floor_map[self.current_floor_idx]
        self.current_map = f_class()
        self.current_enemy_mgr = e_class() if e_class else None

    def start_game(self, chosen_class):
        self.all_sprites.empty()
        self.player_team = []
        self.npc = None
        self.load_floor_data()
        
        spawn_pos = (200, self.current_map.map_height // 2)
        
        # 1. Spawn Player
        self.player = chosen_class(spawn_pos[0], spawn_pos[1], "PLAYER")
        self.player.is_mc = True
        self.player_ref_holder[0] = self.player
        self.all_sprites.add(self.player)
        
        # 2. Spawn Teman (Bot)
        for cls in self.char_classes:
            if cls != chosen_class:
                bot = cls(spawn_pos[0] - 80, spawn_pos[1] + random.randint(-150, 150), "PLAYER")
                self.player_team.append(bot)
                self.all_sprites.add(bot)
        
        # 3. Logika Spawn Musuh / NPC Desa
        if self.current_enemy_mgr:
            self.enemies = self.current_enemy_mgr.spawn_enemies(self.all_sprites)
            self.dungeon.floor_cleared = False
        else:
            self.enemies.empty()
            self.npc = VillageChief(spawn_pos[0] + 300, spawn_pos[1])
            self.all_sprites.add(self.npc)
            self.dungeon.floor_cleared = True

        # 4. Balancing
        for s in self.all_sprites:
            if hasattr(s, 'hp'):
                s.max_hp *= 8 
                s.hp = s.max_hp
                if getattr(s, 'team', '') == "ENEMY":
                    s.attack_power *= 0.5 
                    s.max_speed *= 0.7
                elif getattr(s, 'team', '') == "PLAYER":
                    s.attack_power *= 1.1 
        
        self.player.max_hp += 200
        self.player.hp = self.player.max_hp
        self.state = "PLAYING"
        
        # 5. ATUR MUSIK BERDASARKAN LANTAI
        if self.current_floor_idx == 5:
            self.play_music("battle.mp3")
        else:
            self.play_music("background.mp3")

    def update_camera(self):
        self.camera.x = self.player.pos.x - WIDTH // 2
        self.camera.y = self.player.pos.y - HEIGHT // 2
        self.camera.x = max(0, min(self.camera.x, self.current_map.map_width - WIDTH))
        self.camera.y = max(0, min(self.camera.y, self.current_map.map_height - HEIGHT))

    def draw_player_indicator(self):
        if self.player.alive():
            time_offset = math.sin(pygame.time.get_ticks() * 0.01) * 10
            indicator_pos = (self.player.rect.centerx - self.camera.x, self.player.rect.top - 40 - self.camera.y + time_offset)
            pts = [indicator_pos, (indicator_pos[0]-10, indicator_pos[1]-15), (indicator_pos[0]+10, indicator_pos[1]-15)]
            pygame.draw.polygon(self.screen, GOLD, pts)
            pygame.draw.polygon(self.screen, WHITE, pts, 2)
            you_txt = self.font_ui.render("YOU", True, WHITE)
            self.screen.blit(you_txt, (indicator_pos[0] - you_txt.get_width()//2, indicator_pos[1] - 35))

    def draw_health_bars(self):
        for s in self.all_sprites:
            if hasattr(s, 'hp') and s.alive() and getattr(s, 'team', '') in ["PLAYER", "ENEMY"]:
                bar_width = 60
                bar_height = 8
                fill = (s.hp / s.max_hp) * bar_width
                bx = s.rect.centerx - bar_width//2 - self.camera.x
                by = s.rect.top - 20 - self.camera.y
                color = GREEN if s.team == "PLAYER" else RED
                pygame.draw.rect(self.screen, (30, 30, 30), (bx, by, bar_width, bar_height))
                pygame.draw.rect(self.screen, color, (bx, by, fill, bar_height))
                pygame.draw.rect(self.screen, WHITE, (bx, by, bar_width, bar_height), 1)

    def draw_char_select(self):
        self.screen.fill((15, 15, 25))
        for i, name in enumerate(self.char_names):
            is_sel = (i == self.selected_mc_index)
            color = GOLD if is_sel else GRAY
            txt = self.font_menu.render(f">> {name}" if is_sel else f"   {name}", True, color)
            self.screen.blit(txt, (80, 200 + (i * 75)))
        
        idx_rect = pygame.Rect(580, 150, 600, 480)
        pygame.draw.rect(self.screen, (35, 35, 50), idx_rect, border_radius=15)
        pygame.draw.rect(self.screen, GOLD, idx_rect, 3, border_radius=15)
        
        cur_n = self.char_names[self.selected_mc_index]
        s = self.char_stats[cur_n]
        
        self.screen.blit(self.font_menu.render(cur_n, True, GOLD), (idx_rect.x + 30, idx_rect.y + 30))
        bars = [("HP", RED), ("ATK", GOLD), ("SPD", BLUE)]
        for i, (lab, col) in enumerate(bars):
            val = s[lab]
            pygame.draw.rect(self.screen, (50, 50, 70), (idx_rect.x + 100, idx_rect.y + 130 + (i*70), 450, 25))
            pygame.draw.rect(self.screen, col, (idx_rect.x + 100, idx_rect.y + 130 + (i*70), val * 4.5, 25))
            self.screen.blit(self.font_ui.render(lab, True, WHITE), (idx_rect.x + 30, idx_rect.y + 130 + (i*70)))
        
        desc = self.font_ui.render(s["DESC"], True, WHITE)
        self.screen.blit(desc, (idx_rect.x + 30, idx_rect.y + 380))

    def draw_pause_menu(self):
        """Menggambar Layar Pause Semi-Transparan"""
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180)) # Hitam transparan
        self.screen.blit(overlay, (0, 0))
        
        box_rect = pygame.Rect(WIDTH//2 - 250, HEIGHT//2 - 150, 500, 300)
        pygame.draw.rect(self.screen, (30, 30, 40), box_rect, border_radius=15)
        pygame.draw.rect(self.screen, GOLD, box_rect, 3, border_radius=15)
        
        title = self.font_title.render("PAUSED", True, GOLD)
        self.screen.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//2 - 120))
        
        opt_c = self.font_ui.render("[ESC] / [C] - Continue", True, WHITE)
        opt_r = self.font_ui.render("[R] - Restart from Village", True, WHITE)
        opt_b = self.font_ui.render("[B] - Back to Main Menu", True, WHITE)
        
        self.screen.blit(opt_c, (WIDTH//2 - opt_c.get_width()//2, HEIGHT//2 - 10))
        self.screen.blit(opt_r, (WIDTH//2 - opt_r.get_width()//2, HEIGHT//2 + 30))
        self.screen.blit(opt_b, (WIDTH//2 - opt_b.get_width()//2, HEIGHT//2 + 70))

    def run(self):
        # Putar BGM Menu saat pertama kali dibuka
        self.play_music("background.mp3")
        
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT: pygame.quit(); sys.exit()
                
                if event.type == pygame.KEYDOWN:
                    if self.state == "MENU" and event.key == pygame.K_SPACE: self.state = "SELECT"
                    elif self.state == "SELECT":
                        if event.key == pygame.K_UP: self.selected_mc_index = (self.selected_mc_index - 1) % 5
                        if event.key == pygame.K_DOWN: self.selected_mc_index = (self.selected_mc_index + 1) % 5
                        if event.key == pygame.K_RETURN: self.start_game(self.char_classes[self.selected_mc_index])
                    
                    # LOGIKA PAUSE MENU
                    elif self.state == "PLAYING":
                        if event.key == pygame.K_ESCAPE: # Tekan ESC untuk Pause
                            self.state = "PAUSED"
                            pygame.mixer.music.pause() # Hentikan musik sementara
                        
                        # Logika Interaksi Dialog
                        elif event.key == pygame.K_e:
                            if self.dialog_box.active:
                                self.dialog_box.next_line()
                            elif self.npc and self.current_floor_idx == 0:
                                dist = math.hypot(self.player.pos.x - self.npc.pos.x, self.player.pos.y - self.npc.pos.y)
                                if dist < 120:
                                    self.dialog_box.start_dialog(self.npc.dialogues)

                    # INTERAKSI SAAT PAUSE
                    elif self.state == "PAUSED":
                        if event.key == pygame.K_ESCAPE or event.key == pygame.K_c:
                            self.state = "PLAYING"
                            pygame.mixer.music.unpause() # Lanjutkan musik
                        elif event.key == pygame.K_r:
                            self.current_floor_idx = 0
                            self.start_game(type(self.player))
                            pygame.mixer.music.unpause()
                        elif event.key == pygame.K_b:
                            self.state = "MENU"
                            self.current_floor_idx = 0
                            pygame.mixer.music.unpause() # <--- SOLUSI BUG: Unpause dulu!
                            self.play_music("background.mp3")

            # --- RENDER BERDASARKAN STATE ---
            if self.state == "MENU":
                self.screen.fill((20, 20, 30))
                self.screen.blit(self.font_title.render("DUNGEON FLOOR", True, GOLD), (WIDTH//2-280, 200))
                self.screen.blit(self.font_menu.render("PRESS SPACE TO START", True, WHITE), (WIDTH//2-200, 450))
            
            elif self.state == "SELECT":
                self.draw_char_select()

            elif self.state == "PLAYING" or self.state == "PAUSED":
                # Hanya update game logic jika state adalah PLAYING
                if self.state == "PLAYING":
                    self.update_camera()
                    
                    if not self.dialog_box.active:
                        keys = pygame.key.get_pressed()
                        dx = keys[pygame.K_d] - keys[pygame.K_a]
                        dy = keys[pygame.K_s] - keys[pygame.K_w]
                        if self.player.alive():
                            self.player.move(dx, dy)
                            if keys[pygame.K_f]: self.player.action_melee()
                            if keys[pygame.K_g]: 
                                m_pos = pygame.mouse.get_pos()
                                target = (m_pos[0] + self.camera.x, m_pos[1] + self.camera.y)
                                self.combat.spawn_projectile(self.player, target, self.ai_ctrl.get_p_type(self.player))

                    self.all_sprites.update()
                    self.combat.update(self.all_sprites, self.spawn_mgr)
                    
                    if self.current_enemy_mgr:
                        self.ai_ctrl.update(self.player_team, self.enemies, self.player)
                        self.current_enemy_mgr.update(self.player, self.player_team, self.combat)
                        self.dungeon.check_floor_status(self.enemies)
                    else:
                        self.ai_ctrl.update(self.player_team, self.enemies, self.player)
                    
                    self.spawn_mgr.update(self.all_sprites, self.player_team, self.player_ref_holder, (200, self.current_map.map_height//2))

                    # 1. CEK MENANG (VICTORY)
                    if self.dungeon.floor_cleared:
                        exit_x, exit_y = self.current_map.map_width - 300, self.current_map.map_height // 2
                        if math.hypot(self.player.pos.x - exit_x, self.player.pos.y - exit_y) < 150:
                            if self.current_floor_idx < 5:
                                self.current_floor_idx += 1
                                self.start_game(type(self.player))
                            else: 
                                self.state = "VICTORY"
                                self.state_timer = pygame.time.get_ticks() # Mulai timer auto-return
                                pygame.mixer.music.stop()
                                self.current_music = None # Kosongkan tracker musik

                    # 2. CEK MATI (GAMEOVER)
                    if not self.player.alive(): 
                        self.state = "GAMEOVER"
                        self.state_timer = pygame.time.get_ticks() # Mulai timer auto-return
                        pygame.mixer.music.stop()
                        self.current_music = None # Kosongkan tracker musik

                # RENDER MAP (Tetap digambar meskipun PAUSE)
                self.current_map.draw(self.screen, self.dungeon, self.camera)
                for s in self.all_sprites:
                    if s.alive():
                        self.screen.blit(s.image, (s.rect.x - self.camera.x, s.rect.y - self.camera.y))
                for p in self.combat.projectiles:
                    self.screen.blit(p.image, (p.rect.x - self.camera.x, p.rect.y - self.camera.y))

                self.draw_health_bars()
                if self.state == "PLAYING": self.draw_player_indicator()
                
                # UI Info Text
                floor_txt = "VILLAGE" if self.current_floor_idx == 0 else str(self.current_floor_idx)
                info = self.font_ui.render(f"FLOOR: {floor_txt} | ENEMIES: {len(self.enemies)} | [ESC] PAUSE", True, WHITE)
                self.screen.blit(info, (30, 30))
                
                if self.current_floor_idx == 0 and self.npc:
                    dist = math.hypot(self.player.pos.x - self.npc.pos.x, self.player.pos.y - self.npc.pos.y)
                    if dist < 120 and not self.dialog_box.active:
                        press_e = self.font_ui.render("[PRESS 'E' TO TALK]", True, GOLD)
                        self.screen.blit(press_e, (self.npc.rect.centerx - 100 - self.camera.x, self.npc.rect.top - 30 - self.camera.y))

                if self.dungeon.floor_cleared and self.state == "PLAYING":
                    msg_txt = "ENTER THE DUNGEON (GO RIGHT)!" if self.current_floor_idx == 0 else "GO TO THE FAR RIGHT PORTAL!"
                    msg = self.font_menu.render(msg_txt, True, (0, 255, 100))
                    self.screen.blit(msg, (WIDTH//2 - msg.get_width()//2, 100))

                self.dialog_box.draw(self.screen)

                # RENDER PAUSE MENU OVERLAY
                if self.state == "PAUSED":
                    self.draw_pause_menu()

            # 3. RENDER AUTO-RETURN SAAT GAMEOVER
            elif self.state == "GAMEOVER":
                self.screen.fill((40, 0, 0))
                self.screen.blit(self.font_menu.render("GAME OVER", True, WHITE), (WIDTH//2-100, HEIGHT//2-30))
                self.screen.blit(self.font_ui.render("Returning to Main Menu...", True, GRAY), (WIDTH//2-140, HEIGHT//2 + 20))
                
                # Kembali ke menu otomatis setelah 4 detik
                if pygame.time.get_ticks() - self.state_timer > 4000:
                    self.state = "MENU"
                    self.current_floor_idx = 0
                    self.play_music("background.mp3")
            
            # 4. RENDER AUTO-RETURN SAAT VICTORY
            elif self.state == "VICTORY":
                self.screen.fill((0, 40, 0))
                self.screen.blit(self.font_menu.render("VICTORY! DUNGEON CLEARED!", True, GOLD), (WIDTH//2-250, HEIGHT//2-30))
                self.screen.blit(self.font_ui.render("Returning to Main Menu...", True, GRAY), (WIDTH//2-140, HEIGHT//2 + 20))
                
                # Kembali ke menu otomatis setelah 5 detik
                if pygame.time.get_ticks() - self.state_timer > 5000:
                    self.state = "MENU"
                    self.current_floor_idx = 0
                    self.play_music("background.mp3")

            pygame.display.flip()
            self.clock.tick(FPS)

if __name__ == "__main__":
    Game().run()