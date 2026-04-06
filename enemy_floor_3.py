import pygame
import random
import math
from setting import *
from character_wizard import Wizard
from character_assassin import Assassin
from character_knight import Knight

class EnemyFloor3:
    def __init__(self):
        self.enemies = pygame.sprite.Group()
        # Titik spawn di lantai 3: Fokus di sudut-sudut dan mengelilingi meja tengah
        self.spawn_points = [
            (100, 100), (WIDTH - 100, 100),         # Sudut Atas
            (100, HEIGHT - 100), (WIDTH - 100, HEIGHT - 100), # Sudut Bawah
            (WIDTH // 2, 100), (WIDTH // 2, HEIGHT - 100),     # Sisi Tengah
            (200, HEIGHT // 2), (WIDTH - 200, HEIGHT // 2)      # Sisi Samping
        ]

    def spawn_enemies(self, all_sprites):
        """Memunculkan skuad perpustakaan: Wizard & Assassin Dominant"""
        # Komposisi: 3 Wizard (Penyihir Buku), 2 Assassin (Penjaga Bayangan), 2 Knight (Zirah Tua)
        # Total 7 Musuh (Mulai ramai!)
        enemy_types = [Wizard, Wizard, Wizard, Assassin, Assassin, Knight, Knight]
        
        random.shuffle(self.spawn_points)
        
        for i in range(len(enemy_types)):
            pos = self.spawn_points[i]
            enemy = enemy_types[i](pos[0], pos[1], "ENEMY")
            
            # Modifikasi stats khusus Lantai 3 (Lebih agresif)
            if isinstance(enemy, Assassin):
                enemy.max_speed = 6.0  # Assassin sangat cepat di lantai ini
                enemy.attack_power = 15
            elif isinstance(enemy, Wizard):
                enemy.hp = 100
                enemy.max_hp = 100
            
            self.enemies.add(enemy)
            all_sprites.add(enemy)
            
        return self.enemies

    def update(self, player, bots, combat_manager):
        """Logic Khusus Lantai 3: Ambush & Stealth"""
        current_time = pygame.time.get_ticks()
        
        for enemy in self.enemies:
            # Logic untuk Assassin musuh: Sesekali menghilang (Stealth)
            if isinstance(enemy, Assassin):
                # Setiap 3 detik, ada peluang assassin menghilang sejenak
                if int(current_time / 1000) % 3 == 0:
                    enemy.is_shielded = True # Kita gunakan visual shield sebagai efek 'blur' stealth
                else:
                    enemy.is_shielded = False

            # Logic untuk Knight: Menjadi agresif mengejar MC jika Wizard mati semua
            wizards_alive = any(isinstance(e, Wizard) for e in self.enemies)
            if not wizards_alive and isinstance(enemy, Knight):
                enemy.max_speed = 5.0 # Knight mengamuk (Enrage)