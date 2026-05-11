import pygame
import sys
from game import Game
from ui import UI

def main():
    pygame.init()
    game = Game()
    ui = UI(game)
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            ui.handle_event(event)
        
        ui.draw()
        game.update()
        pygame.display.flip()
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
