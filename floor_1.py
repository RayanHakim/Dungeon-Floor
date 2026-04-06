import pygame
import random
import math
from setting import *

class Floor1:
    def __init__(self):
        self.name = "Floor 1: Grand Abandoned Fortress"
        
        # Sesuai permintaan: 3x lebih lebar, 2x lebih tinggi
        self.map_width = WIDTH * 3
        self.map_height = HEIGHT * 2
        
        # --- PALETTE WARNA LUXURY RETRO ---
        self.C_WALL_TOP = (40, 40, 50)       # Atas tembok
        self.C_WALL_FRONT = (25, 25, 35)     # Depan tembok (Bayangan)
        self.C_FLOOR_BASE = (20, 22, 25)     # Lantai dasar gelap
        self.C_FLOOR_TILE1 = (30, 32, 40)    # Ubin utama
        self.C_FLOOR_TILE2 = (38, 40, 50)    # Ubin highlight
        self.C_CARPET = (100, 25, 30)        # Karpet merah darah
        self.C_CARPET_EDGE = (150, 120, 30)  # Pinggiran emas karpet
        self.C_GOLD = (180, 140, 40)         # Emas kusam
        self.C_SHADOW = (10, 10, 15, 120)    # Bayangan transparan
        
        # Permukaan Statis (Digambar sekali agar FPS tetap 60)
        self.surface = pygame.Surface((self.map_width, self.map_height))
        
        # List Objek Statis
        self.pillars = []
        self.torches = []
        self.swords = []
        self.bones = []
        
        # Partikel debu (Dinamic)
        self.dust_particles = [[random.randint(0, self.map_width), random.randint(0, self.map_height), random.uniform(0.1, 0.5), random.randint(1, 3)] for _ in range(150)]
        
        self.generate_floor_complex()

    def generate_floor_complex(self):
        """Membangun map secara prosedural (Static Rendering)"""
        # 1. Background Dasar
        self.surface.fill(self.C_FLOOR_BASE)
        
        # 2. Gambar Grid Lantai 8-Bit Kompleks
        tile_size = 48
        for y in range(0, self.map_height, tile_size):
            for x in range(0, self.map_width, tile_size):
                rect = (x, y, tile_size, tile_size)
                chance = random.random()
                
                # Pola Ubin Rusak
                if chance < 0.6:
                    pygame.draw.rect(self.surface, self.C_FLOOR_TILE1, rect)
                    if random.random() < 0.2: # Retakan tipis di ubin
                        pygame.draw.line(self.surface, (15, 15, 20), (x+10, y+10), (x+30, y+35), 2)
                elif chance < 0.8:
                    pygame.draw.rect(self.surface, self.C_FLOOR_TILE2, rect)
                    # Detail paku/sudut ubin
                    pygame.draw.circle(self.surface, (20, 20, 20), (x+5, y+5), 2)
                    pygame.draw.circle(self.surface, (20, 20, 20), (x+tile_size-5, y+tile_size-5), 2)
                else:
                    # Lantai hancur (Base color terlihat)
                    pygame.draw.rect(self.surface, (25, 25, 30), rect)
                
                # Garis nat ubin
                pygame.draw.rect(self.surface, (15, 15, 20), rect, 2)

        # 3. Torn Royal Carpet (Karpet Kerajaan yang Sobek)
        carpet_w = 200
        cy = self.map_height // 2 - carpet_w // 2
        for x in range(100, self.map_width - 300, 30):
            # Karpet tidak utuh, ada probabilitas bolong
            if random.random() < 0.85:
                # Base Karpet
                pygame.draw.rect(self.surface, self.C_CARPET, (x, cy, 32, carpet_w))
                # Border Emas Karpet Atas Bawah
                pygame.draw.rect(self.surface, self.C_CARPET_EDGE, (x, cy, 32, 10))
                pygame.draw.rect(self.surface, self.C_CARPET_EDGE, (x, cy + carpet_w - 10, 32, 10))
                # Motif wajik di tengah karpet
                if x % 60 == 0:
                    pts = [(x+15, cy+carpet_w//2 - 20), (x+30, cy+carpet_w//2), (x+15, cy+carpet_w//2 + 20), (x, cy+carpet_w//2)]
                    pygame.draw.polygon(self.surface, (120, 30, 40), pts)

        # 4. Generate Posisi Props
        for x in range(300, self.map_width - 300, 450):
            for y in range(250, self.map_height - 250, 400):
                # Pillar List
                px, py = x + random.randint(-50, 50), y + random.randint(-50, 50)
                self.pillars.append((px, py))
                if random.random() < 0.4: self.torches.append((px, py)) # Pilar punya obor
        
        # Pedang Tertancap & Tulang Berserakan
        for _ in range(40):
            self.swords.append((random.randint(100, self.map_width-100), random.randint(100, self.map_height-100)))
        for _ in range(30):
            self.bones.append((random.randint(100, self.map_width-100), random.randint(100, self.map_height-100)))

        # 5. Render Props ke Surface
        self._render_static_props()

    def _render_static_props(self):
        """Menggambar bayangan dan objek agar menyatu dengan lantai"""
        # Tulang belulang (Bones)
        for bx, by in self.bones:
            pygame.draw.line(self.surface, (200, 200, 180), (bx, by), (bx+10, by+5), 3)
            if random.random() < 0.5:
                pygame.draw.circle(self.surface, (220, 220, 200), (bx+5, by-5), 4) # Tengkorak

        # Pedang Patah (Swords)
        for sx, sy in self.swords:
            pygame.draw.line(self.surface, (10, 10, 15), (sx, sy+2), (sx+15, sy-13), 3) # Bayangan
            pygame.draw.line(self.surface, (180, 190, 200), (sx, sy), (sx+15, sy-15), 2) # Bilah
            pygame.draw.line(self.surface, self.C_GOLD, (sx+10, sy-10), (sx+18, sy-4), 3) # Guard
            
        # Pilar Raksasa dengan efek 3D
        for px, py in self.pillars:
            # Bayangan Pilar di Lantai (Oval Hitam Transparan)
            shadow_surf = pygame.Surface((120, 60), pygame.SRCALPHA)
            pygame.draw.ellipse(shadow_surf, self.C_SHADOW, (0, 0, 120, 60))
            self.surface.blit(shadow_surf, (px-60, py))
            
            # Base Pilar
            pygame.draw.rect(self.surface, (40, 40, 45), (px-45, py-30, 90, 40), border_radius=5)
            # Batang Pilar
            pygame.draw.rect(self.surface, (60, 60, 70), (px-35, py-100, 70, 80))
            # Detail Garis Batang
            pygame.draw.line(self.surface, (40, 40, 50), (px-15, py-100), (px-15, py-20), 4)
            pygame.draw.line(self.surface, (80, 80, 90), (px+15, py-100), (px+15, py-20), 4)
            # Cincin Emas di Pilar
            pygame.draw.rect(self.surface, self.C_GOLD, (px-40, py-70, 80, 12), border_radius=2)

    def draw_3d_walls(self, screen, offset):
        """Menggambar Tembok dengan Ilusi Kedalaman (Depth)"""
        w_top = 60
        w_front = 40
        
        # Tembok Atas (Utara)
        pygame.draw.rect(screen, self.C_WALL_TOP, (0 - offset.x, 0 - offset.y, self.map_width, w_top))
        pygame.draw.rect(screen, self.C_WALL_FRONT, (0 - offset.x, w_top - offset.y, self.map_width, w_front))
        
        # Tembok Bawah (Selatan)
        pygame.draw.rect(screen, self.C_WALL_TOP, (0 - offset.x, self.map_height - w_top - offset.y, self.map_width, w_top))
        
        # Tembok Kiri (Barat)
        pygame.draw.rect(screen, self.C_WALL_TOP, (0 - offset.x, 0 - offset.y, w_top, self.map_height))
        pygame.draw.rect(screen, self.C_WALL_FRONT, (w_top - offset.x, 0 - offset.y, 20, self.map_height))
        
        # Tembok Kanan (Timur)
        pygame.draw.rect(screen, self.C_WALL_TOP, (self.map_width - w_top - offset.x, 0 - offset.y, w_top, self.map_height))

    def draw_dynamic_fx(self, screen, offset):
        """Efek Obor Berkedip dan Debu Melayang"""
        time = pygame.time.get_ticks()
        
        # 1. Menggambar Debu (Hanya yang masuk kamera agar ringan)
        for p in self.dust_particles:
            # Update posisi partikel
            p[1] -= p[2] 
            p[0] += math.sin(time * 0.001 + p[1]) * 0.5
            if p[1] < 0: p[1] = self.map_height # Reset ke bawah jika kelewatan
            
            # Gambar jika ada di dalam layar
            screen_x = p[0] - offset.x
            screen_y = p[1] - offset.y
            if -10 < screen_x < WIDTH + 10 and -10 < screen_y < HEIGHT + 10:
                pygame.draw.circle(screen, (150, 150, 180, 100), (int(screen_x), int(screen_y)), p[3])

        # 2. Cahaya Obor (Flickering)
        for tx, ty in self.torches:
            screen_x = tx - offset.x
            screen_y = ty - 100 - offset.y # Obor ada di atas batang pilar
            
            # Cek apakah pilar ini ada di kamera
            if -200 < screen_x < WIDTH + 200 and -200 < screen_y < HEIGHT + 200:
                flicker = random.randint(-3, 3)
                radius = 120 + flicker
                
                # Core Api
                pygame.draw.circle(screen, (255, 200, 0), (int(screen_x), int(screen_y)), 8 + flicker//2)
                pygame.draw.circle(screen, (255, 50, 0), (int(screen_x), int(screen_y)), 14 + flicker//2)
                
                # Glow (Cahaya Halus)
                glow = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
                pygame.draw.circle(glow, (255, 120, 20, 40), (radius, radius), radius)
                pygame.draw.circle(glow, (255, 150, 50, 60), (radius, radius), radius//2)
                screen.blit(glow, (screen_x - radius, screen_y - radius))

    def draw_grand_exit(self, screen, offset):
        """Portal Altar Raksasa dengan Rune Misterius"""
        tx, ty = self.map_width - 250, self.map_height // 2
        sx, sy = tx - offset.x, ty - offset.y
        time = pygame.time.get_ticks()

        # Lingkaran Rune Berputar di Lantai
        for r in range(3):
            radius = 60 + (r * 25)
            angle_offset = (time * 0.05 * (1 if r % 2 == 0 else -1))
            for i in range(8):
                angle = math.radians(angle_offset + (i * 45))
                rx = sx + math.cos(angle) * radius
                ry = sy + math.sin(angle) * (radius * 0.5) # Oval perspective
                pygame.draw.circle(screen, (0, 255, 200), (int(rx), int(ry)), 3)

        # Pilar Altar
        pygame.draw.rect(screen, (30, 35, 40), (sx - 40, sy - 20, 80, 40), border_radius=10)
        pygame.draw.rect(screen, self.C_GOLD, (sx - 45, sy - 5, 90, 10))

        # Core Cahaya Portal (Tarik ke atas)
        pulse = abs(math.sin(time * 0.003))
        beam_h = 100 + (50 * pulse)
        beam_surf = pygame.Surface((60, beam_h), pygame.SRCALPHA)
        # Gradasi cahaya vertikal
        for y in range(int(beam_h)):
            alpha = int(255 * (1 - (y / beam_h)))
            pygame.draw.line(beam_surf, (50, 255, 150, alpha), (0, beam_h - y), (60, beam_h - y))
        
        screen.blit(beam_surf, (sx - 30, sy - beam_h + 10))
        
        # Inner Core
        pygame.draw.circle(screen, (255, 255, 255), (sx, sy), 15 + int(3*pulse))

    def draw(self, screen, dungeon_manager, camera_pos):
        """Fungsi utama merender seluruh map per frame"""
        # 1. Blit Area Statis (Sangat efisien!)
        view_rect = pygame.Rect(camera_pos.x, camera_pos.y, WIDTH, HEIGHT)
        screen.blit(self.surface, (0, 0), view_rect)
        
        # 2. Gambar Tembok 3D
        self.draw_3d_walls(screen, camera_pos)
        
        # 3. Efek Dinamis (Debu & Cahaya)
        self.draw_dynamic_fx(screen, camera_pos)
        
        # 4. Altar Pintu Keluar
        if dungeon_manager.floor_cleared:
            self.draw_grand_exit(screen, camera_pos)