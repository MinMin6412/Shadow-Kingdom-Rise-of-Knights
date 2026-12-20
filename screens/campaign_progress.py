import pygame
from combat.campaign import Campaign
from combat.campaign_records import CampaignRecords
from ui.fonts import load_font
from settings import SCREEN_WIDTH, SCREEN_HEIGHT


class CampaignProgress:
    def __init__(self, game):
        self.game = game
        self.records = CampaignRecords(game.game_data)
        self.campaign = Campaign(game.game_data)
        self.title = load_font('Cinzel-Bold.ttf', 32)
        self.font = pygame.font.Font(None, 28)
        self.back = pygame.Rect(SCREEN_WIDTH//2-120, 635, 240, 48)
        if self.records.summary()['percent'] == 100:
            game.game_data['campaign_celebrated'] = True

    def update(self, dt):
        pass

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.back.collidepoint(event.pos):
            from screens.world_map import WorldMap
            self.game.change_screen(WorldMap)

    def draw(self, screen):
        screen.fill((15,23,36))
        gold = (220,185,115)
        white = (220,225,235)
        stats = self.records.summary()
        def text(value, x, y, color=white, font=None):
            img = (font or self.font).render(str(value), True, color)
            screen.blit(img, img.get_rect(center=(x,y)))
        x = SCREEN_WIDTH//2
        text('CAMPAIGN COMPLETE!' if stats['percent']==100 else 'CAMPAIGN RECORDS', x, 55, gold, self.title)
        text(f"{stats['cleared']}/5 chapters cleared | {stats['percent']:.0f}%", x, 105, gold)
        pygame.draw.rect(screen,(45,55,70),(240,130,800,12),border_radius=6)
        if stats['percent']:
            pygame.draw.rect(screen,gold,(240,130,int(800*stats['percent']/100),12),border_radius=6)
        text(f"Battles: {stats['total']}    Wins: {stats['wins']}    Defeats: {stats['defeats']}    Draws: {stats['draws']}    Win rate: {stats['rate']:.1f}%", x, 185)
        for i,name in enumerate(self.campaign.CHAPTERS,1):
            y=245+(i-1)*72
            pygame.draw.rect(screen,(30,42,59),(100,y-28,1080,56),border_radius=7)
            done=i in self.campaign.completed
            text(f'{i}. {name}',350,y)
            text('CLEARED' if done else 'AVAILABLE' if self.campaign.unlocked(i) else 'LOCKED',720,y,(110,205,155) if done else gold)
            best=self.records.best(i)
            if best:
                m,s=divmod(best['seconds'],60)
                text(f"Best: {m:02d}:{s:02d} / {best['rounds']} rounds",1000,y)
            else:
                text('No clear record',1000,y)
        pygame.draw.rect(screen,(34,45,60),self.back,border_radius=6)
        pygame.draw.rect(screen,gold,self.back,2,border_radius=6)
        text('WORLD MAP',*self.back.center,gold)