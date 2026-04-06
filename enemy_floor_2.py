import pygame
import random
import math
from setting import *
from character_wizard import Wizard
from character_tank import Tank
from character_knight import Knight

class EnemyFloor2:
    def __init__(self):
        self.enemies = pygame.sprite.Group()
        # Titik spawn musuh di lantai 2 lebih tersebar
        self.spawn_points = [
            (150, 150), (WIDTH - 150, 150),
            (150, HEIGHT - 150), (WIDTH - 150, HEIGHT - 150),
            (WIDTH // 2, 100), (WIDTH // 2, HEIGHT - 100)
        ]

    def spawn_enemies(self, all_sprites):
        """Memunculkan musuh di awal lantai 2"""
        # Komposisi: 2 Wizard (Ranged), 1 Tank (Pelindung), 2 Knight (Petarung)
        enemy_types = [Wizard, Wizard, Tank, Knight, Knight]
        
        random.shuffle(self.spawn_points)
        
        for i in range(len(enemy_types)):
            pos = self.spawn_points[i]
            enemy = enemy_types[i](pos[0], pos[1], "ENEMY")
            
            # Modifikasi stats khusus Lantai 2 (Sedikit lebih kuat dari lantai 1)
            if isinstance(enemy, Wizard):
                enemy.max_hp = 80
                enemy.hp = 80
                enemy.attack_power = 12
            elif isinstance(enemy, Tank):
                enemy.max_hp = 200 # Darah tebal untuk melindungi Wizard
                enemy.hp = 200
            
            self.enemies.add(enemy)
            all_sprites.add(enemy)
            
        return self.enemies

    def update(self, player, bots, combat_manager):
        """Logic khusus Lantai 2: Koordinasi Musuh"""
        # Wizard akan mencoba menjaga jarak jika player terlalu dekat
        for enemy in self.enemies:
            if isinstance(enemy, Wizard):
                dist = math.hypot(player.pos.x - enemy.pos.x, player.pos.y - enemy.pos.y)
                if dist < 150:
                    # Lari menjauh dari player
                    dx, dy = enemy.pos.x - player.pos.x, enemy.pos.y - player.pos.y
                    if dist > 0:
                        enemy.move(dx/dist, dy/dist)