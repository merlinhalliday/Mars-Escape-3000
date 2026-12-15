import random, pygame, sys, time, os
from pathlib import Path
os.chdir(Path(__file__).parent)
import queue as q
import itertools as it
from pygame.locals import *

    
pygame.init() 
pygame.display.set_caption('Escape Mars!')

# Color     R    G    B
GRAY     = (100, 100, 100)
NAVYBLUE = ( 60,  60, 100)
WHITE    = (255, 255, 255)
RED      = (255,   0,   0)
GREEN    = (  0, 255,   0)
BLUE     = (  0,   0, 255)
YELLOW   = (255, 255,   0)
ORANGE   = (255, 128,   0)
PURPLE   = (255,   0, 255)
CYAN     = (  0, 255, 255)
BLACK    = (  0,   0,   0)


# Stuf
Colours       = (RED, GREEN, BLUE, YELLOW, ORANGE, PURPLE, CYAN)
BlockSize     = 41
WindowFactor  = BlockSize*11
MapSize       = WindowFactor*2
SkyBox        = BlockSize
PlayerSize    = 21
OreRarity     = 3
DrillBit      = 10
DISPLAYSURF   = pygame.display.set_mode((WindowFactor,WindowFactor))
FPS           = pygame.time.Clock()
GameSpeed     = 30
MobSpeed      = 3
data_dir      = 'data' 
monster_img   = pygame.image.load(data_dir + '/monster.png')
dirt          = pygame.image.load(data_dir + '/dirt.png').convert()
player_img    = pygame.image.load(data_dir + '/player.png')
player_img_L  = pygame.image.load(data_dir + '/player_left.png')
player_img_up = pygame.image.load(data_dir + '/player_up.png')
trap          = pygame.image.load(data_dir + '/trap.png')
ore           = pygame.image.load(data_dir + '/ore.png').convert()
ore_one       = pygame.image.load(data_dir + '/ore_one.png').convert()
ore_two       = pygame.image.load(data_dir + '/ore_two.png').convert()
ore_three     = pygame.image.load(data_dir + '/ore_three.png').convert()
dirt_one      = pygame.image.load(data_dir + '/dirt_one.png').convert()
dirt_two      = pygame.image.load(data_dir + '/dirt_two.png').convert()
dirt_three    = pygame.image.load(data_dir + '/dirt_three.png').convert()
rocket_one    = pygame.image.load(data_dir + '/rocket_one.png')
rocket_two    = pygame.image.load(data_dir + '/rocket_two.png')
rocket_three  = pygame.image.load(data_dir + '/rocket_three.png')
rocket_four   = pygame.image.load(data_dir + '/rocket_four.png')
civilian_img  = pygame.image.load(data_dir + '/civilian.png')
civilian_left = pygame.image.load(data_dir + '/civilian_left.png')
fire_1a       = pygame.image.load(data_dir + '/fire_1a.png')
fire_1b       = pygame.image.load(data_dir + '/fire_1b.png')
fire_2a       = pygame.image.load(data_dir + '/fire_2a.png')
fire_2b       = pygame.image.load(data_dir + '/fire_2b.png')
fire_3a       = pygame.image.load(data_dir + '/fire_3a.png')
fire_3b       = pygame.image.load(data_dir + '/fire_3b.png')
icon          = pygame.image.load(data_dir + '/rocket_icon.png')
CivSpeed      = 3
CivNumber     = 8
materials_font= pygame.font.Font(data_dir + '/Archivo-SemiBold.ttf', 20)
endgame_font  = pygame.font.Font(data_dir + '/slkscrb.ttf',80)
title_font    = pygame.font.Font(data_dir + '/slkscrb.ttf',35)
standard_font = pygame.font.Font(data_dir + '/Archivo-SemiBold.ttf', 12)
PlayerSpeed   = 5
Name          = "Mars Escape 3000"
Rules         = "Collect materials, evade the monster, build a rocket, save the civilians, escape!"
Controls      = "Movement: W-A-S-D    Lay a trap: Q (1 material)    Construct rocket: E (5 material)"
FlameParts    = [fire_1a,pygame.transform.flip(fire_1a,True,False),fire_1b,pygame.transform.flip(fire_1b,True,False),fire_2a,pygame.transform.flip(fire_2a,True,False),
fire_2b,pygame.transform.flip(fire_2b,True,False),fire_3a,pygame.transform.flip(fire_3a,True,False),fire_3b,pygame.transform.flip(fire_3b,True,False)]
Parts         = [rocket_one,pygame.transform.flip(rocket_one,True,False),rocket_two,pygame.transform.flip(rocket_two,True,False),
rocket_three,pygame.transform.flip(rocket_three,True,False),rocket_four,pygame.transform.flip(rocket_four,True,False)]

# set caption and icon
pygame.display.set_icon(icon)
pygame.display.set_caption('Escape Mars!')

# title
title_surf      = title_font.render(Name,True,RED)
title_pos       = (WindowFactor//88,WindowFactor//11)
# Rules
rules_surf      = standard_font.render(Rules,True,GREEN)
rules_pos       = (WindowFactor//44,WindowFactor//3)
# Controlls
controls_surf   = standard_font.render(Controls,True,GREEN)
controls_pos    = (WindowFactor//172,WindowFactor//2)
# play button
play_surf       = title_font.render("Play", True, ORANGE)
play_pos        = play_surf.get_rect()
play_pos.center = (WindowFactor//2,WindowFactor- WindowFactor//4)


# rocket structure
class Craft:

    def __init__(self,part,location):
        self.location = location
        self.pos = pygame.Rect(0,0,BlockSize,BlockSize)
        self.pos.center = self.location.pos.center
        self.display = part
        self.name = self.location.name


# resource tracker
class Res:

    def __init__(self,location,font):
        self.font       = font
        self.count      = 0
        self.display    = self.font.render('Materials: ' + str(self.count), True, BLACK,)
        self.pos        = self.display.get_rect()
        self.pos.center = location.pos.center
        
    def update(self,change):
        self.count += change
        self.display    = self.font.render('Materials: ' + str(self.count), True, BLACK,)
            
        
# enemy Mob class            
class NPC:
    
    def __init__(self,startblock,img,img_left,speed,size):
        self.img = img
        self.img_left = img_left
        self.display = img
        self.size = size
        self.speed = speed
        self.start = startblock
        self.pos = pygame.Rect(0,0,self.size,self.size)
        self.pos.center = startblock.pos.center
        self.last_pos = 0
        self.path = []
        self.saved = False


    def get_loc(self,Blocks):
        for block in Blocks:
            if block.pos.collidepoint(self.pos.center):
                return block

    def set_path(self,path):
            self.path = path

            

    def move(self,Blocks):
        
        # get rid the first path when dest reached
        if  len(self.path) > 0:
            if self.path[0].pos.inflate(-37,-37).collidepoint(self.pos.center): # MUST BE UPDATED IF BLOCKSIZE CHNAGED
                self.pos.center = self.path[0].pos.center
                del self.path[0]
               
               
        # move if there is still a path
        if  len(self.path) > 0:
                if self.path[0].pos.centery < self.pos.centery:
                    self.pos.centery -= self.speed
                    
                if self.path[0].pos.centery > self.pos.centery:
                    self.pos.centery += self.speed
                   
                if self.path[0].pos.centerx < self.pos.centerx:
                    self.display = self.img_left
                    self.pos.centerx -= self.speed
                    
                if self.path[0].pos.centerx > self.pos.centerx:
                    self.display = pygame.transform.flip(self.img_left,True,False)
                    self.pos.centerx += self.speed
                    
        # repeated after movements in an attempt to catch display fliker before it ocours 
        if  len(self.path) > 0:
            if self.path[0].pos.inflate(-37,-37).collidepoint(self.pos.center): # MUST BE UPDATED IF BLOCKSIZE CHNAGED
                self.pos.center = self.path[0].pos.center
                del self.path[0]
                
        # reverse if out of bounds
        for block in Blocks:
            if pygame.Rect.colliderect(block.pos,self.pos.inflate(-15,-15)):
                print("oops")
                self.pos.center = self.path[0].pos.center
                
                        
        
    def move_trapped(self,Blocks):
        
        
        if  len(self.path) > 0:
            if self.path[0].pos.inflate(-37,-37).collidepoint(self.pos.center): # MUST BE UPDATED IF BLOCKSIZE CHNAGED
                self.pos.center = self.path[0].pos.center
                del self.path[0]
               
        # move if there is still a path
        if  len(self.path) > 0:
                if self.path[0].pos.centery < self.pos.centery:
                    self.pos.centery -= self.speed//3
                    
                if self.path[0].pos.centery > self.pos.centery:
                    self.pos.centery += self.speed//3
                    
                if self.path[0].pos.centerx < self.pos.centerx:
                    self.display = self.img
                    self.pos.centerx -= self.speed//3
                    
                if self.path[0].pos.centerx > self.pos.centerx:
                    self.display = pygame.transform.flip(self.img,True,False)
                    self.pos.centerx += self.speed//3
                    
                
        # reverse if out of bounds
        for block in Blocks:
            if pygame.Rect.colliderect(block.pos,self.pos.inflate(-15,-15)):
                print("oops")
                self.pos.center = self.path[0].pos.center
                
                

        
# Dirt block class
class Quad:
    
    def __init__(self,x,y,img,one,two,three,):
        self.pos = pygame.Rect(x,y,BlockSize,BlockSize)
        self.img = img
        self.damaged_one = one
        self.damaged_two = two
        self.damaged_three = three
        self.display = self.img
        self.destroyed = False
        self.poked = False
        self.name = "block " + str(x//BlockSize) + " row " + str(y//BlockSize)
        self.trapped = False
        self.damage = 0
        self.ore = False
        
        
    def get_adjacent(self,Blocks):
        Blocks = [block for block in Blocks if not block.pos == self.pos]
        self.adj = []
        dirs = [[BlockSize, 0], [0, BlockSize], [-BlockSize, 0], [0, -BlockSize]]
        for block in Blocks:
            for di in dirs:
                if block.pos.center == (self.pos.centerx + di[0], self.pos.centery + di[1]):
                    self.adj.append(block)
                    
    def trap_block(self,trap):
        self.display = trap
        self.trapped = True

    def destroy(self):
        self.damage += 1
        if self.damage == 3:
            self.display = self.damaged_one
        elif self.damage == 6:
            self.display = self.damaged_two
        elif self.damage == 9:
            self.display = self.damaged_three
        elif self.damage == 12:
            self.destroyed = True
            self.display = None
            if self.ore:
                resources.update(1)
                
                
            
        
# player class
class Char:

    def __init__(self,startblock,img,img_L,img_up,speed,size):
        
        self.size       = size
        self.speed      = speed
        self.pos        = pygame.Rect(0,0,self.size,self.size)
        self.pos.center = startblock.pos.center
        self.img        = img
        self.left       = img_L
        self.up         = img_up
        self.display    = img

    def get_loc(self,Blocks):
        for block in Blocks:
            if block.pos.collidepoint(self.pos.center):
                return block
        

    def move(self,left,right,up,down,move):
        if move:
            if left:
                self.pos.centerx -= self.speed
                self.display = self.left
            elif right:
                self.pos.centerx += self.speed
                self.display = pygame.transform.flip(self.left,True,False)
            elif up:
                self.pos.centery -= self.speed
                self.display = self.up
            elif down:
                self.pos.centery += self.speed
                self.display = self.img
                
    def reverse(self,left,right,up,down):
        
        if left:
            self.pos.centerx += self.speed 
        elif right:
            self.pos.centerx -= self.speed
        elif up:
            self.pos.centery += self.speed
        elif down:
            self.pos.centery -= self.speed
        
            
        
# function to blit all objects to the screen 
def print_objects(items,player,windowsize):
    # establish visable area
    Visible = pygame.Rect(0, 0, windowsize*2, windowsize*2)
    Visible.center = player.pos.center
    for a in items:
        for b in a:
            if pygame.Rect.colliderect(Visible,b.pos):
                DISPLAYSURF.blit(b.display,b.pos.move(windowsize//2 - player.pos.centerx, windowsize//2 - player.pos.centery))
                
def get_path(mob_pos,player_pos):
    front = q.Queue()
    front.put(mob_pos)
    search_order = {}
    search_order[mob_pos] = None # because it diddnt come from anywhere

    # work out possible paths
    while not front.empty():
        current = front.get()
        if current == player_pos:
            break
        for block in current.adj:
            if block not in search_order:
                front.put(block)
                search_order[block] = current

    if player_pos not in search_order:
        return []

    # reconstruct desired path       
    current = player_pos
    path = []
    while current != mob_pos:
        path.append(current)
        current = search_order[current]
    path.reverse()
    path.append(player_pos)
    return path

    
#outisde game loop
while True:
    
    PlayGame = False
    DISPLAYSURF.fill(BLACK)
    
    # why draw the rect repeatedly ??
    for text in [(title_surf,title_pos),(rules_surf,rules_pos),(controls_surf,controls_pos),(play_surf,play_pos)]:
        pygame.draw.rect(DISPLAYSURF,CYAN,play_pos)
        DISPLAYSURF.blit(text[0],text[1])
        
    for event in pygame.event.get(): 
        if event.type == QUIT:
            pygame.quit()
            sys.exit()
        elif event.type == MOUSEBUTTONUP:
            if play_pos.collidepoint(event.pos):
                PlayGame = True

    FPS.tick(GameSpeed)
    pygame.display.update()

    # game setup         
    if PlayGame:

        Map           = []
        FlameComplete = []
        Completed     = []
        Characters    = []
        left          = right = up = down = False #Boolean for storing movement input
        takeoff       = False
        alpha         = 0
        frame         = 0
        Halt          = False
        
        # (Map) Dirt blockdata_dir + ' structure
        for a in range(MapSize//BlockSize):
            for b in range(MapSize//BlockSize):
                Map.append(Quad(a*BlockSize,b*BlockSize,dirt,dirt_one,dirt_two,dirt_three,))

        #dictionary of all blocks      
        MapDict = {block.name : block for block in Map}

        #seed ore and replace textures
        for block in Map:
            if random.randint(0,OreRarity) == 0:
                block.ore = True
                block.display = ore
                block.damaged_one = ore_one
                block.damaged_two = ore_two
                block.damaged_three = ore_three
            

        #create resource tracker
        resources = Res(MapDict["block 1 row 0"],materials_font)


        # Create player monster and civilian objects

        player = Char(MapDict["block 0 row 0"],player_img,player_img_L,player_img_up,PlayerSpeed,PlayerSize)
        monster = NPC(MapDict["block 21 row 0"],monster_img,monster_img,MobSpeed,PlayerSize + 10) # monster bigger than player
        Characters = [player,monster]
        Civilians = [NPC(MapDict["block " + str(random.randint(0,MapSize//BlockSize-1))
        + " row " + str(random.randint(3,MapSize//BlockSize-1))],civilian_img,civilian_left,CivSpeed,PlayerSize) for civ in range(CivNumber)]

        # set player and monster loc variable to check against
        player_start_pos = player.get_loc(Map)
        last_pos = player.pos.center
        monster.last_pos = monster.pos.center

        # destroy blocks to create sky box and civ and player starting pos (if underground)                  
        for block in Map:
            if block.pos.centery <= SkyBox:
                block.destroyed = True
                block.display = None
                
        for civ in Civilians:
            civ.start.destroyed = True
            civ.start.display = None
            
            
        player_start_pos.destroyed = True
        player_start_pos.display = None

        # first set of neighbors 
        Destroyed = [block for block in Map if block.destroyed]
        for block in Destroyed: 
            block.get_adjacent(Destroyed) 

                
        # Game loop
        while True:
                                    
            # list of remaining blocks
            Intact = [block for block in Map if not block.destroyed]
            New_Destroyed = [block for block in Map if block.destroyed]
            Trapped = [block for block in Map if block.trapped]

            #animate flames
            if frame == 0:
                Flames = [FlameComplete[i] for i in range(0,len(FlameComplete)-8)]
            if frame == 15:
                Flames = [FlameComplete[i] for i in range(4,len(FlameComplete)-4)]
            if frame == 30:
                Flames = [FlameComplete[i] for i in range(8,len(FlameComplete))]
                frame = -1
            frame += 1

            # check if number of destroyed blocks changed
            if Destroyed != New_Destroyed:
                for block in New_Destroyed: 
                    block.get_adjacent(New_Destroyed) 
                Destroyed = New_Destroyed
                  
            
            current_pos = player.get_loc(Destroyed) # player pos
            current_monster_pos = monster.get_loc(Destroyed)
            move_player = True

            
            # Update screen with info from last loop
            DISPLAYSURF.fill(BLUE)
            print_objects([Characters,Intact,Trapped,[civ for civ in Civilians if not civ.saved],Completed,Flames],player,WindowFactor) # needs player location so it can apply movement offset
            DISPLAYSURF.blit(resources.display, resources.pos) # moves with the camera
          
            
            # print ending state across screen
            if Halt:
                if Victory:
                   message        = "VICTORY"
                   message_color  = GREEN
                else:
                    message       = "DEFEAT"
                    message_color = RED
                message_surf          = endgame_font.render(message,True,message_color)
                message_pos           = message_surf.get_rect()
                message_pos.center    = (WindowFactor//2,WindowFactor//2)
                alpha_surf            = pygame.Surface((WindowFactor,WindowFactor))
                alpha_surf_pos        = alpha_surf.get_rect()
                alpha_surf_pos.center = (WindowFactor//2,WindowFactor//2)
                alpha_surf.blit(message_surf,message_pos)
                alpha_surf.set_alpha(alpha)
                DISPLAYSURF.blit(alpha_surf,alpha_surf_pos)
                alpha += 1
                if alpha > 270:
                    break
                
                
            # path to the player if player location has changed or if monster stationary
            if player.pos.center != last_pos or monster.pos.center == monster.last_pos:
                path = get_path(current_monster_pos,current_pos)
                if len(path) > 0:
                    if len(monster.path) > 0:
                        if path[0] != monster.path[0]:
                                monster.set_path(path)

                    else:
                        monster.set_path(path)
                        
            monster.last_pos = monster.pos.center
            last_pos = player.pos.center
                        
                
            # move monster, reverse if out of bounds
            if not Halt:
                if current_monster_pos.trapped:
                    monster.move_trapped(Intact)
                else:
                    monster.move(Intact)

            # begin civ pathing operations if rocket is finished and check if the runway is clear
            if len(Completed) == len(Parts):
          
                for civ in [civ for civ in Civilians if not civ.saved]:
                    if len(civ.start.adj) != 0 and civ.pos.center == civ.last_pos:  
                        civ.set_path(get_path(civ.get_loc(Destroyed),MapDict[Completed[0].name]))
                    if civ.get_loc(Destroyed) == MapDict[Completed[0].name]:
                        civ.saved = True
                    civ.last_pos = civ.pos.center
                    civ.move(Intact)
                
                if  all([all([MapDict["block " + str(int(Completed[a].name.split(" ")[1])) + " row " + str(int(b))].destroyed for b in range(0,int(Completed[0].name.split(" ")[3]))]) for a in range(0,1)]):
                    takeoff = True
                    
                # check if rocket has escaped
                if Completed[0].pos.centery < 21: # not important just a low number which it can still return
                    Halt = True
                    Victory = True


            
            
            # check if the monster has caught the player
            if monster.pos.colliderect(player.pos):
                Halt = True 
                Victory = False
                


            #check if rocket ship is complete and clear to take off and all civilians on board 
            if ([civ for civ in Civilians if civ.saved]) == Civilians and takeoff:
                if not len(FlameComplete) == len(FlameParts):
                    for c,flame in enumerate(FlameParts):
                        if c in [0,4,8]: 
                            FlameComplete.append(Craft(flame,MapDict["block " + str(int(Completed[0].name.split(" ")[1])) + " row " + str(int(Completed[0].name.split(" ")[3])+1)]))
                        if c in [2,6,10]:
                            FlameComplete.append(Craft(flame,MapDict["block " + str(int(Completed[0].name.split(" ")[1])) + " row " + str(int(Completed[0].name.split(" ")[3])+2)]))
                        if c in [1,5,9]:
                            FlameComplete.append(Craft(flame,MapDict["block " + str(int(Completed[0].name.split(" ")[1])+1) + " row " + str(int(Completed[0].name.split(" ")[3])+1)]))
                        if c in [3,7,11]:
                            FlameComplete.append(Craft(flame,MapDict["block " + str(int(Completed[0].name.split(" ")[1])+1) + " row " + str(int(Completed[0].name.split(" ")[3])+2)]))    
                for flame, part in it.zip_longest(FlameComplete, Completed):
                    flame.pos.centery -= 6
                    if not part == None:
                        part.pos.centery -= 6
                        



                
            
            # Collect imputdata_dir + ' 
            for event in pygame.event.get(): 
                if event.type == QUIT:
                    pygame.quit()
                    sys.exit()
                if not Halt:
                    if event.type == KEYDOWN:
                        if (event.key == K_LEFT or event.key == K_a):
                            left = True
                        elif (event.key == K_RIGHT or event.key == K_d):
                            right = True
                        elif (event.key == K_UP or event.key == K_w): 
                            up = True
                        elif (event.key == K_DOWN or event.key == K_s):   
                            down = True
                    elif event.type == KEYUP:
                        if (event.key == K_q):
                            if resources.count > 0:
                                current_pos.trap_block(trap)
                                resources.update(-1)
                        if (event.key == K_e):
                            # build the parts of the rocket depending ont he placement of the first section
                            if resources.count >= 5 and current_pos not in [block for block in Destroyed if int(block.name.split(" ")[3]) in list(range((MapSize//BlockSize)-2,MapSize//BlockSize)) + list(range(0,3))]:
                                
                                if len(Completed) == 0: 
                                        construct = (Craft(Parts[0],current_pos))
                                        resources.update(-5)
                                        current_pos.trapped = False
                                        
                                for i in range(1,len(Parts)):
                                    if len(Completed) == i:
                                        if i%2 == 0:
                                            if current_pos.name == "block " + str(int(Completed[-1].name.split(" ")[1])-1) + " row " + str(int(Completed[-1].name.split(" ")[3])-1): 
                                                construct = (Craft(Parts[i],current_pos))
                                                resources.update(-5)
                                                current_pos.trapped = False
                                        else:
                                            if current_pos.name == "block " + str(int(Completed[-1].name.split(" ")[1])+1) + " row " + Completed[-1].name.split(" ")[3]: 
                                                construct = (Craft(Parts[i],current_pos))
                                                resources.update(-5)
                                                current_pos.trapped = False
                                        
                                if not construct in Completed:
                                    Completed.append(construct)
                       
                        if (event.key == K_LEFT or event.key == K_a): 
                            left = False
                            player.display = player.img
                        elif (event.key == K_RIGHT or event.key == K_d):
                            right = False
                            player.display = player.img
                        elif (event.key == K_UP or event.key == K_w): 
                            up = False
                            player.display = player.img
                        elif (event.key == K_DOWN or event.key == K_s):
                            down = False
                            player.display = player.img

                       
                    
            # destroy a block if it has been hit before, stop moving on impact
            for block in Intact:
                    if block.pos.colliderect(player.pos.inflate(BlockSize//4,BlockSize//4)) and block.poked: # inflated collision zone

                        if left and block.pos.center == (current_pos.pos.centerx - BlockSize, current_pos.pos.centery):
                            block.destroy()
                            move_player = False
                        elif left and block.pos.center == (current_pos.pos.centerx - BlockSize, current_pos.pos.centery - BlockSize):
                            if player.pos.centery < current_pos.pos.centery - BlockSize//4:
                                move_player = False
                        elif left and block.pos.center == (current_pos.pos.centerx - BlockSize, current_pos.pos.centery + BlockSize):
                            if player.pos.centery > current_pos.pos.centery + BlockSize//4:
                                move_player = False

                                
                        if right and block.pos.center == (current_pos.pos.centerx + BlockSize, current_pos.pos.centery):
                            block.destroy()
                            move_player = False
                        elif right and block.pos.center == (current_pos.pos.centerx + BlockSize, current_pos.pos.centery - BlockSize):
                            if player.pos.centery < current_pos.pos.centery - BlockSize//4:
                                move_player = False
                        elif right and block.pos.center == (current_pos.pos.centerx + BlockSize, current_pos.pos.centery + BlockSize):
                            if player.pos.centery > current_pos.pos.centery + BlockSize//4:
                                move_player = False

                                
                        if up and block.pos.center == (current_pos.pos.centerx, current_pos.pos.centery - BlockSize):
                            block.destroy()
                            move_player = False
                        elif up and block.pos.center == (current_pos.pos.centerx + BlockSize, current_pos.pos.centery - BlockSize):
                            if player.pos.centerx > current_pos.pos.centerx + BlockSize//4:
                                move_player = False
                        elif up and block.pos.center == (current_pos.pos.centerx - BlockSize, current_pos.pos.centery - BlockSize):
                            if player.pos.centerx < current_pos.pos.centerx - BlockSize//4:
                                move_player = False

                                
                        if down and block.pos.center == (current_pos.pos.centerx, current_pos.pos.centery + BlockSize):
                            block.destroy()
                            move_player = False
                        elif down and block.pos.center == (current_pos.pos.centerx + BlockSize, current_pos.pos.centery + BlockSize):
                            if player.pos.centerx > current_pos.pos.centerx + BlockSize//4:
                                move_player = False
                        elif down and block.pos.center == (current_pos.pos.centerx - BlockSize, current_pos.pos.centery + BlockSize):
                            if player.pos.centerx < current_pos.pos.centerx - BlockSize//4:
                                move_player = False
                
                           
                   
             # handels collisions with block whilst moving along a flat surface based on x/y position    
                    elif block.pos.colliderect(player.pos.inflate(BlockSize//4,BlockSize//4)): # inflated collision zone
                    
                        if left and block.pos.center == (current_pos.pos.centerx - BlockSize, current_pos.pos.centery):
                            for a in Map:
                                a.poked = False
                            block.poked = True
                            move_player = False
                        elif left and block.pos.center == (current_pos.pos.centerx - BlockSize, current_pos.pos.centery - BlockSize):
                            if player.pos.centery < current_pos.pos.centery - BlockSize//4:
                                move_player = False
                        elif left and block.pos.center == (current_pos.pos.centerx - BlockSize, current_pos.pos.centery + BlockSize):
                            if player.pos.centery > current_pos.pos.centery + BlockSize//4:
                                move_player = False
                            
                        if right and block.pos.center == (current_pos.pos.centerx + BlockSize, current_pos.pos.centery):
                            for a in Map:
                                a.poked = False
                            block.poked = True
                            move_player = False
                        elif right and block.pos.center == (current_pos.pos.centerx + BlockSize, current_pos.pos.centery - BlockSize):
                            if player.pos.centery < current_pos.pos.centery - BlockSize//4:
                                move_player = False
                        elif right and block.pos.center == (current_pos.pos.centerx + BlockSize, current_pos.pos.centery + BlockSize):
                            if player.pos.centery > current_pos.pos.centery + BlockSize//4:
                                move_player = False
                            
                            
                        if up and block.pos.center == (current_pos.pos.centerx, current_pos.pos.centery - BlockSize):
                            for a in Map:
                                a.poked = False
                            block.poked = True
                            move_player = False
                        elif up and block.pos.center == (current_pos.pos.centerx + BlockSize, current_pos.pos.centery - BlockSize):
                            if player.pos.centerx > current_pos.pos.centerx + BlockSize//4:
                                move_player = False
                        elif up and block.pos.center == (current_pos.pos.centerx - BlockSize, current_pos.pos.centery - BlockSize):
                            if player.pos.centerx < current_pos.pos.centerx - BlockSize//4:
                                move_player = False

                            
                        if down and block.pos.center == (current_pos.pos.centerx, current_pos.pos.centery + BlockSize):
                            for a in Map:
                                a.poked = False
                            block.poked = True
                            move_player = False
                        elif down and block.pos.center == (current_pos.pos.centerx + BlockSize, current_pos.pos.centery + BlockSize):
                            if player.pos.centerx > current_pos.pos.centerx + BlockSize//4:
                                move_player = False
                        elif down and block.pos.center == (current_pos.pos.centerx - BlockSize, current_pos.pos.centery + BlockSize):
                            if player.pos.centerx < current_pos.pos.centerx - BlockSize//4:
                                move_player = False
           
            # execute movements
            if not Halt:
                player.move(left,right,up,down,move_player)
            

            # check player in boundries 
            if player.pos.left <= 0 or player.pos.right >= MapSize:
                player.reverse(left,right,up,down)
            if player.pos.top <= 0 or player.pos.bottom >= MapSize:
                player.reverse(left,right,up,down)
                       
                    
            # game speed and display update   
            FPS.tick(GameSpeed)
            pygame.display.update()















