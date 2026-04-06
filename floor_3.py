import pygame
import random
import math
from setting import *

class Floor3:
    def __init__(self):
        self.name = "Floor 3: The Overgrown Library"
        
        # Map 3x lebih lebar dan 2x lebih tinggi (Mendukung Kamera)
        self.map_width = WIDTH * 3
        self.map_height = HEIGHT * 2
        
        # --- PALETTE WARNA ULTRA RETRO LIBRARY ---
        self.C_WOOD_BASE = (35, 20, 15)      # Kayu lantai gelap
        self.C_WOOD_LINE = (15, 8, 5)        # Garis antar papan
        self.C_CARPET = (110, 25, 30)        # Merah darah kusam
        self.C_CARPET_TRIM = (180, 140, 40)  # Emas kusam karpet
        self.C_VINE_DARK = (20, 60, 25)      # Akar tua
        self.C_VINE_LIGHT = (45, 120, 45)    # Lumut/daun merambat
        self.C_PAPER = (210, 190, 150)       # Kertas perkamen
        self.C_BOOK_COVERS = [(120, 40, 40), (40, 60, 120), (40, 100, 50), (100, 80, 40)]
        self.C_WALL_WOOD = (50, 30, 20)      # Rak buku raksasa (Tembok)
        self.C_SHADOW = (10, 5, 5, 120)      # Bayangan
        
        # Kanvas Statis (Di-render sekali untuk optimasi FPS)
        self.surface = pygame.Surface((self.map_width, self.map_height))
        
        # List Objek
        self.tables = []
        self.vines = []
        self.scattered_books = []
        
        # Partikel Spora Dinamis
        self.spores = [
            [random.randint(0, self.map_width), random.randint(0, self.map_height), random.uniform(0.2, 0.8), random.randint(1, 3)] 
            for _ in range(150)
        ]
        
        self.generate_floor_complex()

    def generate_floor_complex(self):
        """Membangun keseluruhan isi perpustakaan raksasa"""
        self.surface.fill(self.C_WOOD_BASE)
        
        # 1. Lantai Papan Kayu (Wooden Planks)
        plank_h = 32
        for y in range(0, self.map_height, plank_h):
            pygame.draw.line(self.surface, self.C_WOOD_LINE, (0, y), (self.map_width, y), 3)
            # Potongan antar papan
            for _ in range(self.map_width // 100):
                px = random.randint(0, self.map_width)
                pygame.draw.line(self.surface, self.C_WOOD_LINE, (px, y), (px, y+plank_h), 2)
                # Paku
                if random.random() < 0.5:
                    pygame.draw.circle(self.surface, (10, 5, 5), (px + 5, y + 5), 1)

        # 2. Karpet Utama yang Hancur (Membentang Horizontal)
        carpet_w = 240
        cy = self.map_height // 2 - carpet_w // 2
        for x in range(0, self.map_width, 40):
            if random.random() < 0.8: # Peluang karpet masih utuh
                rect = (x, cy, 45, carpet_w)
                pygame.draw.rect(self.surface, self.C_CARPET, rect)
                pygame.draw.rect(self.surface, self.C_CARPET_TRIM, (x, cy, 45, 12))
                pygame.draw.rect(self.surface, self.C_CARPET_TRIM, (x, cy + carpet_w - 12, 45, 12))
                # Pola debu/sobekan di atas karpet
                if random.random() < 0.3:
                    pygame.draw.rect(self.surface, self.C_WOOD_BASE, (x+10, cy+random.randint(20, carpet_w-40), 20, 20))

        # 3. Generate Koordinat Props
        # Meja Baca
        for x in range(250, self.map_width - 300, 500):
            for y in range(150, self.map_height - 150, 350):
                if random.random() < 0.7:
                    self.tables.append((x + random.randint(-50, 50), y + random.randint(-50, 50)))
        
        # Buku & Perkamen Berserakan
        for _ in range(300):
            bx = random.randint(50, self.map_width - 50)
            by = random.randint(50, self.map_height - 50)
            is_magic = random.random() < 0.05 # 5% buku sihir bercahaya
            self.scattered_books.append((bx, by, is_magic))

        # Tanaman Merambat (Vines)
        for _ in range(80):
            self.vines.append((random.randint(0, self.map_width), random.randint(0, self.map_height)))

        # 4. Render ke Surface Statis
        self._render_static_props()

    def _render_static_props(self):
        """Bake properti ke dalam surface agar ringan saat dimainkan"""
        # Tanaman Merambat di Lantai
        for vx, vy in self.vines:
            length = random.randint(50, 150)
            angle = random.uniform(0, math.pi * 2)
            cur_x, cur_y = vx, vy
            
            for _ in range(length // 10):
                next_x = cur_x + math.cos(angle) * 15
                next_y = cur_y + math.sin(angle) * 15
                pygame.draw.line(self.surface, self.C_VINE_DARK, (cur_x, cur_y), (next_x, next_y), 6)
                pygame.draw.line(self.surface, self.C_VINE_LIGHT, (cur_x, cur_y), (next_x, next_y), 2)
                cur_x, cur_y = next_x, next_y
                angle += random.uniform(-0.5, 0.5) # Berkelok-kelok

        # Buku Berserakan
        for bx, by, is_magic in self.scattered_books:
            angle = random.randint(0, 360)
            b_surf = pygame.Surface((20, 14), pygame.SRCALPHA)
            
            if is_magic:
                # Buku Sihir (Terbuka, Kertas Biru/Ungu)
                pygame.draw.rect(b_surf, (150, 200, 255), (0, 0, 20, 14), border_radius=2)
                pygame.draw.line(b_surf, (0, 100, 255), (10, 0), (10, 14), 2)
                # Cahaya statis
                glow = pygame.Surface((40, 30), pygame.SRCALPHA)
                pygame.draw.ellipse(glow, (0, 150, 255, 60), (0, 0, 40, 30))
                self.surface.blit(glow, (bx-10, by-8))
            else:
                # Buku Biasa tertutup atau perkamen
                if random.random() < 0.5:
                    color = random.choice(self.C_BOOK_COVERS)
                    pygame.draw.rect(b_surf, color, (0, 0, 18, 12), border_radius=1)
                    pygame.draw.rect(b_surf, (200, 180, 140), (2, 1, 14, 10)) # Kertas di pinggir
                else:
                    # Kertas Perkamen
                    pygame.draw.rect(b_surf, self.C_PAPER, (0, 0, 12, 16))
                    pygame.draw.line(b_surf, (120, 100, 80), (2, 4), (10, 4), 1)
                    pygame.draw.line(b_surf, (120, 100, 80), (2, 8), (8, 8), 1)

            rotated_b = pygame.transform.rotate(b_surf, angle)
            self.surface.blit(rotated_b, (bx, by))

        # Meja Baca (Reading Desks)
        for tx, ty in self.tables:
            # Bayangan Meja
            shadow = pygame.Surface((180, 100), pygame.SRCALPHA)
            pygame.draw.ellipse(shadow, self.C_SHADOW, (0, 0, 180, 100))
            self.surface.blit(shadow, (tx-90, ty-20))
            
            # Papan Meja
            pygame.draw.rect(self.surface, (60, 40, 25), (tx-80, ty-40, 160, 80), border_radius=8)
            pygame.draw.rect(self.surface, (80, 55, 35), (tx-75, ty-35, 150, 70), border_radius=5)
            
            # Tumpukan Buku di Meja
            for i in range(random.randint(1, 4)):
                bx_off = random.randint(-60, 60)
                by_off = random.randint(-20, 20)
                pygame.draw.rect(self.surface, random.choice(self.C_BOOK_COVERS), (tx+bx_off, ty+by_off, 20, 15))

    def draw_3d_bookshelves(self, screen, offset):
        """Tembok berupa Rak Buku Raksasa 3D"""
        w_top = 100
        w_front = 60
        
        def draw_shelf(x, y, w, h, is_horizontal):
            # Atap Rak
            pygame.draw.rect(screen, (30, 15, 10), (x - offset.x, y - offset.y, w, h))
            
            # Muka Rak (Bagian yang terlihat bukunya)
            if is_horizontal and y == 0:
                front_rect = (x - offset.x, y + h - offset.y, w, w_front)
                pygame.draw.rect(screen, (40, 25, 15), front_rect)
                # Gambar buku-buku di rak secara prosedural
                for bx in range(x, x + w, 20):
                    if random.random() < 0.8: # Slot buku isi
                        b_color = random.choice(self.C_BOOK_COVERS)
                        b_height = random.randint(20, 45)
                        pygame.draw.rect(screen, b_color, (bx + 2 - offset.x, y + h + w_front - b_height - offset.y, 16, b_height))
            elif not is_horizontal and x == 0:
                front_rect = (x + w - offset.x, y - offset.y, 30, h)
                pygame.draw.rect(screen, (40, 25, 15), front_rect)

        # Draw Borders
        draw_shelf(0, 0, self.map_width, w_top, True) # Utara
        draw_shelf(0, self.map_height - w_top, self.map_width, w_top, True) # Selatan
        draw_shelf(0, 0, w_top, self.map_height, False) # Barat
        draw_shelf(self.map_width - w_top, 0, w_top, self.map_height, False) # Timur

    def draw_dynamic_fx(self, screen, offset):
        """Spora hijau melayang dan cahaya lilin di meja"""
        time = pygame.time.get_ticks()
        
        # 1. Floating Spores (Spora Tanaman)
        for s in self.spores:
            # Bergerak naik dan berayun
            s[1] -= s[2]
            s[0] += math.sin(time * 0.002 + s[1]) * 1.0
            if s[1] < 0: s[1] = self.map_height
            
            screen_x = s[0] - offset.x
            screen_y = s[1] - offset.y
            if -10 < screen_x < WIDTH + 10 and -10 < screen_y < HEIGHT + 10:
                pygame.draw.circle(screen, (100, 255, 100, 150), (int(screen_x), int(screen_y)), s[3])

        # 2. Lilin Berkedip di Meja Baca
        for tx, ty in self.tables:
            screen_x = tx - offset.x
            screen_y = ty - offset.y
            if -100 < screen_x < WIDTH + 100 and -100 < screen_y < HEIGHT + 100:
                # Lilin fisik (Putih/Kuning Pucat)
                pygame.draw.rect(screen, (220, 220, 200), (screen_x + 30, screen_y - 20, 8, 20))
                
                # Cahaya Lilin
                flicker = random.randint(-2, 2)
                pygame.draw.circle(screen, (255, 200, 50), (screen_x + 34, screen_y - 25), 6 + flicker//2)
                
                # Glow ambient
                glow_surf = pygame.Surface((80, 80), pygame.SRCALPHA)
                pygame.draw.circle(glow_surf, (255, 150, 0, 40), (40, 40), 40 + flicker)
                screen.blit(glow_surf, (screen_x - 6, screen_y - 65))

    def draw_grand_exit(self, screen, offset):
        """Pintu Rahasia di ujung perpustakaan (Cahaya Ungu Kuno)"""
        tx, ty = self.map_width - 300, self.map_height // 2
        sx, sy = tx - offset.x, ty - offset.y
        time = pygame.time.get_ticks()

        # Lubang Tangga
        pygame.draw.rect(screen, (20, 10, 25), (sx - 60, sy - 60, 120, 120), border_radius=15)
        pygame.draw.rect(screen, (80, 50, 100), (sx - 60, sy - 60, 120, 120), 4, border_radius=15)
        
        # Anak Tangga ke Bawah
        for i in range(5):
            width = 100 - (i * 15)
            y_pos = sy - 40 + (i * 20)
            pygame.draw.rect(screen, (50, 30, 60), (sx - width//2, y_pos, width, 15))
            pygame.draw.rect(screen, (30, 15, 40), (sx - width//2, y_pos, width, 15), 2)

        # Aura Cahaya Sihir Ungu (Menghisap ke bawah)
        pulse = math.sin(time * 0.004) * 10
        glow = pygame.Surface((180, 180), pygame.SRCALPHA)
        pygame.draw.circle(glow, (150, 50, 255, 50), (90, 90), 80 + pulse)
        pygame.draw.circle(glow, (200, 100, 255, 80), (90, 90), 50 + pulse)
        screen.blit(glow, (sx - 90, sy - 90))
        
        # Partikel tersedot ke tengah
        for _ in range(4):
            px = sx + random.randint(-40, 40)
            py = sy + random.randint(-40, 40)
            pygame.draw.circle(screen, (255, 150, 255), (px, py), 2)

    def draw(self, screen, dungeon_manager, camera_pos):
        """Fungsi utama yang dipanggil dari main.py (Aman dari TypeError)"""
        # 1. Blit Background Statis (Menghindari Lag)
        view_rect = pygame.Rect(camera_pos.x, camera_pos.y, WIDTH, HEIGHT)
        screen.blit(self.surface, (0, 0), view_rect)
        
        # 2. Tembok Rak Buku 3D
        self.draw_3d_bookshelves(screen, camera_pos)
        
        # 3. Partikel Spora & Cahaya
        self.draw_dynamic_fx(screen, camera_pos)
        
        # 4. Tangga Rahasia (Muncul di ujung kanan jika musuh habis)
        if dungeon_manager.floor_cleared:
            self.draw_grand_exit(screen, camera_pos)