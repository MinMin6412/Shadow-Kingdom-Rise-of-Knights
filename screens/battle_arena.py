from core.save_manager import auto_save
from combat.equipment import Equipment
from combat.achievements import Achievements
from combat.boss_ai import BossAI
from combat.boss import create_shadow_king
from combat.campaign_records import CampaignRecords
from combat.campaign import Campaign
from combat.chapter_balance import chapter_balance
from combat.progression import Progression
from combat.battle_result import BattleStats
from combat.inventory import Inventory
from effects.battle_animation import BattleAnimation
from effects.sprite_animator import SpriteAnimator
from effects.death_sequence import DeathSequence
from effects.battlefield_environment import BattlefieldEnvironment
from effects.battlefield_camera import BattlefieldCamera
from effects.cinematic_effects import CinematicEffects
from combat.skill_system import SkillSystem
import pygame

from combat.turn_manager import TurnManager
from combat.target_manager import TargetManager
from combat.enemy_ai import EnemyAI
from settings import SCREEN_WIDTH, SCREEN_HEIGHT, BACKGROUND_DIR, BASE_DIR
from data.character_data import CHARACTER_CLASSES
from core.asset_manager import AssetManager
from combat.combat_engine import CombatEngine

from ui.button import Button
from ui.cinematic_hud import CinematicHUD
from ui.fonts import load_font
from ui.text_effects import metallic_text


class BattleArena:

    def __init__(self, game):

        self.game = game
        self.chapter = game.game_data.get("active_chapter", 1)
        self.chapter_config = chapter_balance(self.chapter)

        self.width = SCREEN_WIDTH
        self.height = SCREEN_HEIGHT

        self.assets = AssetManager()

        self.gold = (220, 185, 115)
        self.white = (240, 240, 245)

        self.round_number = 1

        self.message = "The battle is about to begin."

        self.title_font = load_font(
            "Cinzel-Bold.ttf", 32
        )

        self.button_font = load_font(
            "Cinzel-Bold.ttf", 18
        )

        self.name_font = pygame.font.Font(None, 25)
        self.small_font = pygame.font.Font(None, 20)

        self.title = metallic_text(
            self.title_font,
            f"CHAPTER {self.chapter}: {Campaign.CHAPTERS[self.chapter-1].upper()}"
        )

        self.player_team = []
        self.enemy_team = []

        self.artworks = {}
        self.animation = BattleAnimation()
        self.cinematic = CinematicEffects(self.chapter, self.width, self.height)
        self.boss_ai = BossAI()
        self.inventory = Inventory()
        self.inventory_open = False
        self.stats = BattleStats()
        self.result = None
        self.result_age = 0.0
        self.revival_flash = 0.0
        self.death_sequence = None
        self.boss_fade = 0.0
        self.battle_started_at = pygame.time.get_ticks()
        self.damage_font = pygame.font.Font(None, 40)

        self.create_battle_teams()
        self.game.game_data.setdefault("lives", 3)

        self.combat = CombatEngine(
            self.player_team,
            self.enemy_team
        )

        self.turn_manager = TurnManager(
            self.player_team, self.enemy_team
        )
        self.target_manager = TargetManager(self.enemy_team)
        self.enemy_hitboxes = []
        self.enemy_turn_delay = 900
        self.turn_started_at = pygame.time.get_ticks()
        self.enemy_action_done = False

        self.load_artworks()
        self.load_combat_poses()
        self.hud = CinematicHUD(self.artworks, self.name_font, self.small_font, self.button_font)
        self.ground_shadow = pygame.Surface((190, 48), pygame.SRCALPHA)
        for i in range(24):
            pygame.draw.ellipse(self.ground_shadow, (5, 8, 12, 5 + i * 5),
                                (i * 2, i // 2, 190 - i * 4, 48 - i))

        self.background = self.create_background()
        self.environment = BattlefieldEnvironment(self.chapter, self.width, self.height)
        self.camera = BattlefieldCamera(self.width, self.height)
        self.camera_scene = pygame.Surface((self.width, self.height))

        self.buttons = []

        actions = [
            "ATTACK",
            "SKILL",
            "DEFEND",
            "ITEMS"
        ]

        for index, action in enumerate(actions):

            button = Button(
                40 + index * 305,
                645,
                285,
                48,
                action,
                self.button_font
            )

            self.buttons.append(button)

        self.back_button = Button(
            20, 15, 110, 38,
            "BACK",
            self.button_font
        )
    def create_battle_teams(self):

        manager = self.game.team_manager

        for member in manager.player_team:

            fighter = self.create_fighter(
                member, "player"
            )

            self.player_team.append(fighter)

        if self.chapter == 5:
            self.enemy_team.append(create_shadow_king())
            return

        for member in manager.enemy_team:

            fighter = self.create_fighter(
                member, "enemy"
            )

            self.enemy_team.append(fighter)


    def create_fighter(self, member, side):

        class_type = member["class_type"]

        data = CHARACTER_CLASSES[class_type]
        level = self.chapter_config.level if side == "enemy" else member["level"]
        stats = Progression.scaled_stats(data, level)
        if side == "player":
            stats = Equipment.apply_stats(member, stats)

        return {
            "name": member["name"],
            "class_type": class_type,
            "level": level,
            "xp": member.get("xp", 0),
            "side": side,

            "hp": stats["hp"],
            "max_hp": stats["hp"],

            "mana": stats["mana"],
            "max_mana": stats["mana"],

            "attack": stats["attack"],
            "defense": stats["defense"],
            "speed": stats["speed"],

            "skill": data["skill"],
            "color": data["color"],

            "alive": True,
            "defending": False
        }

    def load_artworks(self):

        for class_type in CHARACTER_CLASSES:

            original = self.assets.load_character(
                class_type
            )

            bounds = original.get_bounding_rect(min_alpha=12)
            if bounds.width and bounds.height:
                original = original.subsurface(bounds).copy()
            scale = min(
                340 / original.get_width(),
                340 / original.get_height()
            )

            size = (
                max(1, int(original.get_width() * scale)),
                max(1, int(original.get_height() * scale))
            )

            artwork = pygame.transform.smoothscale(
                original, size
            )

            self.artworks[
                (class_type, "player")
            ] = artwork

            enemy_artwork = pygame.transform.flip(
                artwork, True, False
            )

            enemy_artwork = enemy_artwork.copy()
            enemy_artwork.fill((115, 105, 135, 255), special_flags=pygame.BLEND_RGBA_MULT)
            self.artworks[
                (class_type, "enemy")
            ] = enemy_artwork

        if self.chapter == 5:
            original = self.artworks[("warrior", "enemy")]
            self.artworks[("boss", "enemy")] = pygame.transform.smoothscale(
                original, (int(original.get_width() * 1.12), int(original.get_height() * 1.12)))

        # Dedicated enemy art, already facing left. Keep original fallback.
        for name, keys, height in (
            ("dark_knight", [(c, "enemy") for c in CHARACTER_CLASSES], 340),
            ("shadow_king", [("boss", "enemy")], 380),
        ):
            try:
                image = pygame.image.load(str(BASE_DIR / "assets" / "enemies" / name / "artwork.png")).convert_alpha()
            except (OSError, pygame.error):
                continue
            bounds = image.get_bounding_rect(min_alpha=12)
            if not bounds.width or not bounds.height:
                continue
            image = image.subsurface(bounds).copy()
            scale = min(height / image.get_height(), 440 / image.get_width())
            image = pygame.transform.smoothscale(image, (max(1, round(image.get_width()*scale)), max(1, round(image.get_height()*scale))))
            for key in keys:
                self.artworks[key] = image

    def load_combat_poses(self):
        self.combat_poses = {}
        self.sprite_animators = {c: SpriteAnimator(BASE_DIR / "assets" / "characters" / c, 370) for c in CHARACTER_CLASSES}
        self.sprite_animators["dark_knight"] = SpriteAnimator(BASE_DIR / "assets" / "enemies" / "dark_knight", 370)
        self.sprite_animators["shadow_king"] = SpriteAnimator(BASE_DIR / "assets" / "enemies" / "shadow_king", 400)
        for class_type in ("warrior", "tanker", "assassin", "mage"):
            folder = BASE_DIR / "assets" / "characters" / class_type
            for pose in ("idle", "run", "attack", "hit", "defend", "death"):
                try:
                    image = pygame.image.load(str(folder / f"{pose}.png")).convert_alpha()
                except (OSError, pygame.error):
                    continue
                # Keep a consistent body scale across wide attack and death poses.
                scale = 0.72
                image = pygame.transform.smoothscale(image, (max(1, round(image.get_width()*scale)), max(1, round(image.get_height()*scale))))
                self.combat_poses[(class_type, pose)] = image

    def combat_pose(self, fighter):
        pose = "idle"
        progress = pygame.time.get_ticks() / 1000 / 1.0
        loop = True
        reverse = False
        anim = self.animation
        t = anim.elapsed
        struck = anim.active and any(target is fighter for target, _ in anim.hits)
        if not fighter["alive"] and not (struck and t < anim.IMPACT):
            pose, loop = "death", False
            progress = (t - anim.IMPACT) / (anim.DURATION - anim.IMPACT) if struck else 1
            if self.death_sequence and self.death_sequence.fighter is fighter:
                progress = 1.0
        elif anim.active and fighter is anim.attacker:
            pose, loop = anim.pose(), False
            progress, reverse = anim.pose_progress()
        elif anim.damage(fighter) is not None:
            pose, loop = "hit", False
            progress = (t-anim.IMPACT)/.30
        elif fighter.get("defending"):
            pose, loop, progress = "defend", False, 1
        animator = self.sprite_animators.get("shadow_king" if fighter["class_type"] == "boss" else "dark_knight" if fighter["side"] == "enemy" else fighter["class_type"])
        if animator:
            frame = animator.frame(pose, progress, reverse, loop)
            if frame is not None:
                return frame
        if fighter["side"] == "enemy":
            return None
        return self.combat_poses.get((fighter["class_type"], pose), self.combat_poses.get((fighter["class_type"], "idle")))

    def create_background(self):
        path = BACKGROUND_DIR / f"battle_chapter_{self.chapter:02d}.jpg"
        try:
            artwork = pygame.image.load(str(path)).convert()
            background = pygame.transform.smoothscale(artwork, (self.width, self.height))
            # Cached translucent header for readable battle information.
            shade = pygame.Surface((self.width, 210), pygame.SRCALPHA)
            for y in range(210):
                pygame.draw.line(shade, (8, 12, 20, int(190 * (1 - y / 210))),
                                 (0, y), (self.width, y))
            background.blit(shade, (0, 0))
            return background
        except (OSError, pygame.error):
            # Keep the original arena usable when an image is unavailable.
            pass


        background = pygame.Surface(
            (self.width, self.height)
        )

        # Sky gradient
        for y in range(self.height):

            ratio = y / self.height

            color = (
                *(min(255, int(c + ratio * boost))
                  for c, boost in zip(self.chapter_config.sky, (22, 30, 40))),
            )

            pygame.draw.line(
                background,
                color,
                (0, y),
                (self.width, y)
            )

        # Battlefield ground
        pygame.draw.rect(
            background,
            self.chapter_config.ground,
            (0, 440, self.width, 280)
        )

        pygame.draw.line(
            background,
            self.chapter_config.horizon,
            (0, 440),
            (self.width, 440),
            2
        )

        return background

    def draw_text(
        self, screen, text, font, color, x, y
    ):

        surface = font.render(
            str(text), True, color
        )

        rect = surface.get_rect(
            center=(x, y)
        )

        screen.blit(surface, rect)


    def draw_bar(
        self, screen, x, y,
        width, height,
        current, maximum, color
    ):

        ratio = (
            current / maximum
            if maximum > 0 else 0
        )

        ratio = max(0, min(1, ratio))

        pygame.draw.rect(
            screen,
            (35, 40, 50),
            (x, y, width, height),
            border_radius=3
        )

        fill_width = int(width * ratio)

        if fill_width > 0:

            pygame.draw.rect(
                screen,
                color,
                (x, y, fill_width, height),
                border_radius=3
            )

        pygame.draw.rect(
            screen,
            (120, 130, 145),
            (x, y, width, height),
            width=1,
            border_radius=3
        )

    def draw_fighter(self, screen, fighter, x, y):

        class_type = fighter["class_type"]
        side = fighter["side"]

        artwork = self.artworks[
            (class_type, side)
        ]

        pose = self.combat_pose(fighter)
        if pose is not None:
            artwork = pose

        x += self.animation.offset(fighter)

        # Soft contact shadow, anchored to the character's feet.
        screen.blit(self.ground_shadow, self.ground_shadow.get_rect(center=(x, y - 3)))
        artwork_rect = artwork.get_rect(midbottom=(x, y))
        if side == "enemy" and fighter["alive"]:
            self.enemy_hitboxes.append((artwork_rect.copy(), fighter))

        if fighter["alive"]:

            screen.blit(
                artwork, artwork_rect
            )

        else:

            defeated_artwork = artwork.copy()

            seq = self.death_sequence
            if seq and seq.fighter is fighter and seq.boss:
                defeated_artwork.set_alpha(int(255 * max(0, 1 - seq.elapsed / seq.duration)))
            else:
                defeated_artwork.set_alpha(max(0, int(255 * (1 - self.boss_fade / 1.5))) if class_type == "boss" else (255 if pose is not None else 65))

            screen.blit(
                defeated_artwork,
                artwork_rect
            )

            self.draw_text(
                screen,
                "DEFEATED",
                self.button_font,
                (230, 80, 80),
                x,
                y - 120
            )

        damage = self.animation.damage(fighter)
        if damage is not None:
            progress = (self.animation.elapsed - self.animation.IMPACT) / (self.animation.DURATION - self.animation.IMPACT)
            color = (255, 100, 100)
            if self.animation.action == "skill":
                color = self.animation.attacker["color"]
                pygame.draw.ellipse(screen, color, artwork_rect.inflate(12, 12), 2)
            critical = getattr(self.animation, "critical", False)
            label = self.damage_font.render(f"CRITICAL -{damage}" if critical else f"-{damage}", True, (255, 210, 90) if critical else color)
            label.set_alpha(int(255 * max(0, 1 - progress)))
            screen.blit(label, label.get_rect(center=(x, artwork_rect.top - 15 - int(45 * progress))))
        if self.animation.active and fighter is self.animation.attacker and self.animation.action == "guard":
            pygame.draw.ellipse(screen, (90, 210, 230), artwork_rect.inflate(16, 12), 3)

        if fighter.get("rage") and fighter["alive"]:
            pygame.draw.ellipse(screen, (225, 65, 85), artwork_rect.inflate(24, 18), 2)

    def draw_fighter_hud(self, screen, fighter, x):
        self.hud.fighter(screen, fighter, x, self.game.game_data.get("lives", 3),
                         Progression.required_xp(fighter["level"]))

    def draw_teams(self, screen):

        player_positions = [
            (340, 552)
        ]

        enemy_positions = [
            (940, 552)
        ]

        if self.chapter == 5:
            enemy_positions = [(940, 552)]

        fighters = []

        for fighter, position in zip(
            self.player_team,
            player_positions
        ):

            fighters.append(
                (fighter, position)
            )

        for fighter, position in zip(
            self.enemy_team,
            enemy_positions
        ):

            fighters.append(
                (fighter, position)
            )

        # Draw back characters first
        fighters.sort(
            key=lambda item: item[1][1]
        )

        for fighter, position in fighters:

            self.draw_fighter(
                screen,
                fighter,
                position[0],
                position[1]
            )

    def start_animation(self, attacker, before, action):
        hits = [(fighter, hp - fighter["hp"]) for fighter, hp in before
                if hp > fighter["hp"]]
        self.animation.start(attacker, hits, action, distance=600, reach=145 if attacker.get("class_type") == "boss" else 110)
        self.animation.critical = bool(getattr(self, "_critical_hit", False)) if action == "attack" else False
        # Combat has calculated the outcome; defer HP/alive and outcome until impact.
        self._pending_damage = [(f, f["hp"], f["alive"]) for f, _ in hits]
        self._pending_before = list(before)
        self._pending_outcome = (self.combat.battle_finished, self.combat.winner)
        for f, hp in before:
            if any(target is f for target, _ in hits):
                f["hp"], f["alive"] = hp, hp > 0
        if hits:
            self.combat.battle_finished, self.combat.winner = False, None
        self._impact_pending = bool(hits)
        kind = attacker.get("class_type", "warrior")
        if attacker.get("side") == "enemy" and kind != "boss":
            kind = "dark_knight"
        sound = "guard" if action == "guard" else f"{kind}_{'skill' if action == 'skill' else 'attack'}"
        self.game.audio.play_sound(sound)

    def commit_impact(self):
        if not getattr(self, "_impact_pending", False):
            return False
        self._impact_pending = False
        for fighter, hp, alive in self._pending_damage:
            fighter["hp"], fighter["alive"] = hp, alive
        self.combat.battle_finished, self.combat.winner = self._pending_outcome
        self.stats.record(self._pending_before)
        self._pending_damage = []
        self._pending_before = []
        return True

    def advance_turn(self):

        if self.combat.battle_finished:

            if self.combat.winner == "player":
                self.message = "VICTORY!"

            elif self.combat.winner == "enemy":
                self.message = "DEFEAT!"

            else:
                self.message = "DRAW!"

            return

        fighter = self.turn_manager.next_turn()

        self.round_number = self.turn_manager.round_number
        self.combat.round_number = (
            self.turn_manager.round_number
        )

        self.turn_started_at = (
            pygame.time.get_ticks()
        )

        self.enemy_action_done = False

        if fighter:

            self.message = (
                f"{fighter['name']}'s turn"
            )

    def update_enemy_turn(self):

        if self.combat.battle_finished:
            return

        if not self.turn_manager.is_enemy_turn():
            return

        if self.enemy_action_done:
            return

        current_time = pygame.time.get_ticks()

        elapsed = (
            current_time - self.turn_started_at
        )

        if elapsed < self.enemy_turn_delay:
            return

        attacker = (
            self.turn_manager.get_current_fighter()
        )

        targets = self.combat.get_alive_players()

        if not targets:
            return

        if attacker["class_type"] == "boss":
            self.enemy_action_done = True
            before = [(f, f["hp"]) for f in self.player_team]
            action = self.boss_ai.act(self.combat, attacker)
            if action:
                kind, self.message = action
                self.start_animation(attacker, before, kind)
            return

        defender = EnemyAI.choose_target(attacker, self.player_team)
        if defender is None:
            return

        self.enemy_action_done = True
        before = [(f, f["hp"]) for f in self.player_team]

        result = self.combat.attack(
            attacker,
            defender
        )

        if result:

            self.message = (
                f"{result['attacker']} attacks "
                f"{result['defender']} "
                f"for {result['damage']} damage!"
            )

        self._critical_hit = bool(result and result.get("critical"))
        self.start_animation(attacker, before, "attack")

    def draw_turn_order(self, screen):

        fighters = (
            self.turn_manager.get_upcoming_turns()
        )

        if not fighters:
            return

        font = pygame.font.Font(None, 20)

        card_width = 110
        card_height = 34
        gap = 8

        total_width = (
            len(fighters) * card_width
            + (len(fighters) - 1) * gap
        )

        start_x = (
            screen.get_width() - total_width
        ) // 2

        y = 100

        for index, fighter in enumerate(fighters):

            x = start_x + index * (
                card_width + gap
            )

            rect = pygame.Rect(
                x,
                y,
                card_width,
                card_height
            )

            if index == 0:

                border_color = (255, 215, 120)
                bg_color = (75, 65, 45)

            elif fighter["side"] == "player":

                border_color = (80, 170, 240)
                bg_color = (25, 45, 75)

            else:

                border_color = (220, 90, 100)
                bg_color = (65, 30, 45)

            pygame.draw.rect(
                screen,
                bg_color,
                rect,
                border_radius=5
            )

            pygame.draw.rect(
                screen,
                border_color,
                rect,
                2,
                border_radius=5
            )

            name = fighter["name"][:13]

            text = font.render(
                name,
                True,
                (240, 240, 240)
            )

            text_rect = text.get_rect(
                center=rect.center
            )

            screen.blit(text, text_rect)

    def handle_event(self, event):

        if self.result is not None:
            self.handle_result(event)
            return
        if self.combat.battle_finished:
            return

        if self.death_sequence or self.animation.active or self.game.transition.active:
            return

        if self.back_button.is_clicked(event):

            self.game.audio.play_sound("click")

            from screens.world_map import WorldMap

            self.game.change_screen(
                WorldMap
            )

            return

        if self.combat.battle_finished:
            return

        if self.animation.active or not self.turn_manager.is_player_turn():
            return

        attacker = (
            self.turn_manager.get_current_fighter()
        )

        if self.inventory_open:
            self.handle_inventory(event, attacker)
            return

        enemies = self.combat.get_alive_enemies()

        if not attacker or not enemies:
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for rect, fighter in reversed(self.enemy_hitboxes):
                if rect.collidepoint(event.pos) and self.target_manager.select_target(fighter):
                    self.message = f"Target: {fighter['name']}"
                    self.game.audio.play_sound("click")
                    return

        defender = self.target_manager.get_selected_target()
        if defender is None:
            return

        for index, button in enumerate(self.buttons):

            if not button.is_clicked(event):
                continue

            self.game.audio.play_sound("click")

            before = [(f, f["hp"]) for f in self.player_team + self.enemy_team]

            # Normal Attack
            if index == 0:

                result = self.combat.attack(
                    attacker,
                    defender
                )

                if result:
                    self.message = f"{attacker['name']} attacks for {result['damage']} damage!"
                    self._critical_hit = bool(result.get("critical"))
                    self.start_animation(attacker, before, "attack")

            # Special Skill
            elif index == 1:

                success, self.message = SkillSystem.use(
                    self.combat, attacker, defender
                )
                if success:
                    self.start_animation(attacker, before, "guard" if attacker["class_type"] == "tanker" else "skill")

            # Defend
            elif index == 2:

                if self.combat.defend(attacker):

                    self.start_animation(attacker, before, "guard")

            # Items
            elif index == 3:

                self.inventory_open = True

            return


    def inventory_rects(self):
        x = self.width // 2 - 230
        y = self.height // 2 - 155
        return [pygame.Rect(x + 20, y + 75 + i * 58, 420, 48)
                for i in range(4)]

    def handle_inventory(self, event, attacker):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.inventory_open = False
            return
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return
        for i, rect in enumerate(self.inventory_rects()):
            if not rect.collidepoint(event.pos):
                continue
            if i == 3:
                self.inventory_open = False
                return
            key = list(self.inventory.ITEMS)[i]
            success, self.message = self.inventory.use(key, attacker)
            if success:
                self.game.audio.play_sound("potion")
                self.combat.add_log(self.message)
                self.inventory_open = False
                message = self.message
                self.advance_turn()
                self.message = message
            return

    def draw_inventory(self, screen):
        overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 175))
        screen.blit(overlay, (0, 0))
        x = self.width // 2 - 230
        y = self.height // 2 - 155
        panel = pygame.Rect(x, y, 460, 365)
        pygame.draw.rect(screen, (18, 26, 43), panel, border_radius=12)
        pygame.draw.rect(screen, self.gold, panel, 2, border_radius=12)
        self.draw_text(screen, "TEAM INVENTORY", self.button_font,
                       self.gold, self.width // 2, y + 25)
        fighter = self.turn_manager.get_current_fighter()
        self.draw_text(screen, f"Using on: {fighter['name']}", self.small_font,
                       self.white, self.width // 2, y + 50)
        mouse = pygame.mouse.get_pos()
        labels = [f"{name}  +{hp} HP / +{mp} MP   x{self.inventory.quantities[key]}"
                  for key, (name, hp, mp) in self.inventory.ITEMS.items()]
        labels.append("CLOSE")
        for rect, label in zip(self.inventory_rects(), labels):
            color = (65, 59, 45) if rect.collidepoint(mouse) else (32, 43, 62)
            pygame.draw.rect(screen, color, rect, border_radius=6)
            pygame.draw.rect(screen, self.gold, rect, 1, border_radius=6)
            self.draw_text(screen, label, self.small_font, self.white,
                           rect.centerx, rect.centery)
        self.draw_text(screen, self.message, self.small_font, self.gold,
                       self.width // 2, y + 330)

    def update(self, dt):
        self.cinematic.update(dt)
        if self.game.particles_enabled:
            self.environment.update(dt)
        self.camera.update(dt, self.animation, self.death_sequence, self.result is not None)
        self.revival_flash = max(0.0, self.revival_flash - max(0, dt))

        if self.result is not None:
            self.result_age += max(0, dt)
            return

        mouse_pos = pygame.mouse.get_pos()

        self.back_button.update(
            mouse_pos, dt
        )

        for button in self.buttons:

            button.update(
                mouse_pos, dt
            )

        if self.chapter == 5 and not self.combat.battle_finished and not self.animation.active:
            was_raging = self.enemy_team[0].get("rage", False)
            self.boss_ai.update_rage(self.enemy_team[0], self.combat)
            if not was_raging and self.enemy_team[0].get("rage", False):
                self.game.audio.play_sound("boss_rage")
                if (BASE_DIR / "assets/audio/music/boss_rage.ogg").is_file():
                    self.game.audio.play_music("boss_rage.ogg")

        # Slow the post-impact portion of critical attacks, not the approach.
        animation_dt = max(0, dt)
        if (self.animation.active and getattr(self.animation, "critical", False)
                and self.animation.IMPACT <= self.animation.elapsed < self.animation.IMPACT + .12):
            animation_dt *= .45
        if (self.animation.active and getattr(self, "_impact_pending", False)
                and self.animation.elapsed + animation_dt >= self.animation.IMPACT):
            self.commit_impact()
            self.game.audio.play_sound("critical" if getattr(self, "_critical_hit", False) else "hit")
            if self.animation.attacker and self.animation.attacker.get("side") == "enemy":
                self.game.audio.play_sound("enemy_impact")
            self._critical_hit = False
            if any(not fighter["alive"] for fighter, _ in self.animation.hits):
                self.game.audio.play_sound("death")
        if self.death_sequence is not None:
            if not self.death_sequence.update(dt):
                return
            sequence = self.death_sequence
            self.death_sequence = None
            from combat.lives import resolve_death
            lost = resolve_death(self.game.game_data, self.combat)
            if lost:
                auto_save(self.game)
            if sequence.boss:
                self.boss_fade = 1.5
            self.advance_turn()
            if lost and self.game.game_data["lives"] > 0:
                self.game.audio.play_sound("revival")
                self.revival_flash = .85
                self.message = f"REVIVED! {self.game.game_data['lives']} lives remaining."
        elif self.animation.update(animation_dt):
            dead = next((f for f, _ in self.animation.hits if not f['alive']), None)
            if dead is not None and self.combat.battle_finished:
                revive = dead['side'] == 'player' and self.game.game_data.get('lives', 3) > 1
                self.death_sequence = DeathSequence(dead, revive)
                self.message = 'SOUL AWAKENING...' if revive else 'THE SHADOW KING FALLS' if self.death_sequence.boss else 'FALLEN'
                return
            self.advance_turn()
        elif not self.animation.active:
            self.update_enemy_turn()
        if self.combat.battle_finished and not self.animation.active:
            if self.chapter == 5 and self.combat.winner == "player" and self.boss_fade < 1.5:
                self.boss_fade += max(0, dt)
                return
            self.inventory_open = False
            self.result = self.stats.finish(
                self.combat.winner, self.enemy_team, self.round_number,
                (pygame.time.get_ticks() - self.battle_started_at) / 1000,
                chapter=self.chapter)
            Campaign(self.game.game_data).complete(
                self.chapter, self.combat.winner)
            Achievements.apply(self.game.game_data, self.chapter, self.result)
            Progression.collect(self.game.game_data,
                                self.game.team_manager.player_team, self.result)
            CampaignRecords(self.game.game_data).record(self.chapter, self.result)
            self.result["save_status"] = auto_save(self.game)
            self.game.audio.battle_outcome(self.combat.winner)
            return
        self.target_manager.hovered_target = None
        if not self.combat.battle_finished and self.turn_manager.is_player_turn():
            for rect, fighter in reversed(self.enemy_hitboxes):
                if fighter["alive"] and rect.collidepoint(mouse_pos):
                    self.target_manager.hovered_target = fighter
                    break

    def draw(self, screen):

        self.enemy_hitboxes.clear()

        scene = self.camera_scene
        scene.fill((0, 0, 0))
        scene.blit(self.background, (0, 0))
        if self.game.particles_enabled:
            self.environment.draw(scene)
        self.draw_teams(scene)
        self.cinematic.draw_impact(scene, self.animation)
        if self.death_sequence:
            seq = self.death_sequence
            seq.draw(scene, 340 if seq.fighter["side"] == "player" else 940, 552)
        self.camera.render(scene, screen, self.enemy_hitboxes, self.cinematic.shake(self.animation))

        # Battlefield title
        screen.blit(
            self.title,
            self.title.get_rect(
                center=(self.width // 2, 35)
            )
        )

        for fighter in self.player_team:
            self.draw_fighter_hud(screen, fighter, 28)
        for fighter in self.enemy_team:
            self.draw_fighter_hud(screen, fighter, self.width - 368)
        self.draw_text(screen, f"ROUND {self.round_number:02d}", self.button_font,
                       self.gold, self.width // 2, 85)

        self.hud.controls(screen, self.buttons, self.message,
                          not self.death_sequence and not self.animation.active and not self.combat.battle_finished
                          and self.turn_manager.is_player_turn())

        self.back_button.draw(screen)

        if not self.combat.battle_finished:
            self.draw_turn_order(screen)

        if self.inventory_open:
            self.draw_inventory(screen)

        if self.revival_flash > 0 and self.result is None:
            flash = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
            flash.fill((255, 205, 90, int(85 * self.revival_flash / 0.85)))
            screen.blit(flash, (0, 0))
            self.draw_text(screen, f"REVIVED — {self.game.game_data.get('lives', 0)}/3 LIVES", self.title_font, self.white, self.width // 2, 220)

        if self.result is not None:
            self.draw_result(screen)

    def result_buttons(self):
        x = self.width // 2
        y = self.height // 2
        return [pygame.Rect(x - 245, y + 205, 235, 46),
                pygame.Rect(x + 10, y + 205, 235, 46)]

    def handle_result(self, event):
        if self.result_age < 0.65:
            return
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return
        for i, rect in enumerate(self.result_buttons()):
            if rect.collidepoint(event.pos):
                self.game.audio.play_sound("click")
                if self.game.game_data.get("ending_pending"):
                    from screens.final_ending import FinalEnding
                    self.game.change_screen(FinalEnding)
                elif i == 0:
                    if CampaignRecords(self.game.game_data).summary()['percent'] == 100 and not self.game.game_data.get('campaign_celebrated'):
                        from screens.campaign_progress import CampaignProgress
                        self.game.change_screen(CampaignProgress)
                    else:
                        from screens.world_map import WorldMap
                        self.game.change_screen(WorldMap)
                else:
                    from screens.main_menu import MainMenu
                    self.game.change_screen(MainMenu)
                return

    def draw_result(self, screen):
        r = self.result
        overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, int(215 * min(1, self.result_age / 0.65))))
        screen.blit(overlay, (0, 0))
        x, y = self.width // 2, self.height // 2
        panel = pygame.Rect(x - 285, y - 280, 570, 560)
        pygame.draw.rect(screen, (15, 16, 23), panel, border_radius=14)
        victory = r['title'] == 'VICTORY'
        glow = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        import math
        for i in range(32):
            angle = i * 2.39996
            radius = 290 + (i * 17) % 95
            px = int(x + math.cos(angle) * radius)
            py = int(y + math.sin(angle) * radius - (self.result_age * 20 + i * 7) % 45)
            pygame.draw.circle(glow, (240, 190, 90, 110) if victory else (170, 45, 60, 85), (px, py), 2 + i % 3)
        screen.blit(glow, (0, 0))
        color = self.gold if r['title'] == 'VICTORY' else (225, 125, 135)
        pygame.draw.rect(screen, color, panel, 2, border_radius=14)
        pygame.draw.rect(screen, color, panel.inflate(-12, -12), 1, border_radius=10)
        for yy in (y-205, y-98, y+190):
            pygame.draw.line(screen, color, (x-245, yy), (x+245, yy), 1)
        title = self.title_font.render('GAME OVER' if self.game.game_data.get('lives', 3) == 0 else r['title'], True, color)
        title.set_alpha(min(255, int(self.result_age * 650)))
        screen.blit(title, title.get_rect(center=(x, y - 235)))
        self.draw_text(screen, 'LEGENDARY REWARDS' if r.get('legendary') else 'BATTLE REWARDS', self.button_font, self.gold, x, y - 180)
        self.draw_text(screen, f"+{r['gold']} GOLD", self.name_font, self.gold, x-125, y-140)
        self.draw_text(screen, f"+{r['xp']} XP", self.name_font, (110,165,245), x+125, y-140)
        self.draw_text(screen, f"Total Gold: {self.game.game_data.get('gold', 0)}", self.small_font, self.gold, x, y-112)
        self.draw_text(screen, 'BATTLE STATISTICS', self.button_font, self.gold, x, y-85)
        minutes, seconds = divmod(r['seconds'], 60)
        rows = [('Damage Dealt', r['dealt']), ('Damage Received', r['received']),
                ('Enemies Defeated', f"{r['defeated']} / {r['total']}"),
                ('Battle Rounds', r['rounds']), ('Battle Duration', f'{minutes:02d}:{seconds:02d}')]
        for i, (label, value) in enumerate(rows):
            yy = y - 40 + i * 43
            pygame.draw.rect(screen, (29, 29, 39), (x-245, yy-17, 490, 34), border_radius=5)
            self.draw_text(screen, label, self.name_font, self.white, x-125, yy)
            self.draw_text(screen, value, self.name_font, self.gold, x+155, yy)
        if r.get('legendary_item'):
            self.draw_text(screen, "Unlocked: Shadow King's Blade", self.small_font, self.gold, x, y+151)
        changes = r.get('level_ups', [])
        if changes:
            label = 'LEVEL UP: ' + ', '.join(f'{name[:10]} {old}>{new}' for name, old, new in changes)
            self.draw_text(screen, label, self.small_font, (120, 225, 165), x, y+175)
        labels = ('VIEW ENDING', 'VIEW ENDING') if self.game.game_data.get('ending_pending') else ('WORLD MAP', 'MAIN MENU')
        for rect, label in zip(self.result_buttons(), labels):
            hover = rect.collidepoint(pygame.mouse.get_pos())
            pygame.draw.rect(screen, (65,59,45) if hover else (32,43,62), rect, border_radius=6)
            pygame.draw.rect(screen, self.gold, rect, 1, border_radius=6)
            self.draw_text(screen, label, self.button_font, self.gold, *rect.center)
        self.draw_text(screen, r.get("save_status", ""), self.small_font, self.white, x, self.height - 20)