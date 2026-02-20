import pygame as pg

# Importação das mecânicas
import header

# Função Gráfica (GUI)
def principal(elementos):

    simulador = header.Programa(elementos)
    camera_x, camera_y = 0, 0
    zoom = 1

    pg.init()
    
    largura, altura = 1000, 800
    tela = pg.display.set_mode((largura, altura))

    rastro_surf = pg.Surface((largura, altura), pg.SRCALPHA)
    rastro_surf.fill((0, 0, 0, 0))

    relogio = pg.time.Clock()

    escala_base = 1e-9

    mudanca = True
    rodando = True
    pausado = True

    while rodando:
    
        if mudanca:
            astro_rei = header.verificar_massa(elementos)
            mudanca = False

        escala = escala_base * zoom
        passo = (10 / (max(1e-20, escala_base * zoom)))

        if rodando == False: break

        # Interações de auto pausa
        for event in pg.event.get():
            match event.type:
                case pg.QUIT: 
                    rodando = False
                case pg.KEYDOWN:
                    match event.key:
                        case pg.K_ESCAPE: pausado = not pausado
                        case pg.K_c: zoom, camera_x, camera_y = 1, 0, 0

        # Interações sem auto pausa
        keys = pg.key.get_pressed()
        if keys[pg.K_RIGHT]: camera_x -= passo
        if keys[pg.K_LEFT]: camera_x += passo

        if keys[pg.K_UP]: camera_y += passo
        if keys[pg.K_DOWN]: camera_y -= passo

        if keys[pg.K_z]: zoom *= 1.01
        if keys[pg.K_x]: zoom /= 1.01

        if not pausado: simulador.run(60,1)
        #print(f"TERRA: {elementos[1].velo_x} {elementos[1].velo_y}")

        tela.fill((10, 10, 10))
        for elemento in simulador.elementos:
            
            x, y = elemento.posicao

            tela_x = int((x + camera_x) * escala + largura / 2)
            tela_y = int((y + camera_y) * escala + altura / 2)

            """if elemento != astro_rei:

                pontos_tela = []
                for px, py in header.prever_orbita(astro_rei, elemento, elemento.excentricidade, elemento.ponto):
                    tx = int((px + camera_x) * escala + largura / 2)
                    ty = int((py + camera_y) * escala + altura / 2)
                    pontos_tela.append((tx, ty))

                if len(pontos_tela) > 1:
                    pg.draw.aalines(tela, (70, 70, 90), True, pontos_tela)"""


            pg.draw.circle(tela, elemento.cor, (tela_x, tela_y), (max(2,elemento.raio*escala)))

        pg.display.flip()
        relogio.tick(60)
    
    pg.quit()

if __name__ == '__main__':

    from elements import elementos_registrados
    principal(elementos_registrados)