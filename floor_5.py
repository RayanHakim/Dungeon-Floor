import pygame
import random
import math
from setting import *

class Floor5:
    def __init__(self):
        self.name = "Final Floor: The Molten Volcano Core"
        
        # Map 3x lebar dan 2x tinggi (Mendukung Kamera)
        self.map_width = WIDTH * 3
        self.map_height = HEIGHT * 2
        
        # --- PALETTE WARNA ULTRA RETRO VOLCANO ---
        self.C_LAVA_DEEP = (160, 10, 0)      # Merah pekat lava bawah
        self.C_LAVA_MID = (220, 50, 0)       # Oranye lava
        self.C_LAVA_BRIGHT = (255, 120, 0)   # Kuning/Oranye terang lava
        self.C_OBSIDIAN = (25, 20, 25)       # Batu ubin hitam pekat
        self.C_OBSIDIAN_L = (40, 35, 45)     # Highlight ubin
        self.C_WALL_TOP = (40, 15, 10)       # Tembok batu vulkanik
        self.C_WALL_FRONT = (20, 5, 5)       # Depan tembok (bayangan)
        
        # Font untuk tulisan kemenangan (Built-in)
        pygame.font.init()
        self.font_victory = pygame.font.SysFont("Courier New", 60, bold=True)
        self.font_sub = pygame.font.SysFont("Courier New", 30, bold=True)
        
        # Kanvas Statis
        self.surface = pygame.Surface((self.map_width, self.map_height))
        
        # List Objek Dinamis
        self.lava_bubbles = [
            [random.randint(0, self.map_width), random.randint(0, self.map_height), random.uniform(0, math.pi*2)]
            for _ in range(80)
        ]
        self.ash_particles = [
            [random.randint(0, self.map_width), random.randint(0, self.map_height), random.uniform(1.0, 3.0), random.randint(2, 5)] 
            for _ in range(250) # Abu sangat lebat
        ]
        
        self.generate_floor_complex()

    def generate_floor_complex(self):
        """Membangun map lautan lava dan pulau obsidian"""
        # 1. Background Dasar (Lautan Lava)
        self.surface.fill(self.C_LAVA_DEEP)
        
        # Gambar detail aliran lava
        for _ in range(500):
            lx = random.randint(0, self.map_width)
            ly = random.randint(0, self.map_height)
            w = random.randint(50, 150)
            h = random.randint(10, 30)
            pygame.draw.ellipse(self.surface, self.C_LAVA_MID, (lx, ly, w, h))

        # 2. Area Bermain: Daratan Obsidian di Tengah
        # Pemain harus berjalan dari ujung kiri ke ujung kanan
        tile_size = 50
        for y in range(0, self.map_height, tile_size):
            for x in range(0, self.map_width, tile_size):
                # Daratan lebih padat di tengah map (Y-axis)
                dist_to_mid_y = abs(y - self.map_height // 2)
                
                # Semakin ke tengah, semakin padat batu obsidiannya
                chance_to_be_rock = 1.0 - (dist_to_mid_y / (self.map_height // 2.5))
                chance_to_be_rock += random.uniform(-0.2, 0.2) # Tambah variasi acak pinggiran
                
                if chance_to_be_rock > 0.4:
                    rect = (x, y, tile_size, tile_size)
                    # Base Batu Obsidian
                    pygame.draw.rect(self.surface, self.C_OBSIDIAN, rect)
                    # Highlight ujung batu agar terlihat bongkahan
                    pygame.draw.polygon(self.surface, self.C_OBSIDIAN_L, [(x, y), (x+tile_size, y), (x, y+tile_size)])
                    pygame.draw.rect(self.surface, (15, 10, 15), rect, 2) # Garis batas antar batu
                    
                    # Retakan Magma di Daratan (Pijar terang)
                    if random.random() < 0.15:
                        rx, ry = x + 10, y + 10
                        pygame.draw.line(self.surface, self.C_LAVA_BRIGHT, (rx, ry), (rx + 20, ry + 25), 2)
                        if random.random() < 0.5:
                            pygame.draw.line(self.surface, self.C_LAVA_BRIGHT, (rx + 20, ry + 25), (rx + 35, ry + 15), 2)

        # 3. Render Tembok Statis (Pangkal Gunung) ke Surface
        self._render_static_walls()

    def _render_static_walls(self):
        """Bake tembok vulkanik di pinggir map"""
        w_top = 80
        w_front = 50
        
        def draw_volcano_wall(x, y, w, h, is_horizontal):
            # Atas
            pygame.draw.rect(self.surface, self.C_WALL_TOP, (x, y, w, h))
            # Detail bebatuan kasar di atas tembok
            for _ in range((w * h) // 1000):
                bx = x + random.randint(0, w-10)
                by = y + random.randint(0, h-10)
                pygame.draw.rect(self.surface, (50, 20, 15), (bx, by, 15, 15))
            
            # Depan (Depth 3D)
            if is_horizontal and y == 0:
                pygame.draw.rect(self.surface, self.C_WALL_FRONT, (x, y + h, w, w_front))
                # Lelehan lava dari tembok utara
                for i in range(x, x+w, 150):
                    if random.random() < 0.7:
                        pygame.draw.rect(self.surface, self.C_LAVA_MID, (i, y+h, 15, w_front+20))
                        pygame.draw.rect(self.surface, self.C_LAVA_BRIGHT, (i+3, y+h, 9, w_front+15))
            elif not is_horizontal and x == 0:
                pygame.draw.rect(self.surface, self.C_WALL_FRONT, (x + w, y, w_front, h))

        draw_volcano_wall(0, 0, self.map_width, w_top, True)
        draw_volcano_wall(0, self.map_height - w_top, self.map_width, w_top, True)
        draw_volcano_wall(0, 0, w_top, self.map_height, False)
        draw_volcano_wall(self.map_width - w_top, 0, w_top, self.map_height, False)

    def draw_dynamic_fx(self, screen, offset):
        """Animasi lava meletup dan debu vulkanik beterbangan"""
        time = pygame.time.get_ticks()
        
        # 1. Bubbles (Lava Meletup)
        for b in self.lava_bubbles:
            # Waktu berayun spesifik tiap bubble
            b[2] += 0.05
            radius = int(8 + math.sin(b[2]) * 8)
            
            if radius > 0:
                screen_x, screen_y = b[0] - offset.x, b[1] - offset.y
                # Gambar hanya yang ada di layar
                if -20 < screen_x < WIDTH and -20 < screen_y < HEIGHT:
                    pygame.draw.circle(screen, self.C_LAVA_BRIGHT, (int(screen_x), int(screen_y)), radius)
                    # Highlight letupan
                    if radius > 12:
                        pygame.draw.circle(screen, (255, 255, 100), (int(screen_x), int(screen_y)), radius - 6)

        # 2. Volcanic Ash (Hujan abu naik ke atas)
        for a in self.ash_particles:
            a[1] -= a[2] # Naik ke atas
            a[0] += math.sin(time * 0.005 + a[1]) * 2 # Angin panas ke kanan kiri
            
            if a[1] < 0: 
                a[1] = self.map_height
                a[0] = random.randint(0, self.map_width)
                
            screen_x, screen_y = a[0] - offset.x, a[1] - offset.y
            if -10 < screen_x < WIDTH and -10 < screen_y < HEIGHT:
                color = random.choice([(20, 20, 20), (50, 50, 50), (200, 50, 0)]) # Hitam, abu, dan percikan api
                pygame.draw.circle(screen, color, (int(screen_x), int(screen_y)), a[3])

    def draw_treasure_ending(self, screen, offset):
        """Harta Karun Epik dan Tulisan Kemenangan di Ujung Map"""
        tx, ty = self.map_width - 350, self.map_height // 2
        sx, sy = tx - offset.x, ty - offset.y
        time = pygame.time.get_ticks()

        # 1. Aura Emas Suci di Lantai (Pusat Harta)
        pulse = abs(math.sin(time * 0.003))
        glow_radius = 150 + (pulse * 50)
        glow_surf = pygame.Surface((400, 400), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, (255, 215, 0, 50), (200, 200), glow_radius)
        pygame.draw.circle(glow_surf, (255, 255, 200, 80), (200, 200), glow_radius * 0.6)
        screen.blit(glow_surf, (sx - 200, sy - 200))

        # 2. Render Peti Harta Karun 8-Bit
        chest_rect = (sx - 40, sy - 30, 80, 60)
        # Base kayu peti
        pygame.draw.rect(screen, (100, 50, 20), chest_rect, border_radius=10)
        # Tali emas peti
        pygame.draw.rect(screen, (255, 215, 0), (sx - 40, sy - 15, 80, 15))
        pygame.draw.rect(screen, (255, 215, 0), (sx - 15, sy - 30, 30, 60))
        # Lubang kunci
        pygame.draw.circle(screen, (20, 20, 20), (int(sx), int(sy)), 6)
        pygame.draw.polygon(screen, (20, 20, 20), [(sx-4, sy+5), (sx+4, sy+5), (sx+7, sy+15), (sx-7, sy+15)])
        
        # 3. Koin Emas Berserakan
        for i in range(15):
            coin_x = sx + math.cos(i*45) * random.randint(40, 80)
            coin_y = sy + math.sin(i*45) * random.randint(30, 60)
            pygame.draw.circle(screen, (255, 215, 0), (int(coin_x), int(coin_y)), 6)
            pygame.draw.circle(screen, (255, 255, 100), (int(coin_x), int(coin_y)), 3)

        # 4. Teks Kemenangan Raksasa ("MENANG" & "DUNGEON CLEARED")
        # Efek teks naik turun mengambang
        text_float_y = math.sin(time * 0.005) * 15
        
        title_surf = self.font_victory.render("MENANG!", True, (255, 220, 0))
        sub_surf = self.font_sub.render("THE DUNGEON IS CONQUERED", True, WHITE)
        
        # Bayangan Teks Hitam agar terbaca jelas
        title_shadow = self.font_victory.render("MENANG!", True, (0, 0, 0))
        sub_shadow = self.font_sub.render("THE DUNGEON IS CONQUERED", True, (0, 0, 0))
        
        title_x = sx - title_surf.get_width() // 2
        title_y = sy - 150 + text_float_y
        
        # Blit Shadow
        screen.blit(title_shadow, (title_x + 4, title_y + 4))
        screen.blit(sub_shadow, (sx - sub_surf.get_width() // 2 + 3, title_y + 70 + 3))
        # Blit Main Text
        screen.blit(title_surf, (title_x, title_y))
        screen.blit(sub_surf, (sx - sub_surf.get_width() // 2, title_y + 70))

    def draw(self, screen, dungeon_manager, camera_pos):
        """Fungsi utama merender Floor 5 (Camera Support)"""
        # 1. Blit Area Statis (Lava & Obsidian)
        view_rect = pygame.Rect(camera_pos.x, camera_pos.y, WIDTH, HEIGHT)
        screen.blit(self.surface, (0, 0), view_rect)
        
        # 2. Efek Dinamis (Abu vulkanik & Lava Letup)
        self.draw_dynamic_fx(screen, camera_pos)
        
        # 3. Kemenangan (Peti Harta & Teks MENANG muncul di ujung kanan)
        if dungeon_manager.floor_cleared:
            self.draw_treasure_ending(screen, camera_pos)