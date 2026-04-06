import pygame
import math
import random

# --- PROJECTILE CLASS ---
class Projectile(pygame.sprite.Sprite):
    def __init__(self, x, y, target_x, target_y, team, p_type, caster=None):
        super().__init__()
        self.caster = caster  
        self.team = team
        self.p_type = p_type
        self.speed = 16 
        self.damage = 25 
        self.pos = pygame.math.Vector2(x, y)
        
        target = pygame.math.Vector2(target_x, target_y)
        direction = target - self.pos
        
        # Penyesuaian damage per tipe (Tombol G)
        if p_type == "boulder": self.damage = 45; self.speed = 10
        elif p_type == "fire": self.damage = 35; self.speed = 14
        elif p_type == "dagger": self.damage = 22; self.speed = 20
        elif p_type == "healing_orb": self.damage = -40 # Heal lebih kuat
        elif p_type == "knight_shield": self.damage = 25; self.speed = 15

        if direction.length() > 0:
            self.vel = direction.normalize() * self.speed
        else:
            self.vel = pygame.math.Vector2(self.speed, 0)
        
        self.original_image = pygame.Surface((40, 40), pygame.SRCALPHA)
        self.render_projectile_art()
        self.image = self.original_image
        self.rect = self.image.get_rect(center=(int(self.pos.x), int(self.pos.y)))
        self.spawn_time = pygame.time.get_ticks()
        self.rotation = 0

    def render_projectile_art(self):
        if self.p_type == "knight_shield":
            pygame.draw.polygon(self.original_image, (180, 180, 200), [(10, 5), (30, 5), (20, 35)])
        elif self.p_type == "boulder":
            pygame.draw.circle(self.original_image, (80, 80, 80), (20, 20), 14)
        elif self.p_type == "fire":
            pygame.draw.circle(self.original_image, (255, 69, 0), (20, 20), 12)
            pygame.draw.circle(self.original_image, (255, 215, 0), (20, 20), 6)
        elif self.p_type == "healing_orb":
            pygame.draw.circle(self.original_image, (0, 255, 127), (20, 20), 10)
        elif self.p_type == "dagger":
            pygame.draw.rect(self.original_image, (220, 220, 220), (5, 18, 30, 4))
        else:
            pygame.draw.circle(self.original_image, (255, 255, 255), (20, 20), 5)

    def update(self):
        self.pos += self.vel
        self.rotation += 12
        self.image = pygame.transform.rotate(self.original_image, self.rotation)
        self.rect = self.image.get_rect(center=(int(self.pos.x), int(self.pos.y)))
        if pygame.time.get_ticks() - self.spawn_time > 1800: self.kill()

# --- COMBAT MANAGER ---
class CombatManager:
    def __init__(self):
        self.projectiles = pygame.sprite.Group()

    def spawn_projectile(self, caster, target_pos, p_type):
        proj = Projectile(caster.rect.centerx, caster.rect.centery, target_pos[0], target_pos[1], caster.team, p_type, caster)
        self.projectiles.add(proj)

    def update(self, characters, spawn_manager):
        self.projectiles.update()
        
        # 1. LOGIKA PELURU & HEAL (Tombol G)
        for proj in self.projectiles:
            for char in characters:
                if not char.alive(): continue
                if char.rect.colliderect(proj.rect):
                    if proj.p_type == "healing_orb" and char.team == proj.team:
                        char.hp = min(char.max_hp, char.hp + abs(proj.damage))
                        proj.kill(); break
                    elif char.team != proj.team:
                        final_dmg = proj.damage
                        if hasattr(char, 'state') and char.state == "DEFEND": 
                            final_dmg *= 0.2 # Defend (H) nahan 80% damage
                        char.hp -= final_dmg
                        proj.kill(); break

        # 2. LOGIKA MELEE (F), DEFEND (H), & SPECIAL (J)
        for char in characters:
            if not char.alive(): continue
            
            # --- CEK MELEE (Tombol F) ---
            if hasattr(char, 'state') and char.state == "ATTACK":
                now = pygame.time.get_ticks()
                if hasattr(char, 'attack_start_time') and now - char.attack_start_time < 50:
                    dir_x = 1 if getattr(char, 'facing', 'RIGHT') == "RIGHT" else -1
                    
                    # Range per kelas
                    reach = 60
                    cls = char.__class__.__name__
                    if cls == "Tank": reach = 85
                    if cls == "Assassin": reach = 45
                    
                    hit_rect = pygame.Rect(char.rect.centerx + (reach/2 * dir_x) - 20, char.rect.centery - 20, reach, 40)
                    for target in characters:
                        if target.team != char.team and target.alive() and hit_rect.colliderect(target.rect):
                            dmg = char.attack_power
                            if hasattr(target, 'state') and target.state == "DEFEND": dmg *= 0.2
                            target.hp -= dmg

            # --- CEK SPECIAL (Tombol J) ---
            if hasattr(char, 'state') and char.state == "SPECIAL":
                now = pygame.time.get_ticks()
                if hasattr(char, 'special_start_time') and now - char.special_start_time < 50:
                    # Setiap kelas punya jangkauan area berbeda
                    aoe_range = 150
                    if char.__class__.__name__ == "Wizard": aoe_range = 250 # Wizard area paling luas
                    
                    aoe_rect = char.rect.inflate(aoe_range, aoe_range)
                    for target in characters:
                        if target.team != char.team and target.alive() and aoe_rect.colliderect(target.rect):
                            dmg = char.attack_power * 2.0 # Special damage 2x lipat
                            if hasattr(target, 'state') and target.state == "DEFEND": dmg *= 0.5
                            target.hp -= dmg

        # 3. LOGIKA KEMATIAN
        for char in characters:
            if char.hp <= 0 and char.alive():
                spawn_manager.add_to_queue(char)
                char.kill()

    def draw(self, surface, camera):
        for p in self.projectiles:
            surface.blit(p.image, (p.rect.x - camera.x, p.rect.y - camera.y))

# --- AI CONTROLLER ---
class AIController:
    def __init__(self, combat_manager):
        self.combat = combat_manager

    def update(self, bots, enemies, player):
        # AI Teman
        for bot in bots:
            if not bot.alive(): continue
            target = None
            min_d = 700
            for en in enemies:
                if en.alive():
                    d = math.hypot(en.pos.x - bot.pos.x, en.pos.y - bot.pos.y)
                    if d < min_d: min_d = d; target = en

            if target:
                dx, dy = target.pos.x - bot.pos.x, target.pos.y - bot.pos.y
                if min_d > 100: bot.move(dx/min_d, dy/min_d)
                else: 
                    bot.move(0, 0); bot.action_melee()
                
                # Bot pake G dan J secara cerdas
                if random.random() < 0.02: 
                    self.combat.spawn_projectile(bot, target.rect.center, self.get_p_type(bot))
                if random.random() < 0.005: # Jarang-jarang pake jurus J
                    if hasattr(bot, 'action_special'): bot.action_special()
            else:
                d_p = math.hypot(player.pos.x - bot.pos.x, player.pos.y - bot.pos.y)
                if d_p > 130:
                    dx, dy = player.pos.x - bot.pos.x, player.pos.y - bot.pos.y
                    bot.move(dx/d_p, dy/d_p)
                else: bot.move(0,0)

        # AI Musuh
        for enemy in enemies:
            if not enemy.alive(): continue
            dist = math.hypot(player.pos.x - enemy.pos.x, player.pos.y - enemy.pos.y)
            if dist < 500:
                dx, dy = player.pos.x - enemy.pos.x, player.pos.y - enemy.pos.y
                enemy.move(dx/dist, dy/dist)
                if random.random() < 0.006:
                    self.combat.spawn_projectile(enemy, player.rect.center, self.get_p_type(enemy))

    def get_p_type(self, bot):
        name = bot.__class__.__name__.lower()
        if "assassin" in name: return "dagger"
        if "knight" in name: return "knight_shield"
        if "tank" in name: return "boulder"
        if "wizard" in name: return "fire"
        if "support" in name: return "healing_orb"
        return "fire"

# --- SPAWN & DUNGEON ---
class SpawnManager:
    def __init__(self):
        self.respawn_queue = []

    def add_to_queue(self, char_obj):
        if char_obj.team == "PLAYER":
            self.respawn_queue.append({
                'class': type(char_obj), 'team': "PLAYER",
                'time': pygame.time.get_ticks() + 5000,
                'is_mc': getattr(char_obj, 'is_mc', False)
            })

    def update(self, all_sprites, bots_list, player_ref, spawn_pos):
        now = pygame.time.get_ticks()
        for item in self.respawn_queue[:]:
            if now >= item['time']:
                new_c = item['class'](spawn_pos[0], spawn_pos[1], "PLAYER")
                all_sprites.add(new_c)
                if item['is_mc']:
                    new_c.is_mc = True
                    player_ref[0] = new_c
                else:
                    bots_list.append(new_c)
                self.respawn_queue.remove(item)

class DungeonManager:
    def __init__(self):
        self.floor_cleared = False
    def check_floor_status(self, enemies):
        self.floor_cleared = len([e for e in enemies if e.alive()]) == 0