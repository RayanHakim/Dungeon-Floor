import pygame
import random
import math
from setting import *

class Floor0:
    def __init__(self):
        self.name = "Floor 0: The Peaceful Village"
        
        # Map 3x lebih lebar dan 2x lebih tinggi
        self.map_width = WIDTH * 3
        self.map_height = HEIGHT * 2
        
        # --- PALETTE WARNA RPG VILLAGE ---
        self.C_GRASS_BASE = (70, 150, 60)    # Rumput hijau dasar
        self.C_GRASS_L = (90, 170, 70)       # Rumput terang
        self.C_GRASS_D = (50, 120, 40)       # Rumput gelap
        self.C_PATH = (190, 150, 100)        # Jalan tanah
        self.C_PATH_EDGE = (160, 120, 80)    # Pinggiran jalan
        self.C_WOOD = (100, 60, 30)          # Kayu bangunan
        self.C_ROOF = (180, 60, 50)          # Atap rumah merah bata
        self.C_LEAVES = (34, 110, 34)        # Daun pohon
        self.C_SHADOW = (20, 40, 20, 100)    # Bayangan pohon/rumah
        
        self.surface = pygame.Surface((self.map_width, self.map_height))
        
        # List Objek Statis
        self.trees = []
        self.houses = []
        self.flowers = []
        
        # Partikel Dinamis (Angin sepoi-sepoi / Biji Dandelion)
        self.wind_particles = [
            [random.randint(0, self.map_width), random.randint(0, self.map_height), random.uniform(1.0, 2.5)] 
            for _ in range(100)
        ]
        
        self.generate_floor_complex()

    def generate_floor_complex(self):
        """Membangun desa secara prosedural"""
        self.surface.fill(self.C_GRASS_BASE)
        
        # 1. Detail Rumput (Bintik-bintik tekstur)
        for _ in range(2000):
            rx = random.randint(0, self.map_width)
            ry = random.randint(0, self.map_height)
            color = random.choice([self.C_GRASS_L, self.C_GRASS_D])
            pygame.draw.rect(self.surface, color, (rx, ry, 6, 6))

        # 2. Jalan Setapak (Dirt Path) meliuk-liuk di tengah map
        path_y_center = self.map_height // 2
        for x in range(0, self.map_width, 20):
            # Jalan berbelok halus menggunakan fungsi Sinus
            offset_y = math.sin(x * 0.005) * 150
            path_y = path_y_center + offset_y
            
            # Menggambar lingkaran tanah yang bertumpuk membentuk jalan
            radius = random.randint(40, 60)
            pygame.draw.circle(self.surface, self.C_PATH_EDGE, (int(x), int(path_y)), radius + 5)
            pygame.draw.circle(self.surface, self.C_PATH, (int(x), int(path_y)), radius)
            
            # Detail batu/kerikil di jalan
            if random.random() < 0.5:
                pygame.draw.rect(self.surface, (150, 120, 90), (x + random.randint(-20, 20), path_y + random.randint(-20, 20), 4, 4))

        # 3. Generate Posisi Objek Statis
        # Menyebarkan Rumah (Hindari jalan setapak)
        for x in range(300, self.map_width - 800, 500): # Jangan taruh rumah di ujung kanan (untuk dungeon)
            for y in [200, self.map_height - 300]:
                self.houses.append((x + random.randint(-50, 50), y + random.randint(-50, 50)))

        # Menyebarkan Pohon (Lebih lebat di pinggiran map)
        for _ in range(150):
            tx = random.randint(0, self.map_width - 400)
            ty = random.randint(0, self.map_height)
            # Jauhkan pohon sedikit dari tengah jalan
            if not (self.map_height//2 - 150 < ty < self.map_height//2 + 150):
                self.trees.append((tx, ty))

        # Menyebarkan Bunga
        for _ in range(300):
            self.flowers.append((random.randint(0, self.map_width), random.randint(0, self.map_height)))

        # 4. Render ke Surface
        self._render_static_props()

    def _render_static_props(self):
        """Bake properti Desa ke surface"""
        # Bunga-bunga kecil
        flower_colors = [(255, 100, 100), (100, 100, 255), (255, 255, 100), (255, 255, 255)]
        for fx, fy in self.flowers:
            pygame.draw.circle(self.surface, random.choice(flower_colors), (fx, fy), 3)

        # Rumah Warga
        for hx, hy in self.houses:
            # Bayangan rumah
            shadow = pygame.Surface((180, 80), pygame.SRCALPHA)
            pygame.draw.ellipse(shadow, self.C_SHADOW, (0, 0, 180, 80))
            self.surface.blit(shadow, (hx-20, hy+40))
            
            # Badan Rumah (Kayu)
            pygame.draw.rect(self.surface, self.C_WOOD, (hx, hy, 140, 90))
            pygame.draw.rect(self.surface, (80, 45, 20), (hx, hy, 140, 90), 3) # Outline
            
            # Pintu
            pygame.draw.rect(self.surface, (60, 30, 15), (hx + 50, hy + 40, 40, 50))
            pygame.draw.circle(self.surface, (200, 180, 50), (hx + 80, hy + 65), 4) # Gagang pintu
            
            # Jendela
            pygame.draw.rect(self.surface, (100, 150, 200), (hx + 10, hy + 30, 30, 30))
            pygame.draw.rect(self.surface, (50, 30, 15), (hx + 10, hy + 30, 30, 30), 3)
            pygame.draw.line(self.surface, (50, 30, 15), (hx + 25, hy + 30), (hx + 25, hy + 60), 3)
            
            # Atap Rumah (Segitiga)
            pygame.draw.polygon(self.surface, self.C_ROOF, [(hx-20, hy), (hx+70, hy-60), (hx+160, hy)])
            pygame.draw.polygon(self.surface, (120, 40, 30), [(hx-20, hy), (hx+70, hy-60), (hx+160, hy)], 4)

        # Pohon Rindang
        for tx, ty in self.trees:
            # Bayangan pohon
            shadow = pygame.Surface((60, 30), pygame.SRCALPHA)
            pygame.draw.ellipse(shadow, self.C_SHADOW, (0, 0, 60, 30))
            self.surface.blit(shadow, (tx-30, ty+10))
            
            # Batang Kayu
            pygame.draw.rect(self.surface, (80, 50, 30), (tx-10, ty-40, 20, 50))
            
            # Daun (Gabungan 3 lingkaran agar terlihat rimbun)
            pygame.draw.circle(self.surface, self.C_LEAVES, (tx-15, ty-50), 30)
            pygame.draw.circle(self.surface, self.C_LEAVES, (tx+15, ty-50), 30)
            pygame.draw.circle(self.surface, (45, 130, 45), (tx, ty-70), 35) # Daun pucuk lebih terang

    def draw_dynamic_fx(self, screen, offset):
        """Efek Dandelion melayang terbawa angin ke kanan"""
        time = pygame.time.get_ticks()
        
        for p in self.wind_particles:
            # p[0] = x, p[1] = y, p[2] = speed
            p[0] += p[2] # Tertiup ke kanan
            p[1] += math.sin(time * 0.005 + p[0]) * 1.5 # Mengayun naik turun
            
            # Reset jika lewat layar/map
            if p[0] > self.map_width:
                p[0] = -50
                p[1] = random.randint(0, self.map_height)

            screen_x, screen_y = p[0] - offset.x, p[1] - offset.y
            
            if -10 < screen_x < WIDTH + 10 and -10 < screen_y < HEIGHT + 10:
                pygame.draw.circle(screen, (255, 255, 255), (int(screen_x), int(screen_y)), 2)

    def draw_dungeon_gate(self, screen, offset):
        """Gerbang Raksasa menuju Floor 1 (Dungeon Entrance)"""
        tx, ty = self.map_width - 250, self.map_height // 2
        sx, sy = tx - offset.x, ty - offset.y
        
        # Bayangan Gerbang
        pygame.draw.ellipse(screen, (0, 0, 0, 150), (sx-120, sy+80, 240, 50))
        
        # Pilar Gerbang Kiri & Kanan
        pygame.draw.rect(screen, (70, 75, 80), (sx-100, sy-100, 40, 200))
        pygame.draw.rect(screen, (70, 75, 80), (sx+60, sy-100, 40, 200))
        
        # Atap Gerbang (Batu besar)
        pygame.draw.rect(screen, (50, 55, 60), (sx-120, sy-140, 240, 60))
        
        # Lubang Kegelapan (Pintu Masuk)
        hole_rect = (sx-60, sy-80, 120, 180)
        pygame.draw.rect(screen, (10, 10, 15), hole_rect, border_top_left_radius=60, border_top_right_radius=60)
        
        # Efek aura kabut ungu dari dalam dungeon
        time = pygame.time.get_ticks()
        pulse = abs(math.sin(time * 0.002)) * 30
        mist = pygame.Surface((120, 180), pygame.SRCALPHA)
        pygame.draw.ellipse(mist, (100, 0, 150, 40), (0, 180 - pulse*2, 120, pulse*2))
        screen.blit(mist, (sx-60, sy-80))

    def draw(self, screen, dungeon_manager, camera_pos):
        """Render Desa"""
        # 1. Blit Area Statis
        view_rect = pygame.Rect(camera_pos.x, camera_pos.y, WIDTH, HEIGHT)
        screen.blit(self.surface, (0, 0), view_rect)
        
        # 2. Efek Angin (Dandelion)
        self.draw_dynamic_fx(screen, camera_pos)
        
        # 3. Gerbang Dungeon (Selalu terbuka karena ini desa)
        self.draw_dungeon_gate(screen, camera_pos)