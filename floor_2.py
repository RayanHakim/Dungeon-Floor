import pygame
import random
import math
from setting import *

class Floor2:
    def __init__(self):
        self.name = "Floor 2: The Crystal Forge"
        
        # Samakan dengan Floor 1: 3x lebih lebar, 2x lebih tinggi
        self.map_width = WIDTH * 3
        self.map_height = HEIGHT * 2
        
        # --- PALETTE WARNA ULTRA RETRO CRYSTAL ---
        self.C_BASE = (15, 20, 35)           # Biru gelap (Abyss)
        self.C_TILE_EDGE = (25, 40, 65)      # Pinggiran ubin
        self.C_CIRCUIT = (0, 150, 200)       # Jalur sirkuit sihir
        self.C_CRYSTAL_BASE = (0, 180, 255)  # Cyan kristal
        self.C_CRYSTAL_GLOW = (150, 255, 255)# Highlight kristal
        self.C_WALL_TOP = (25, 30, 50)       # Atas tembok besi
        self.C_WALL_FRONT = (15, 15, 25)     # Depan tembok
        self.C_NEON = (180, 0, 255)          # Ungu neon
        self.C_SHADOW = (5, 5, 10, 150)      # Bayangan pekat
        
        # Kanvas Statis (Digambar sekali untuk optimasi FPS)
        self.surface = pygame.Surface((self.map_width, self.map_height))
        
        # List Objek Prosedural
        self.giant_crystals = []
        self.forge_pipes = []
        
        # Partikel Sihir (Dinamis melayang ke atas)
        self.frost_particles = [
            [random.randint(0, self.map_width), random.randint(0, self.map_height), random.uniform(0.5, 1.5), random.randint(1, 4)] 
            for _ in range(200)
        ]
        
        self.generate_floor_complex()

    def generate_floor_complex(self):
        """Membangun map Crystal Forge secara prosedural"""
        self.surface.fill(self.C_BASE)
        
        # 1. Grid Lantai & Sirkuit Sihir (Tech-Magic Pattern)
        tile_size = 64
        for y in range(0, self.map_height, tile_size):
            for x in range(0, self.map_width, tile_size):
                rect = (x, y, tile_size, tile_size)
                # Ubin dasar
                pygame.draw.rect(self.surface, self.C_TILE_EDGE, rect, 1)
                
                # Pola sirkuit acak
                if random.random() < 0.15:
                    # Kotak sirkuit bercahaya
                    pygame.draw.rect(self.surface, (10, 40, 70), (x+16, y+16, 32, 32))
                    pygame.draw.rect(self.surface, self.C_CIRCUIT, (x+24, y+24, 16, 16))
                    # Garis penghubung
                    if random.random() < 0.5:
                        pygame.draw.line(self.surface, self.C_CIRCUIT, (x+32, y), (x+32, y+24), 2)
                    else:
                        pygame.draw.line(self.surface, self.C_CIRCUIT, (x, y+32), (x+24, y+32), 2)

        # 2. Tentukan Posisi Objek Statis
        # Pipa Forge (Membentang horizontal/vertikal)
        for _ in range(15):
            px = random.randint(100, self.map_width - 500)
            py = random.randint(100, self.map_height - 200)
            is_horizontal = random.choice([True, False])
            length = random.randint(200, 600)
            self.forge_pipes.append((px, py, length, is_horizontal))

        # Kristal Raksasa (Tersebar)
        for x in range(200, self.map_width - 200, 350):
            for y in range(200, self.map_height - 200, 300):
                if random.random() < 0.6:
                    self.giant_crystals.append((x + random.randint(-50, 50), y + random.randint(-50, 50)))

        # 3. Render ke Surface
        self._render_static_props()

    def _render_static_props(self):
        """Merender Bayangan, Pipa, dan Kristal agar menyatu dengan lantai"""
        # Render Pipa Baja
        for px, py, length, is_horizontal in self.forge_pipes:
            if is_horizontal:
                # Bayangan pipa
                pygame.draw.rect(self.surface, (10, 10, 15), (px, py+10, length, 30))
                # Batang Pipa
                pygame.draw.rect(self.surface, (60, 65, 80), (px, py, length, 30))
                pygame.draw.rect(self.surface, (90, 95, 110), (px, py+5, length, 10)) # Shine
                # Sambungan pipa
                for i in range(0, length, 100):
                    pygame.draw.rect(self.surface, (40, 45, 60), (px+i, py-5, 20, 40))
            else:
                pygame.draw.rect(self.surface, (10, 10, 15), (px+10, py, 30, length))
                pygame.draw.rect(self.surface, (60, 65, 80), (px, py, 30, length))
                pygame.draw.rect(self.surface, (90, 95, 110), (px+5, py, 10, length))
                for i in range(0, length, 100):
                    pygame.draw.rect(self.surface, (40, 45, 60), (px-5, py+i, 40, 20))

        # Render Kristal Raksasa
        for cx, cy in self.giant_crystals:
            # Bayangan Kristal
            shadow = pygame.Surface((100, 40), pygame.SRCALPHA)
            pygame.draw.ellipse(shadow, self.C_SHADOW, (0, 0, 100, 40))
            self.surface.blit(shadow, (cx-50, cy-10))

            # Bentuk Poligon Kristal
            pts_left = [(cx, cy-80), (cx-40, cy), (cx, cy+20)]
            pts_right = [(cx, cy-80), (cx+40, cy), (cx, cy+20)]
            
            # Warnai sisi kiri (gelap) dan kanan (terang/shine)
            pygame.draw.polygon(self.surface, (0, 120, 180), pts_left)
            pygame.draw.polygon(self.surface, self.C_CRYSTAL_BASE, pts_right)
            
            # Garis tepi (Outline & Highlight)
            pygame.draw.polygon(self.surface, self.C_CRYSTAL_GLOW, pts_right, 3)
            pygame.draw.line(self.surface, WHITE, (cx, cy-80), (cx, cy+20), 2) # Garis tengah

    def draw_3d_walls(self, screen, offset):
        """Tembok 3D ala markas Sci-Fi dengan efek Neon"""
        w_top = 80
        w_front = 40
        
        # Fungsi bantu render tembok
        def draw_wall(x, y, w, h, is_horizontal):
            # Tembok Atas
            pygame.draw.rect(screen, self.C_WALL_TOP, (x - offset.x, y - offset.y, w, h))
            # Garis Neon di atas tembok
            if is_horizontal:
                pygame.draw.line(screen, self.C_NEON, (x - offset.x, y + h//2 - offset.y), (x + w - offset.x, y + h//2 - offset.y), 3)
            else:
                pygame.draw.line(screen, self.C_NEON, (x + w//2 - offset.x, y - offset.y), (x + w//2 - offset.x, y + h - offset.y), 3)
            
            # Tembok Depan (Jika horizontal atas/kiri)
            if is_horizontal and y == 0:
                pygame.draw.rect(screen, self.C_WALL_FRONT, (x - offset.x, y + h - offset.y, w, w_front))
            elif not is_horizontal and x == 0:
                pygame.draw.rect(screen, self.C_WALL_FRONT, (x + w - offset.x, y - offset.y, 20, h))

        # Tembok Keliling Map
        draw_wall(0, 0, self.map_width, w_top, True) # Utara
        draw_wall(0, self.map_height - w_top, self.map_width, w_top, True) # Selatan
        draw_wall(0, 0, w_top, self.map_height, False) # Barat
        draw_wall(self.map_width - w_top, 0, w_top, self.map_height, False) # Timur

    def draw_dynamic_fx(self, screen, offset):
        """Partikel Sihir Es yang melayang dari bawah ke atas"""
        time = pygame.time.get_ticks()
        
        for p in self.frost_particles:
            # P[0] = x, P[1] = y, P[2] = speed, P[3] = size
            p[1] -= p[2] # Terbang ke atas
            p[0] += math.sin(time * 0.002 + p[1]) * 1.5 # Bergerak zig-zag halus
            
            # Reset jika lewat batas atas map
            if p[1] < 0: 
                p[1] = self.map_height
                p[0] = random.randint(0, self.map_width)
            
            # Render jika masuk layar kamera
            screen_x = p[0] - offset.x
            screen_y = p[1] - offset.y
            if -10 < screen_x < WIDTH + 10 and -10 < screen_y < HEIGHT + 10:
                color = random.choice([(0, 255, 255), (150, 100, 255), (255, 255, 255)])
                pygame.draw.circle(screen, color, (int(screen_x), int(screen_y)), p[3])

    def draw_grand_exit(self, screen, offset):
        """Portal Keluar: Singularity Core berwarna Cyan"""
        tx, ty = self.map_width - 300, self.map_height // 2
        sx, sy = tx - offset.x, ty - offset.y
        time = pygame.time.get_ticks()

        # Aura Cincin Berputar
        for i in range(4):
            radius = 40 + (i * 20)
            angle = (time * 0.1) * (1 if i % 2 == 0 else -1)
            
            # Gambar cincin putus-putus
            for j in range(4):
                start_rad = math.radians(angle + (j * 90))
                end_rad = math.radians(angle + (j * 90) + 60)
                rect = (sx - radius, sy - radius, radius*2, radius*2)
                pygame.draw.arc(screen, self.C_CRYSTAL_GLOW, rect, start_rad, end_rad, 4)

        # Inti Portal (Berdenyut)
        pulse = math.sin(time * 0.005) * 10
        pygame.draw.circle(screen, (0, 200, 255), (int(sx), int(sy)), int(20 + pulse))
        pygame.draw.circle(screen, WHITE, (int(sx), int(sy)), int(10 + pulse))

    def draw(self, screen, dungeon_manager, camera_pos):
        """Fungsi render utama yang dipanggil oleh main.py"""
        # 1. Blit Background Statis (Menghindari Lag)
        view_rect = pygame.Rect(camera_pos.x, camera_pos.y, WIDTH, HEIGHT)
        screen.blit(self.surface, (0, 0), view_rect)
        
        # 2. Tembok 3D
        self.draw_3d_walls(screen, camera_pos)
        
        # 3. Partikel Es/Sihir
        self.draw_dynamic_fx(screen, camera_pos)
        
        # 4. Portal Pindah Lantai (Muncul di ujung kanan jika musuh habis)
        if dungeon_manager.floor_cleared:
            self.draw_grand_exit(screen, camera_pos)