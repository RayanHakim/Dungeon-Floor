import pygame
from setting import *

class VillageChief(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        # Membuat visual Kepala Desa 8-Bit (Orang tua berjubah)
        self.image = pygame.Surface((50, 60), pygame.SRCALPHA)
        
        # Kepala
        pygame.draw.circle(self.image, (220, 180, 150), (25, 15), 12)
        # Rambut/Janggut Putih
        pygame.draw.polygon(self.image, (220, 230, 240), [(10, 15), (40, 15), (25, 45)])
        # Jubah Coklat
        pygame.draw.rect(self.image, (100, 70, 40), (10, 25, 30, 35), border_radius=5)
        # Sabuk
        pygame.draw.rect(self.image, (50, 30, 10), (10, 40, 30, 5))
        # Tongkat Kayu
        pygame.draw.line(self.image, (80, 50, 30), (45, 10), (45, 60), 4)
        
        self.rect = self.image.get_rect(center=(x, y))
        self.pos = pygame.math.Vector2(x, y)
        self.team = "NEUTRAL" # Tidak bisa diserang
        self.hp = 9999
        self.max_hp = 9999
        
        # Teks Cerita Kepala Desa
        self.dialogues = [
            "Ah, pahlawan muda... Akhirnya kamu tiba di desa kami.",
            "Namaku Tetua Desa. Kami sudah lama hidup dalam bayang-bayang ketakutan.",
            "Di sebelah timur, ada Gerbang Kegelapan menuju Dungeon terkutuk.",
            "Legenda mengatakan, ada Harta Karun Abadi di Lantai 5...",
            "Namun awas, banyak nyawa telah melayang di sana.",
            "Bawalah teman-temanmu, dan kembalikan kedamaian dunia ini. Berjuanglah!"
        ]

class DialogBox:
    def __init__(self):
        self.active = False
        self.texts = []
        self.current_index = 0
        self.npc_name = "KADES (Kepala Desa)"
        
        # Font RPG
        pygame.font.init()
        self.font_name = pygame.font.SysFont("Courier New", 22, bold=True)
        self.font_text = pygame.font.SysFont("Courier New", 18, bold=True)
        self.font_hint = pygame.font.SysFont("Courier New", 14)

    def start_dialog(self, text_list):
        self.active = True
        self.texts = text_list
        self.current_index = 0

    def next_line(self):
        if self.current_index < len(self.texts) - 1:
            self.current_index += 1
        else:
            self.active = False # Dialog selesai

    def draw(self, screen):
        if not self.active: return
        
        # Menggambar Kotak Dialog di Bawah Layar
        box_width = WIDTH - 200
        box_height = 160
        box_x = 100
        box_y = HEIGHT - box_height - 30
        
        # Background Kotak (Hitam transparan)
        bg_surf = pygame.Surface((box_width, box_height), pygame.SRCALPHA)
        pygame.draw.rect(bg_surf, (20, 20, 35, 220), (0, 0, box_width, box_height), border_radius=10)
        screen.blit(bg_surf, (box_x, box_y))
        
        # Outline Emas
        pygame.draw.rect(screen, (218, 165, 32), (box_x, box_y, box_width, box_height), 4, border_radius=10)
        
        # Render Nama NPC
        name_surf = self.font_name.render(f"[{self.npc_name}]", True, (255, 215, 0))
        screen.blit(name_surf, (box_x + 20, box_y + 15))
        
        # Render Teks Cerita
        text_surf = self.font_text.render(self.texts[self.current_index], True, (255, 255, 255))
        screen.blit(text_surf, (box_x + 20, box_y + 60))
        
        # Render Hint (Kelap-kelip)
        import math
        alpha = int(abs(math.sin(pygame.time.get_ticks() * 0.005)) * 255)
        hint_surf = self.font_hint.render("Press 'E' to continue...", True, (150, 150, 150))
        hint_surf.set_alpha(alpha)
        screen.blit(hint_surf, (box_x + box_width - 220, box_y + box_height - 30))