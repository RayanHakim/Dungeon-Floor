import pygame
import random
import math
from setting import *

class Floor4:
    def __init__(self):
        self.name = "Floor 4: The Sunken Graveyard"
        
        # Map 3x lebih lebar dan 2x lebih tinggi (Mendukung Kamera)
        self.map_width = WIDTH * 3
        self.map_height = HEIGHT * 2
        
        # --- PALETTE WARNA ULTRA RETRO GRAVEYARD ---
        self.C_WATER_DEEP = (10, 20, 30)      # Air biru sangat gelap
        self.C_WATER_SHALLOW = (25, 50, 70)   # Riak air
        self.C_MARBLE = (100, 110, 105)       # Batu marmer
        self.C_MARBLE_DARK = (70, 80, 75)     # Retakan marmer
        self.C_MUD = (30, 25, 20)             # Lumpur pekat
        self.C_STONE = (85, 90, 85)           # Batu nisan
        self.C_FENCE = (35, 40, 45)           # Besi berkarat
        self.C_GHOST = (50, 255, 200)         # Cyan roh/hantu
        
        # Kanvas Statis (Di-render sekali untuk optimasi FPS)
        self.surface = pygame.Surface((self.map_width, self.map_height))
        
        # List Objek
        self.tombstones = []
        
        # Partikel Dinamis (Roh & Riak Air)
        self.wisps = [
            [random.randint(0, self.map_width), random.randint(0, self.map_height), random.uniform(0.5, 2.0), random.randint(0, 360)] 
            for _ in range(120)
        ]
        
        self.generate_floor_complex()

    def generate_floor_complex(self):
        """Membangun map Kuburan Tenggelam secara prosedural"""
        # 1. Background Air Dasar
        self.surface.fill(self.C_WATER_DEEP)
        
        # 2. Grid Ubin Marmer & Lumpur
        tile_size = 64
        for y in range(0, self.map_height, tile_size):
            for x in range(0, self.map_width, tile_size):
                rect = (x+4, y+4, tile_size-8, tile_size-8)
                chance = random.random()
                
                if chance < 0.55:
                    # Ubin Marmer Utuh/Retak
                    pygame.draw.rect(self.surface, self.C_MARBLE, rect, border_radius=6)
                    pygame.draw.rect(self.surface, self.C_MARBLE_DARK, rect, 2, border_radius=6)
                    if random.random() < 0.4:
                        # Retakan marmer
                        pygame.draw.line(self.surface, self.C_MARBLE_DARK, (x+15, y+15), (x+45, y+50), 3)
                        pygame.draw.line(self.surface, self.C_MARBLE_DARK, (x+45, y+50), (x+55, y+40), 2)
                elif chance < 0.8:
                    # Ubin Hancur (Sisa kerikil)
                    pygame.draw.rect(self.surface, self.C_MARBLE, (x+10, y+10, 20, 20), border_radius=3)
                    pygame.draw.rect(self.surface, self.C_MARBLE, (x+40, y+30, 15, 15), border_radius=3)
                else:
                    # Area Lumpur Pekat
                    pygame.draw.rect(self.surface, self.C_MUD, (x+16, y+16, tile_size-32, tile_size-32), border_radius=10)

        # 3. Generate Koordinat Nisan
        for x in range(200, self.map_width - 200, 250):
            for y in range(200, self.map_height - 200, 250):
                # Buat cluster (beberapa nisan berdekatan)
                for _ in range(random.randint(1, 4)):
                    tx = x + random.randint(-80, 80)
                    ty = y + random.randint(-80, 80)
                    self.tombstones.append((tx, ty))

        # 4. Render Properti ke Surface Statis
        self._render_static_props()

    def _render_static_props(self):
        """Bake Nisan dan Pagar Besi ke background"""
        # A. Tembok Pagar Besi Makam (Mengelilingi Map)
        w_thick = 60
        # Base batu pondasi pagar
        pygame.draw.rect(self.surface, (20, 20, 25), (0, 0, self.map_width, w_thick))
        pygame.draw.rect(self.surface, (20, 20, 25), (0, self.map_height - w_thick, self.map_width, w_thick))
        pygame.draw.rect(self.surface, (20, 20, 25), (0, 0, w_thick, self.map_height))
        pygame.draw.rect(self.surface, (20, 20, 25), (self.map_width - w_thick, 0, w_thick, self.map_height))

        # Tiang Besi Runcing (Horizontal)
        for x in range(0, self.map_width, 40):
            # Atas
            pygame.draw.rect(self.surface, self.C_FENCE, (x, 0, 8, w_thick+15))
            pygame.draw.polygon(self.surface, (70, 75, 80), [(x-4, w_thick+15), (x+12, w_thick+15), (x+4, w_thick+25)])
            # Bawah
            pygame.draw.rect(self.surface, self.C_FENCE, (x, self.map_height - w_thick - 15, 8, w_thick+15))
            pygame.draw.polygon(self.surface, (70, 75, 80), [(x-4, self.map_height - w_thick - 15), (x+12, self.map_height - w_thick - 15), (x+4, self.map_height - w_thick - 25)])

        # Tiang Besi (Vertikal Kiri/Kanan)
        for y in range(0, self.map_height, 40):
            pygame.draw.rect(self.surface, self.C_FENCE, (0, y, w_thick+15, 8))
            pygame.draw.rect(self.surface, self.C_FENCE, (self.map_width - w_thick - 15, y, w_thick+15, 8))

        # B. Nisan (Tombstones)
        for tx, ty in self.tombstones:
            # Bayangan Air Gelap di bawah nisan
            shadow = pygame.Surface((70, 30), pygame.SRCALPHA)
            pygame.draw.ellipse(shadow, (5, 10, 15, 180), (0, 0, 70, 30))
            self.surface.blit(shadow, (tx-35, ty+5))

            # Badan Nisan
            rect_nisan = (tx-25, ty-45, 50, 60)
            pygame.draw.rect(self.surface, self.C_STONE, rect_nisan, border_top_left_radius=25, border_top_right_radius=25)
            pygame.draw.rect(self.surface, (50, 55, 50), rect_nisan, 2, border_top_left_radius=25, border_top_right_radius=25)

            # Detail Salib / Ukiran
            if random.random() < 0.5:
                # Salib
                pygame.draw.line(self.surface, (50, 55, 50), (tx, ty-30), (tx, ty-10), 3)
                pygame.draw.line(self.surface, (50, 55, 50), (tx-12, ty-22), (tx+12, ty-22), 3)
            else:
                # Tulisan pudar
                pygame.draw.line(self.surface, (50, 55, 50), (tx-10, ty-25), (tx+10, ty-25), 2)
                pygame.draw.line(self.surface, (50, 55, 50), (tx-15, ty-18), (tx+15, ty-18), 2)
                pygame.draw.line(self.surface, (50, 55, 50), (tx-8, ty-11), (tx+8, ty-11), 2)

    def draw_dynamic_fx(self, screen, offset):
        """Efek Riak Air dan Roh Hantu yang Mengikuti Kamera"""
        time = pygame.time.get_ticks()
        
        # 1. Riak Air Dangkal (Garis-garis horizontal animasi)
        for i in range(40):
            # Posisi semu berbasis waktu
            rx = (i * 150 + int(time * 0.05)) % self.map_width
            ry = (i * 80 + int(math.sin(time*0.001 + i)*20)) % self.map_height
            length = 40 + (i % 3) * 30
            
            # Cek apakah masuk layar
            screen_x, screen_y = rx - offset.x, ry - offset.y
            if -100 < screen_x < WIDTH and -20 < screen_y < HEIGHT:
                pygame.draw.line(screen, self.C_WATER_SHALLOW, (screen_x, screen_y), (screen_x + length, screen_y), 2)

        # 2. Will-o'-Wisps (Roh Melayang)
        for w in self.wisps:
            # W[0]=x, W[1]=y, W[2]=speed, W[3]=angle
            w[3] += w[2] # Update sudut putaran
            
            # Gerak melayang (hovering)
            float_x = w[0] + math.cos(math.radians(w[3])) * 30
            float_y = w[1] + math.sin(math.radians(w[3]*0.5)) * 20
            
            screen_x, screen_y = float_x - offset.x, float_y - offset.y
            
            # Render jika masuk kamera
            if -50 < screen_x < WIDTH + 50 and -50 < screen_y < HEIGHT + 50:
                # Inti Roh
                pygame.draw.circle(screen, WHITE, (int(screen_x), int(screen_y)), 3)
                pygame.draw.circle(screen, self.C_GHOST, (int(screen_x), int(screen_y)), 6)
                
                # Glow Halus
                pulse = abs(math.sin(math.radians(w[3]*2))) * 10
                glow = pygame.Surface((60, 60), pygame.SRCALPHA)
                pygame.draw.circle(glow, (50, 255, 200, 30), (30, 30), 20 + pulse)
                screen.blit(glow, (int(screen_x - 30), int(screen_y - 30)))

    def draw_grand_exit(self, screen, offset):
        """Pusaran Air Raksasa (Abyssal Vortex) ke Lantai 5"""
        tx, ty = self.map_width - 300, self.map_height // 2
        sx, sy = tx - offset.x, ty - offset.y
        time = pygame.time.get_ticks()

        # Lubang Hitam (Pusat Vortex)
        pygame.draw.circle(screen, (5, 5, 10), (int(sx), int(sy)), 50)

        # Animasi Cincin Pusaran Air
        for r in range(50, 150, 15):
            # Rotasi makin cepat di bagian tengah
            speed_factor = (200 - r) * 0.001
            rot = (time * speed_factor) % 360
            
            # Gambar 3 busur (arc) per cincin
            for i in range(3):
                start_angle = math.radians(rot + (i * 120))
                end_angle = math.radians(rot + (i * 120) + 80) # Panjang busur
                rect = (sx - r, sy - r, r*2, r*2)
                
                # Warna cyan/putih berselang-seling
                color = (0, 200, 255) if i % 2 == 0 else (100, 255, 255)
                pygame.draw.arc(screen, color, rect, start_angle, end_angle, 4)

    def draw(self, screen, dungeon_manager, camera_pos):
        """Fungsi utama merender seluruh map per frame (Mendukung Kamera)"""
        # 1. Blit Area Statis (Sangat efisien!)
        view_rect = pygame.Rect(camera_pos.x, camera_pos.y, WIDTH, HEIGHT)
        screen.blit(self.surface, (0, 0), view_rect)
        
        # 2. Efek Dinamis (Riak Air & Roh Hantu)
        self.draw_dynamic_fx(screen, camera_pos)
        
        # 3. Pusaran Air Keluar
        if dungeon_manager.floor_cleared:
            self.draw_grand_exit(screen, camera_pos)