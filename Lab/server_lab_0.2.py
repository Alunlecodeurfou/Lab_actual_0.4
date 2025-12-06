import threading
import pygame
import json
import queue
import time
import random
import zmq
import copy

class lancement(threading.Thread):
    
    def __init__(self):
        threading.Thread.__init__(self)
        self.result=None

    def run(self):
        pygame.init()
        pygame.display.set_caption("Waiting room")
        
        longueur_screen, largeur_screen=400, 400
        screen = pygame.display.set_mode((longueur_screen, largeur_screen))
        font = pygame.font.SysFont(None, 24)

        img_fond=pygame.image.load("assets/img_fond.png")
        img_fond=img_fond.convert()
        img_fond=pygame.transform.scale(img_fond, (longueur_screen//2, largeur_screen//2))

        screen.blit(img_fond, (longueur_screen//4, largeur_screen//4))
        pygame.display.flip()
        
        run_lancement=True
        while run_lancement:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    run_lancement=False
                    self.result="Erreur_de_lancement"
                    pygame.quit()
            if run_lancement==False:
                break

            position_souris=pygame.mouse.get_pos()
            x, y=position_souris[0], position_souris[1]
            mouse_clicked = pygame.mouse.get_pressed()[0]

            if mouse_clicked==True and 3*(longueur_screen//4)>x>longueur_screen//4 and 3*(largeur_screen//4)>y>largeur_screen//4:

                pygame.quit()
                self.result=True
                break
    def get_result(self):
        return(self.result)

def creation_map(longueur, largeur):
    map=[]
    for l in range(largeur):
        map.append([])
        for c in range(longueur):
            map[l].append(0)

        map=[[1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
        [0, 1, 1, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 1, 0, 1, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 1, 0, 1, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 1, 1, 1, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 1, 0, 1, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 1, 1, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 1, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [1, 0, 1, 0, 1, 0, 1, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 1, 1, 1, 1, 0, 1, 0, 1, 0, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0],
        [0, 1, 0, 1, 0, 1, 1, 0, 1, 1, 1, 0, 1, 0, 0, 0, 1, 0, 1, 1],
        [0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 1, 0, 1, 1, 0, 1, 0],
        [0, 1, 0, 1, 0, 1, 1, 1, 1, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0],
        [1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0, 1, 0, 0, 1]]

    return(map)

def agrandissment_map(map, agrandissement):
    map_agrandie = []

    for l in range(len(map) * agrandissement):
        map_agrandie.append([0] * (len(map[0]) * agrandissement))

    for l in range(len(map)):
        for c in range(len(map[0])):
            val = map[l][c]
            for i in range(agrandissement):
                for j in range(agrandissement):
                    map_agrandie[l * agrandissement + i][c * agrandissement + j] = val

    return map_agrandie

def creation_bordure(map, taille):
    new_map=[]
    for l in range(len(map)+2*taille):
        new_map.append([])
        for c in range(len(map[0])+2*taille):
            new_map[l].append(1)
    for l in range(len(map)):
        for c in range(len(map[0])):
            new_map[l+taille][c+taille]=map[l][c]
    return new_map

def send_json(identity, obj):
    global socket
    socket.send_multipart([identity, b"", json.dumps(obj).encode("utf-8")])

context=zmq.Context()
socket = context.socket(zmq.ROUTER)
socket.bind("tcp://*:7654")


def running(map, taille_bordure, longueur_vision, largeur_vision):

    longueur_map, largeur_map=len(map[0]), len(map)
    
    run=True

    print("En ecoute")


    dico_position={}
    
    players=[]
    
    lancement_lance=False

    poller = zmq.Poller()
    poller.register(socket, zmq.POLLIN)

    while True:
        socks = dict(poller.poll(100))
        if socket in socks:
            identity, empty, payload=socket.recv_multipart()

            if identity not in players:
                
                players.append(identity)

                message_a_envoye=str(longueur_map)
                send_json(identity, message_a_envoye)

                position_depart_x, position_depart_y=random.randint(taille_bordure+1, len(map[0])-taille_bordure), random.randint(taille_bordure+1, len(map)-taille_bordure)
                while map[position_depart_y][position_depart_x]!=0:
                    position_depart_x, position_depart_y=random.randint(taille_bordure+1, len(map[0])-taille_bordure), random.randint(taille_bordure+1, len(map)-taille_bordure)

                dico_position[identity]=[position_depart_x, position_depart_y]
                
                position_depart_liste=[position_depart_x, position_depart_y]
                send_json(identity, position_depart_liste)

                for i in range(longueur_map):
                    map_envoyee = map[i]
                    send_json(identity, map_envoyee)
        
            if len(players)==1:
                th1=lancement()
                th1.start()
                lancement_lance=True
        if lancement_lance:
            if not th1.is_alive():
                resultat=th1.get_result()
                if resultat==True:
                    break
                else:
                    print("ERREURRRRRR")

    message_de_lancement="Lancement_de_la_partie"

    for i in range(len(players)):
        send_json(players[i], message_de_lancement)
    
    while True:
        socks = dict(poller.poll(100))  # timeout en ms
        if socket in socks:    
            identity, empty, payload=socket.recv_multipart()
            data = json.loads(payload.decode("utf-8"))
            x, y=data[0], data[1]

            liste_position=[]
            for id, pos in dico_position.items():
                liste_position.append(pos)
            if x<taille_bordure or x>longueur_map-taille_bordure or y<taille_bordure-1 or y>largeur_map-taille_bordure or map[y][x]==1:         

                message_a_envoye=["position", "position_refused", dico_position[identity]]

                send_json(identity, message_a_envoye)

            else:

                message_a_envoye=["position", "position_allowed"]
                send_json(identity, message_a_envoye)
                dico_position[identity]=[x, y]        
    
        for ident, pos in dico_position.items():
            for c in range(pos[0]-longueur_vision//2, pos[0]+longueur_vision//2+1):
                for l in range(pos[1]-largeur_vision//2, pos[1]+largeur_vision//2+1):
                    for other_ident, other_pos in dico_position.items():
                        if ident!=other_ident:
                            if dico_position[other_ident][0]==c and dico_position[other_ident][1]==l:
                                message_de_detection=["player_detected",[c, l]]
                                send_json(ident, message_de_detection)



longueur_map_miniature, largeur_map_miniature=10, 10
agrandissement_initiation=5
taille_bordure_initiation=10
longueur_vision_intiation, largeur_vision_initiation=15, 15

map=creation_map(longueur_map_miniature, largeur_map_miniature)
map=agrandissment_map(map, agrandissement_initiation)
map=creation_bordure(map, taille_bordure_initiation)

running(map, taille_bordure_initiation, longueur_vision_intiation, largeur_vision_initiation)
