import pygame
import random
import math
from setting import *

# --- CLASS KHUSUS NAGA (FINAL BOSS) ---
class DragonBoss(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        # Ukuran Naga dibuat sangat besar (200x150 pixel)
        self.width = 220
        self.height = 180
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        # Atribut Boss
        self.team = "ENEMY"
        self.max_hp = 3000 # HP sangat tebal untuk Boss Akhir
        self.hp = self.max_hp
        self.attack_power = 40
        self.max_speed = 3.5
        self.pos = pygame.math.Vector2(x, y)
        
        self.render_dragon()
        self.rect = self.image.get_rect(center=(int(self.pos.x), int(self.pos.y)))
        
        # Cooldown serangan
        self.last_attack = pygame.time.get_ticks()
        self.attack_cooldown = 1500 # Serang setiap 1.5 detik

    def render_dragon(self):
        """Menggambar Naga 8-bit Merah Raksasa secara prosedural"""
        # Warna Naga
        C_BODY = (180, 0, 0)
        C_WING = (120, 0, 0)
        C_BELLY = (200, 100, 50)
        C_EYE = (255, 255, 0) # Mata Kuning Menghujam

        # 1. Sayap (Kiri & Kanan)
        pygame.draw.polygon(self.image, C_WING, [(20, 80), (80, 20), (100, 80)])
        pygame.draw.polygon(self.image, C_WING, [(self.width-20, 80), (self.width-80, 20), (self.width-100, 80)])

        # 2. Tubuh Besar
        pygame.draw.ellipse(self.image, C_BODY, (60, 50, 100, 110))
        pygame.draw.ellipse(self.image, C_BELLY, (80, 70, 60, 80)) # Perut

        # 3. Kepala Naga
        pygame.draw.rect(self.image, C_BODY, (90, 10, 40, 50), border_radius=10)
        # Tanduk
        pygame.draw.polygon(self.image, (50, 50, 50), [(90, 15), (75, 0), (105, 15)])
        pygame.draw.polygon(self.image, (50, 50, 50), [(130, 15), (145, 0), (115, 15)])
        # Mata
        pygame.draw.circle(self.image, C_EYE, (100, 25), 4)
        pygame.draw.circle(self.image, C_EYE, (120, 25), 4)

        # 4. Ekor Berduri
        pygame.draw.polygon(self.image, C_BODY, [(110, 160), (110, 180), (130, 160)])

    def move(self, dx, dy):
        """Gerakan terbang naga yang halus"""
        if dx != 0 or dy != 0:
            self.pos.x += dx * self.max_speed
            self.pos.y += dy * self.max_speed
        self.rect.center = (int(self.pos.x), int(self.pos.y))

# --- CLASS MANAGER LANTAI 5 ---
class EnemyFloor5:
    def __init__(self):
        self.enemies = pygame.sprite.Group()
        self.dragon = None

    def spawn_enemies(self, all_sprites):
        """Memunculkan Sang Naga di tengah map"""
        # Posisi Naga di bagian kanan map (karena map 3x lebar)
        spawn_x = (WIDTH * 3) - 600
        spawn_y = (HEIGHT * 2) // 2
        
        self.dragon = DragonBoss(spawn_x, spawn_y)
        self.enemies.add(self.dragon)
        all_sprites.add(self.dragon)
        
        return self.enemies

    def update(self, player, bots, combat_manager):
        """Logika Boss: Mengejar dan mengeluarkan Nafas Api"""
        if not self.dragon or not self.dragon.alive():
            return

        current_time = pygame.time.get_ticks()
        
        # 1. Kalkulasi Jarak ke Player
        dist = math.hypot(player.pos.x - self.dragon.pos.x, player.pos.y - self.dragon.pos.y)
        
        # 2. Pergerakan: Naga selalu terbang pelan mendekati Player
        if dist > 150:
            dx = (player.pos.x - self.dragon.pos.x) / dist
            dy = (player.pos.y - self.dragon.pos.y) / dist
            self.dragon.move(dx, dy)

        # 3. Serangan Spesial: FIRE BREATH (Nafas Api)
        if dist < 600: # Jangkauan serang naga sangat jauh
            if current_time - self.dragon.last_attack > self.dragon.attack_cooldown:
                # Naga menembakkan 3 bola api sekaligus (Spread Shot)
                targets = [player.rect.center]
                # Tambah target ke arah bot teman jika ada
                if bots:
                    lucky_bot = random.choice(bots)
                    if lucky_bot.alive():
                        targets.append(lucky_bot.rect.center)

                for target in targets:
                    # Menggunakan tipe 'fire' agar damage besar
                    combat_manager.spawn_projectile(self.dragon, target, "fire")
                
                self.dragon.last_attack = current_time

        # 4. Boss Phase: Jika HP < 30%, Naga jadi gila (Cepat & Agresif)
        if self.dragon.hp < (self.dragon.max_hp * 0.3):
            self.dragon.max_speed = 5.5
            self.dragon.attack_cooldown = 800 # Menembak lebih cepat