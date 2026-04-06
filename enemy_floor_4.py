import pygame
import random
import math
from setting import *
from character_support import Support
from character_tank import Tank
from character_knight import Knight
from character_assassin import Assassin

class EnemyFloor4:
    def __init__(self):
        self.enemies = pygame.sprite.Group()
        # Titik spawn di lantai 4: Tersebar di area nisan dan pojok air
        self.spawn_points = [
            (100, 100), (WIDTH - 100, 100),
            (100, HEIGHT - 100), (WIDTH - 100, HEIGHT - 100),
            (200, HEIGHT // 2), (WIDTH - 200, HEIGHT // 2),
            (WIDTH // 2, 150), (WIDTH // 2, HEIGHT - 150)
        ]

    def spawn_enemies(self, all_sprites):
        """Memunculkan Undead Squad: Tank & Support Heavy"""
        # Komposisi: 2 Support (Necromancer), 2 Tank (Zombie), 3 Knight (Skeleton), 1 Assassin (Wraith)
        # Total 8 Musuh (Sangat padat!)
        enemy_types = [Support, Support, Tank, Tank, Knight, Knight, Knight, Assassin]
        
        random.shuffle(self.spawn_points)
        
        for i in range(len(enemy_types)):
            pos = self.spawn_points[i]
            enemy = enemy_types[i](pos[0], pos[1], "ENEMY")
            
            # Modifikasi stats khusus Lantai 4 (Tema Undead: HP Tebal)
            if isinstance(enemy, Tank):
                enemy.max_hp = 250
                enemy.hp = 250
                enemy.max_speed = 1.5 # Lambat seperti zombie
            elif isinstance(enemy, Support):
                enemy.hp = 120 # Necromancer lebih susah mati
                enemy.max_hp = 120
            elif isinstance(enemy, Assassin):
                enemy.attack_power = 20 # Wraith serangannya sangat sakit
            
            self.enemies.add(enemy)
            all_sprites.add(enemy)
            
        return self.enemies

    def update(self, player, bots, combat_manager):
        """Logic Khusus Lantai 4: Necromancy (Healing Priority)"""
        for enemy in self.enemies:
            if isinstance(enemy, Support):
                # Cari teman musuh yang darahnya paling kritis
                target_to_heal = None
                min_hp = 999
                
                for ally in self.enemies:
                    if ally != enemy and ally.hp < ally.max_hp and ally.hp < min_hp:
                        min_hp = ally.hp
                        target_to_heal = ally
                
                # Jika ada yang butuh heal, Necromancer fokus ke sana
                if target_to_heal:
                    dist = math.hypot(target_to_heal.pos.x - enemy.pos.x, target_to_heal.pos.y - enemy.pos.y)
                    if dist < 300:
                        if random.random() < 0.03: # Peluang mengeluarkan Healing Orb
                            enemy.action_ranged()
                            combat_manager.spawn_projectile(enemy, target_to_heal.rect.center, "healing_orb")