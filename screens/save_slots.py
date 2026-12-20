import pygame
from core.save_manager import SaveManager
from ui.fonts import load_font

class SaveSlots:
    def __init__(self, game, mode='load'):
        self.game, self.mode = game, mode
        self.title = load_font('Cinzel-Bold.ttf', 32)
        self.font = pygame.font.Font(None, 28)
        self.small = pygame.font.Font(None, 23)
        self.rows = [pygame.Rect(160, 125+i*145, 960, 125) for i in range(3)]
        self.back = pygame.Rect(40, 650, 180, 45)
        self.yes = pygame.Rect(450, 580, 180, 45)
        self.no = pygame.Rect(650, 580, 180, 45)
        self.pending = None
        self.message = 'Choose a save slot.'
        self.refresh()

    def refresh(self):
        self.entries = []
        for slot in range(1,4):
            try:
                payload, recovered = SaveManager(slot=slot).read_recoverable()
                self.entries.append(('recovery' if recovered else 'ready', payload))
            except FileNotFoundError:
                self.entries.append(('empty', None))
            except (OSError, ValueError, TypeError):
                self.entries.append(('invalid', None))

    def update(self, dt):
        pass

    def execute(self, slot):
        manager = SaveManager(slot=slot)
        try:
            if self.mode == 'save':
                manager.save(self.game)
                self.refresh()
                self.message = f'Game saved to Slot {slot}.'
            else:
                manager.load(self.game)
                from screens.world_map import WorldMap
                self.game.change_screen(WorldMap)
        except (OSError, ValueError, TypeError):
            self.message = 'Operation failed. Check save data and directory.'

    def handle_event(self, event):
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1 or self.game.transition.active:
            return
        if self.pending is not None:
            if self.yes.collidepoint(event.pos):
                slot, self.pending = self.pending, None
                self.execute(slot)
            elif self.no.collidepoint(event.pos):
                self.pending = None
                self.message = 'Cancelled.'
            return
        if self.back.collidepoint(event.pos):
            if self.mode == 'continue':
                from screens.main_menu import MainMenu
                self.game.change_screen(MainMenu)
            else:
                from screens.world_map import WorldMap
                self.game.change_screen(WorldMap)
            return
        for i, rect in enumerate(self.rows):
            if rect.collidepoint(event.pos):
                status, _ = self.entries[i]
                if self.mode == 'save' and status == 'empty':
                    self.execute(i+1)
                elif self.mode == 'save' or (self.mode == 'load' and status in ('ready', 'recovery')):
                    self.pending = i+1
                    self.message = 'Overwrite this slot?' if self.mode == 'save' else 'Replace current unsaved progress?'
                elif status in ('ready', 'recovery'):
                    self.execute(i+1)
                else:
                    self.message = 'No valid save in this slot.'
                return

    def draw(self, screen):
        screen.fill((15,23,36))
        gold = (220,185,115)
        def text(label, pos, font=self.font, color=gold):
            img = font.render(label, True, color)
            screen.blit(img, img.get_rect(center=pos))
        def button(rect, label):
            pygame.draw.rect(screen,(34,45,60),rect,border_radius=8)
            pygame.draw.rect(screen,gold,rect,2,border_radius=8)
            text(label,rect.center)
        text('SAVE GAME' if self.mode == 'save' else 'CONTINUE YOUR JOURNEY', (640,55), self.title)
        for i,(rect,(status,payload)) in enumerate(zip(self.rows,self.entries),1):
            pygame.draw.rect(screen,(34,45,60),rect,border_radius=8)
            pygame.draw.rect(screen,gold,rect,2,border_radius=8)
            text(f'SLOT {i}',(250,rect.centery))
            if status == 'recovery':
                text('BACKUP READY',(250,rect.centery+28),self.small)
            if payload:
                hero=payload['player_team'][0]; data=payload['game_data']
                text(f"{hero['name'][:25]} | {hero['class_type'].title()} | Level {hero['level']}",(640,rect.y+30))
                text(f"Gold: {data.get('gold',0)} | Chapters: {len(data.get('completed_chapters',[]))}/5 | Lives: {data.get('lives',3)}/3",(640,rect.y+60))
                text(f"Saved: {str(payload.get('saved_at','Unknown'))[:25]} UTC",(640,rect.y+90),self.small)
            else:
                text('EMPTY SLOT' if status=='empty' else 'INVALID SAVE',(640,rect.centery))
        text(self.message,(640,550))
        if self.pending is not None:
            button(self.yes,'CONFIRM'); button(self.no,'CANCEL')
        button(self.back,'BACK')