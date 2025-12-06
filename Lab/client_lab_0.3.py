import threading
import time
import pygame
import json
import math
import zmq
import copy
import queue
context=zmq.Context()
socket_client = context.socket(zmq.DEALER)
socket_client.connect("tcp://localhost:7654")

messages_queue = []

def envoyer(socket_client, obj):
    socket_client.send_multipart([b"", json.dumps(obj).encode("utf-8")])

def recevoir(socket_client):
    data = socket_client.recv_multipart()
    if len(data)==1:
        data=data[0]
    else:
        data=data[-1]
    return json.loads(data.decode("utf-8"))

def ecoute(socket_client):
    while True:
        data=recevoir(socket_client)
        messages_queue.append(data)

envoyer(socket_client, "je veux me connecter")

longueur_map_recue=recevoir(socket_client)

position_depart=recevoir(socket_client)

map_recue=[]
for i in range(int(longueur_map_recue)):

    map_recue.append(recevoir(socket_client))

map=copy.deepcopy(map_recue)


def main_boucle(map, longueur_vision, largeur_vision, vitesse_character):

    clock = pygame.time.Clock()
    pygame.init()
    pygame.display.set_caption("Essai de map")

    longueur, largeur=48*16, 48*16
    longueur_map, largeur_map=len(map), len(map[0])

    if longueur_vision % 2 == 0:
        longueur_vision += 1
    if largeur_vision % 2 == 0:
        largeur_vision += 1

    screen = pygame.display.set_mode((longueur, largeur))
    font = pygame.font.SysFont(None, 24)
    img_fond=pygame.image.load("assets/img_fond.png")
    img_fond=img_fond.convert()
    img_fond=pygame.transform.scale(img_fond, (longueur, largeur))
    img_mur=pygame.image.load("assets/img_mur.png")
    img_mur=img_mur.convert()
    img_mur=pygame.transform.scale(img_mur,(math.floor(longueur/longueur_vision), math.floor(largeur/largeur_vision)))

    character_choice=2
    liste_dimensions_character=[(450, 430), (169, 160)]
    nb_characters=2
    liste_image_character = [[] for _ in range(nb_characters)]
    longueur_image_character_1, largeur_image_character_1=liste_dimensions_character[character_choice-1][0], liste_dimensions_character[character_choice-1][1]
    
    for i in range(1, 9):
        for j in range(1, nb_characters+1):
            img_character_1=pygame.image.load("assets/character_%s_%s.png"%(str(j), str(i)))
            img_character_1=img_character_1.convert_alpha()
            img_character_1=pygame.transform.scale(img_character_1,(math.floor(longueur/longueur_vision), math.floor(largeur/largeur_vision)*(1*longueur_image_character_1/largeur_image_character_1)))        
            liste_image_character[j-1].append(img_character_1)
                    
    screen.blit(img_fond, (0,0))    
    
    WHITE = (255,255,255)
    GREEN = (0,255,0)
    RED = (255,0,0)
    BLUE = (0,0,255)
    BLACK = (0,0,0)
    FUCHSIA = (255, 0, 255)
    GRAY = (128, 128, 128)
    LIME = (0, 128, 0)
    MAROON = (128, 0, 0)
    NAVYBLUE = (0, 0, 128)
    OLIVE = (128, 128, 0)
    PURPLE = (128, 0, 128)
    TEAL = (0,128,128)
    ROUGE_FONCE=(139, 0, 0)

    running=True
    
    x, y=position_depart[0], position_depart[1]
    img_character=liste_image_character[character_choice-1][0]
    liste_changement_frame_right=liste_image_character[character_choice-1]
    liste_changement_frame=liste_changement_frame_right
    liste_changement_frame_left=[]
    for i in range(len(liste_changement_frame_right)):
        liste_changement_frame_left.append(pygame.transform.flip(liste_changement_frame_right[i], True, False))
    ind_changement_frame=0
    x_de_l_autre=None
    y_de_l_autre=None

    threading.Thread(target=ecoute, args=(socket_client,), daemon=True).start()
    while running:
        
        clock.tick(vitesse_character)
        
        if ind_changement_frame==len(liste_changement_frame)-1:
            ind_changement_frame=0
        else:
            ind_changement_frame+=1
        img_character=liste_changement_frame[ind_changement_frame]

        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running=False
        if running==False:
            break
        keys = pygame.key.get_pressed()

        if keys[pygame.K_RIGHT]:
            if map[y][x+1]==0:                                                                                        #ici faire gaffe si je rajoute des elements:
                x += 1
                liste_changement_frame=liste_changement_frame_right
                coordonees=[x, y]
                envoyer(socket_client, coordonees)

        elif keys[pygame.K_LEFT]:
            if map[y][x-1]==0:
                x -= 1
                if liste_changement_frame_left!=[]:
                    liste_changement_frame=liste_changement_frame_left
                coordonees=[x, y]
                envoyer(socket_client, coordonees)

        elif keys[pygame.K_UP]:
            if map[y-1][x]==0:    
                y -= 1
                coordonees=[x, y]
                envoyer(socket_client, coordonees)

        elif keys[pygame.K_DOWN]:
            if map[y+1][x]==0:                
                y += 1
                coordonees=[x, y]
                envoyer(socket_client, coordonees)

        
        
        while messages_queue:
            message_recu_non_standart = messages_queue.pop(0)
            if message_recu_non_standart[0]=="position":
                if message_recu_non_standart[1]=="position_refused":
                    x, y=message_recu_non_standart[2][0],message_recu_non_standart[2][1] 
                elif message_recu_non_standart=="position_allowed":
                    pass
                else:
                    print(message_recu_non_standart)
            elif message_recu_non_standart[0]=="player_detected":
                x_de_l_autre, y_de_l_autre=message_recu_non_standart[1][0], message_recu_non_standart[1][1]
            
            else:
                print(message_recu_non_standart)


        screen.blit(img_fond, (0,0))
        for l in range(y-largeur_vision//2, y+largeur_vision//2+1):
            for c in range(x-longueur_vision//2, x+longueur_vision//2+1):
                if map[l][c]==1:
                    screen.blit(img_mur, ((c-(x-longueur_vision//2))*(longueur/longueur_vision), (l-(y-largeur_vision//2))*(largeur/largeur_vision),))
        if x_de_l_autre is not None and y_de_l_autre is not None:
            screen.blit(liste_image_character[0][0], ((x_de_l_autre-(x-longueur_vision//2))*(longueur/longueur_vision), (y_de_l_autre-(y-largeur_vision//2))*(largeur/largeur_vision)))                
        screen.blit(img_character, (longueur // 2 - img_character.get_width() // 2,largeur // 2 - img_character.get_height() // 2))
        
        pygame.display.flip()

    pygame.quit()

longueur_map_miniature, largeur_map_miniature=10, 10
agrandissement_initiation=5
taille_bordure_initiation=10
longueur_vision_intiation, largeur_vision_initiation=15, 15

data=recevoir(socket_client)
print(data)
if data=="Lancement_de_la_partie":
    main_boucle(map, longueur_vision_intiation, largeur_vision_initiation, 15)

socket_client.close()

