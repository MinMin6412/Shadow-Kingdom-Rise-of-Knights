import pygame

class SpriteAnimator:
    ACTIONS = ('idle', 'run', 'attack', 'hit', 'defend', 'death')

    def __init__(self, folder, height=340):
        self.frames = {}
        for action in self.ACTIONS:
            frames = []
            for path in sorted((folder / action).glob('frame_*.png')):
                try:
                    image = pygame.image.load(str(path)).convert_alpha()
                    # Preserve the shared canvas and its ground anchor.
                    size = (round(image.get_width()*height/512), round(image.get_height()*height/512))
                    frames.append(pygame.transform.smoothscale(image, size))
                except (OSError, pygame.error):
                    continue
            if frames:
                self.frames[action] = frames

    def frame(self, action, progress, reverse=False, loop=False):
        frames = self.frames.get(action)
        if not frames:
            return None
        p = progress % 1 if loop else max(0, min(1, progress))
        index = min(len(frames)-1, int(p*len(frames)))
        return frames[len(frames)-1-index if reverse else index]