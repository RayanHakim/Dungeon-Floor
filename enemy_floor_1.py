import pygame
import random
from setting import *
from character_knight import Knight
from character_assassin import Assassin
from character_tank import Tank

class EnemyFloor1:
    def __init__(self):
        self.enemies = pygame.sprite.Group()
        self.spawn_points = [
            (200, 200), (WIDTH - 200, 200),
            (200, HEIGHT - 200), (WIDTH - 200, HEIGHT - 200),
            (WIDTH // 2, 150)
        ]

    def spawn_enemies(self, all_sprites):
        """Memunculkan musuh di awal lantai 1"""
        # Komposisi musuh lantai 1: 3 Knight, 1 Assassin (Pengintai)
        enemy_types = [Knight, Knight, Knight, Assassin]
        
        # Ambil titik spawn secara acak agar tidak menumpuk
        random.shuffle(self.spawn_points)
        
        for i in range(len(enemy_types)):
            pos = self.spawn_points[i]
            # Buat objek musuh dengan tim "ENEMY"
            enemy = enemy_types[i](pos[0], pos[1], "ENEMY")
            
            # Modifikasi stats khusus Lantai 1 (agar tidak terlalu keras)
            enemy.max_hp = 60
            enemy.hp = 60
            enemy.max_speed = 2.5 # Agak lambat di lantai awal
            
            # Masukkan ke grup
            self.enemies.add(enemy)
            all_sprites.add(enemy)
            
        return self.enemies

    def get_enemy_count(self):
        return len(self.enemies)

    def update(self, player, bots, combat_manager):
        """Logic tambahan khusus musuh lantai 1 jika diperlukan"""
        # Saat ini logic utama serangan sudah ditangani oleh AIController di mechanism.py
        # Tapi di sini kita bisa tambahkan event khusus, misal:
        # Jika musuh sisa 1, musuh tersebut jadi lebih cepat (Enrage mode)
        if len(self.enemies) == 1:
            for last_enemy in self.enemies:
                last_enemy.max_speed = 4.0