### TO-DO ###

# line hitreg
# adjust intervals
# fix small gap in between screen edge and line



import pygame
import math
import random
import sys

pygame.init()

screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
width , height = screen.get_size()
surf = pygame.Surface((width, height))

black = (0, 0, 0)
white = (255, 255, 255)
green = (0, 255, 0)
red = (255, 0, 0)
dred = (100, 0, 0)
yellow = (255, 255, 0)
spriteSize = 20
coinSize = 50
speed = 10 
scoreGap = 6

logo = pygame.image.load("logo.png")
spacetoplay = pygame.image.load("spacetoplay.png")
digitImages = {}
for d in "0123456789":
    img = pygame.image.load(f"{d}.png").convert_alpha()
    digitImages[d] = pygame.transform.scale(img, (img.get_width() * 4, img.get_height() * 4))
img = pygame.image.load("dot.png").convert_alpha()
digitImages["."] = pygame.transform.scale(img, (img.get_width() * 4, img.get_height() * 4))

# title = pygame.font.SysFont("caladea" , 300 , bold=True)
# undertitle = pygame.font.SysFont("caladea" , 50 , bold=True)
# points = pygame.font.SysFont("caladea" , 70 , bold=True)

clock = pygame.time.Clock()


class GameState:
    def __init__(self):
  
        self.pulse = []
        self.line = []

        self.pulseSpawnInterval = 0
        self.lineSpawnInterval = 0
        self.lastLine = 0
        self.lastPulse = 0


        self.coin = None
        self.coinGap = 0

        self.extraScore = 0


class Player:
    def __init__(self):
        self.x = 0.5 * width - 0.5 * spriteSize
        self.y = 0.5 * height - 0.5 * spriteSize
        self.v = speed
        self.lastDash = 0
        
        
class Pulse:
    def __init__(self):
        self.pos = (0 , 0)
        self.radius = 0
        self.deltaRadius = 0
        self.real = False
        self.spawntime = 0
        self.warningLength = 0

class Line:
    def __init__(self):
        self.startSide = ""
        self.real  = False
        self.spawntime = 0
        self.warningLength = 0
        self.pos = 0
        self.deltaPos = 0


def movement(keys, player):

    vx = (keys[pygame.K_d] - keys[pygame.K_a]) * player.v
    vy = (keys[pygame.K_s] - keys[pygame.K_w]) * player.v

    #adjustement for diagonal

    if vx != 0 and vy != 0:
        vx = vx * (math.sqrt(2) / 2)
        vy = vy * (math.sqrt(2) / 2)

    player.x += vx
    player.y += vy


def borderCheck(player):

    if player.x >= width - spriteSize:
        player.x = width - spriteSize
    elif player.x <= 0:
        player.x = 0

    if player.y >= height - spriteSize:
        player.y = height - spriteSize
    elif player.y <= 0:
        player.y = 0


def dash(keys, now, player):

    #dash cooldown

    if keys[pygame.K_SPACE] and now - player.lastDash >= 500:
        player.v = speed * 30
        player.lastDash = now


    #dash duration (1 frame)

    if now - player.lastDash >= 1:
        player.v = speed


def overlay(player):

    if player.v == speed:
        surf.set_alpha(100)
    else:
        surf.set_alpha(255)

    surf.fill((0, 0, 0))
    screen.blit(surf, (0, 0))


def distance(x1, y1, x2, y2):

    return math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)


running = True

while running:

    # resetting everything for restart

    screen.fill(black)
    state = GameState()
    player = Player()

    menu = True

    while menu:
        
        screen.fill(black)

        # menu text

        # text = title.render("DASHFRAME", True, white)
        # textRect = text.get_rect()
        # textRect.center = (width // 2, height * 0.4)
        # screen.blit(text, textRect)

        logoRect = logo.get_rect()
        logoRect.center = (width // 2, height * 0.35)
        screen.blit(logo, logoRect)

        # text = undertitle.render("PRESS SPACE TO PLAY", True, white)
        # textRect = text.get_rect()
        # textRect.center = (width // 2, height * 0.6)
        # screen.blit(text, textRect)

        spacetoplayRect = spacetoplay.get_rect()
        spacetoplayRect.center = (width // 2, height * 0.6)
        screen.blit(spacetoplay, spacetoplayRect)

        pygame.display.flip()

        keys = pygame.key.get_pressed()


        # wait til no keys are pressed
        
        while any(pygame.key.get_pressed()):
            pygame.event.pump()


        # quit options / game start

        for event in pygame.event.get():

            if event.type == pygame.QUIT:

                pygame.quit()
                sys.exit()
            
            if keys[pygame.K_ESCAPE]:

                pygame.quit()
                sys.exit()

            if keys[pygame.K_SPACE]:

                menu = False
        

    start = pygame.time.get_ticks()
    alive = True
    
    while alive:

        # refreshing variables

        keys = pygame.key.get_pressed()
        now = pygame.time.get_ticks() - start


        # quit options

        for event in pygame.event.get():

            if event.type == pygame.QUIT:

                pygame.quit()
                sys.exit()
            
            if keys[pygame.K_ESCAPE]:

                pygame.quit()
                sys.exit()
        


        ###  --- PLAYER ---  ###


        # path behind player
        
        overlay(player)


        # wasd movement and adjustement for diagonal

        movement(keys , player)


        # dash cooldown and duration

        dash(keys, now, player)


        # screen borders

        borderCheck(player)


        # draw player
      
        pygame.draw.rect(screen , green , [int(player.x) , int(player.y) , spriteSize , spriteSize])



        ### --- PULSE --- ###


        # update Interval

        state.pulseSpawnInterval = max(800, 5000 - now / 40)


        # add pulse

        if now - state.lastPulse >= state.pulseSpawnInterval and now >= state.pulseSpawnInterval:

            state.pulse.append(Pulse())
            state.pulse[-1].pos = (random.randint(0 , width) , random.randint(0 , height))
            state.pulse[-1].spawntime = now
            state.pulse[-1].warningLength = state.pulseSpawnInterval / 4
            state.pulse[-1].real = False
            state.lastPulse = now


        for pulse in state.pulse:

            # check for warning becoming pulse

            if pulse.real == False and now >= pulse.warningLength + pulse.spawntime:

                pulse.real = True
                pulse.deltaRadius = min(10, 3 + now // 40000)
                state.lastPulse = now


            # draw pulse

            if (pulse.real == False):

                if now >= pulse.spawntime + state.pulseSpawnInterval * 0.35:
                    blinkInterval = 200
                else:
                    blinkInterval = 400

                if now % blinkInterval < blinkInterval // 2:
                    pygame.draw.circle(screen, red, (pulse.pos), 20 , 50)
                else:
                    pygame.draw.circle(screen, dred, (pulse.pos), 20 , 50)

            else:

                pygame.draw.circle(screen, white, (pulse.pos), pulse.radius, 10)
                pulse.radius += pulse.deltaRadius


            # remove unnecessary pulses

            if pulse.radius > distance(0 , 0 , width , height):

                state.pulse.remove(pulse)


            # hitreg

            if -10 >= distance(player.x + spriteSize/2 , player.y + spriteSize/2 , pulse.pos[0] , pulse.pos[1]) - pulse.radius <= 10 and player.v == speed:
            
                alive = False



        ###  --- LINE --- ###


        #update Interval
        
        state.lineSpawnInterval = max(2000, 4000 - now / 30)


        if now - state.lastLine >= state.lineSpawnInterval and now >= state.lineSpawnInterval:

            # add line

            state.line.append(Line())

            randomSide = random.choice(["top" , "right" , "bottom" , "left"])
            
            if randomSide == "top":
                state.line[-1].pos = ((0 , 5) , (width , 5))
                state.line[-1].startSide = ("top")

            if randomSide == "bottom":
                state.line[-1].pos = ((0 , height - 5) , (width , height - 5))
                state.line[-1].startSide = ("bottom")

            if randomSide == "right":
                state.line[-1].pos = ((width - 5 , 0) , (width - 5 , height))
                state.line[-1].startSide = ("right")

            if randomSide == "left":
                state.line[-1].pos = ((5 , 0) , (5 , height))
                state.line[-1].startSide = ("left")

            state.line[-1].spawntime = now
            state.line[-1].warningLength = state.pulseSpawnInterval / 4
            state.line[-1].real = False
            state.lastLine = now


        for line in state.line:

            # check for warning becoming line

            if line.real == False and now >= line.warningLength + line.spawntime:

                line.real = True
                line.deltaPos = min(10, 3 + now // 40000)
                state.lastLine = now


            # draw line

            if (line.real == False):

                if now >= line.spawntime + state.lineSpawnInterval * 0.35:
                    blinkInterval = 200
                else:
                    blinkInterval = 400

                if now % blinkInterval < blinkInterval // 2:
                    pygame.draw.line(screen , red , line.pos[0] , line.pos[1] , 10)
                else:
                    pygame.draw.line(screen , dred , line.pos[0] , line.pos[1] , 10)

            else:

                pygame.draw.line(screen, white, line.pos[0], line.pos[1], 10)

                if line.startSide == "top":
                    line.pos = (line.pos[0][0] , line.pos[0][1] + line.deltaPos) , (line.pos[1][0] , line.pos[1][1] + line.deltaPos)
                elif line.startSide == "bottom":
                    line.pos = (line.pos[0][0] , line.pos[0][1] - line.deltaPos) , (line.pos[1][0] , line.pos[1][1] - line.deltaPos)
                elif line.startSide == "right":
                    line.pos = (line.pos[0][0] - line.deltaPos , line.pos[0][1]) , (line.pos[1][0] - line.deltaPos , line.pos[1][1])
                elif line.startSide == "left":
                    line.pos = (line.pos[0][0] + line.deltaPos , line.pos[0][1]) , (line.pos[1][0] + line.deltaPos , line.pos[1][1])

            
            # remove unnecessary lines
        
            if line.startSide == "top" and line.pos[0][1] > height + 100:
                state.line.remove(line)

            elif line.startSide == "bottom" and line.pos[0][1] < -100:
                state.line.remove(line)

            elif line.startSide == "right" and line.pos[0][0] < -100:
                state.line.remove(line)

            elif line.startSide == "left" and line.pos[0][0] > width + 100:
                state.line.remove(line)

                
            # hitreg

            if line.startSide in ("top" , "bottom") and -10 >= line.pos[0][1] - player.y <= 10:
                alive = False

            elif line.startSide in ("left" , "right") and -10 >= line.pos[0][0] - player.x <= 10:
                        alive = False
                

        ### --- COIN --- ###


        # add coin

        if now >= 60000 and state.coin == None and now - state.coinGap >= 5000:

            state.coin = (random.randint(0 , width - coinSize) , random.randint(0 , height - coinSize))

           
        if state.coin != None:

            pygame.draw.rect(screen , yellow , [state.coin[0] , state.coin[1] , coinSize , coinSize])


        # coin reg
        
        if state.coin != None:

            coinRect = pygame.Rect(state.coin[0], state.coin[1], coinSize, coinSize)
            playerRect = pygame.Rect(player.x, player.y, spriteSize, spriteSize)

            if playerRect.colliderect(coinRect) and player.v == speed:

                state.coin = None
                state.extraScore += 10
                state.coinGap = now


        ### --- SCORE --- ###


        # update score

        score = str(math.floor(now/ 100) / 10 + state.extraScore)


        # print score

        # text = points.render(score , True , white)
        # textRect = text.get_rect()
        # textRect.center = (width // 2, height // 4)
        # screen.blit(text, textRect)

        numberWidth = digitImages["0"].get_width() + scoreGap * len(score)
        scoreWidth = sum(digitImages[c].get_width() for c in score)
        scoreStart = width // 2 - scoreWidth // 2

        for c in score:
            screen.blit(digitImages[c], (scoreStart, height // 9))
            scoreStart += digitImages[c].get_width() + scoreGap


        # updates

        pygame.display.flip()
        clock.tick(60)

pygame.quit()