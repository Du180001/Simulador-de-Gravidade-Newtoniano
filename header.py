import math
# -- CONSTANTES --
global G
G = 6.674e-11

PERIASTRO = 1
APOASTRO = 0

HORARIO = 1
ANTIHORARIO = -1

# -- CLASSES --

class Elemento():

    """É um elemento da simulação, sendo um corpo celeste que possui física"""

    def __init__(self,raio:float, densidade:float, posicao:tuple = (0,0), cor:tuple = (0,0,0), velo_x:float = 0, velo_y:float = 0, estatico:bool=False, excentricidade:float=0, ponto:int=PERIASTRO, direcao:int=HORARIO):

        """"""

        self.posicao_base = posicao

        self.raio, self.densidade, self.posicao, self.cor, self.estatico = raio, densidade, posicao, cor, estatico
        self.excentricidade, self.ponto, self.direcao = excentricidade, ponto, direcao

        # cálculo de massa e volume
        self.volume = (4/3)*math.pi*(raio**3)
        self.massa = densidade * self.volume

        # definição de velocidades
        self.velo_x, self.velo_y = 0, 0

        if self.estatico == False:

            self.velo_x = velo_x
            self.velo_y = velo_y

    def somar_velocidade(self, delta:int=1):

        if self.estatico: delta = 0

        x, y = self.posicao

        x += self.velo_x * delta
        y += self.velo_y * delta

        self.posicao = (x, y)

    def calcular_velocidade_kepleriana(self,corpo_central):
        M = corpo_central.massa

        excentricidade = max(0, min(self.excentricidade, 0.999))

        x_orbita, y_orbita = self.posicao
        x_central, y_central = corpo_central.posicao

        dx = x_orbita - x_central
        dy = y_orbita - y_central
        r = compor_vetor(dx,dy)

        if self.ponto == PERIASTRO:
            a = r / (1 - excentricidade)
        elif self.ponto == APOASTRO:
            a = r / (1 + excentricidade)

        v_mag = (G * M * (2/r - 1/a))**0.5

        angulo_raio = math.atan2(dy, dx)

        if self.direcao == ANTIHORARIO:
            angulo_velo = angulo_raio - (math.pi / 2)
        elif self.direcao == HORARIO:
            angulo_velo = angulo_raio + (math.pi / 2)
            
        vx = (v_mag * math.cos(angulo_velo)) + corpo_central.velo_x
        vy = (v_mag * math.sin(angulo_velo)) + corpo_central.velo_y
        
        self.velo_x, self.velo_y = vx, vy

        return vx, vy

    

class Programa():
    def __init__(self, elementos:list[Elemento]):
        self.elementos = elementos

    def run(self, times:int=1, delta_t:int=1):
        for _ in range(max(1,times)):
            for elemento in self.elementos:

                vetores_X = []
                vetores_Y = []

                for alvo in self.elementos:
                    if elemento == alvo: continue

                    x1, y1 = elemento.posicao
                    x2, y2 = alvo.posicao

                    distancia_x = x2-x1
                    distancia_y = y2-y1

                    distancia_total = (distancia_x**2 + distancia_y**2)**0.5

                    if distancia_total > 0.1:
                        aceleracao = calculo_aceleracao(elemento.massa,alvo.massa,distancia_total)

                        vetor_x = aceleracao * (distancia_x / distancia_total) * delta_t
                        vetor_y = aceleracao * (distancia_y / distancia_total) * delta_t

                        vetores_Y.append(vetor_y)
                        vetores_X.append(vetor_x)
                    

                elemento.velo_x += sum(vetores_X)
                elemento.velo_y += sum(vetores_Y)

            for elemento in self.elementos:
                elemento.somar_velocidade(delta_t)

# -- FUNÇÕES --

# Cálculo de aceleração por gravidade
def calculo_aceleracao(M,m,r):
    
    F = G*(M * m)/r**2
    A = F / M
    
    return A

# Cálculo de vetores
def compor_vetor(catetoX:float, catetoY:float) -> float:
    vetorXY = (catetoX**2 + catetoY**2)**0.5
    
    return vetorXY

def decompor_vetor(hipotenusa:float, dx:float, dy:float, aceleracao:float) -> tuple[float,float]:
    # Evita divisão por zero
    if hipotenusa == 0: return 0, 0
    
    proporcao_x = dx / hipotenusa
    proporcao_y = dy / hipotenusa

    return (aceleracao * proporcao_x, aceleracao * proporcao_y)

# Pequenas correções
def verificar_distancia(elementos:list[Elemento], posicao_origem:tuple[int,int] = (0,0)):

    """Pequeno disclaimer: Eu quero verficar a distancia entre o centro e o último planeta mais afastado. E para isso eu tenho uma ideia ousada"""
    
    origem_x, origem_y = posicao_origem

    mais_distante = 0
    for elemento in elementos:
        x, y = elemento.posicao

        distancia_total = compor_vetor(x-origem_x, y-origem_y)

        if distancia_total > mais_distante: mais_distante = distancia_total

def calcular_velocidade_baricentro(corpo_central:Elemento, corpo_orbita:Elemento):

    Vx = -(corpo_orbita.velo_x * corpo_orbita.massa) / corpo_central.massa
    Vy = -(corpo_orbita.velo_y * corpo_orbita.massa) / corpo_central.massa

    return Vx, Vy

def prever_orbita(corpo_central:Elemento, corpo_orbita:Elemento, excentricidade:float, ponto=PERIASTRO, passos:int=200):
    # 1. Pegar os dados básicos que você já validou
    M = corpo_central.massa
    x_orb, y_orb = corpo_orbita.posicao_base
    x_cen, y_cen = corpo_central.posicao_base
    dx, dy = x_orb - x_cen, y_orb - y_cen
    r_atual = (dx**2 + dy**2)**0.5
    
    # 2. Calcular o semieixo maior (a)
    if ponto == PERIASTRO:
        a = r_atual / (1 - excentricidade)
    elif ponto== APOASTRO:
        a = r_atual / (1 + excentricidade)
    
    # 3. Gerar os pontos da elipse
    # Quantidade de segmentos da linha
    
    # O ângulo inicial precisa estar alinhado com a posição atual do planeta
    angulo_offset = math.atan2(dy, dx)
    
    # Se começamos no Periastro, o r_atual é o menor r. 
    # Na fórmula, r é mínimo quando cos(theta) é máximo (theta=0).
    # Se começamos no Apoastro, r_atual é o maior r (theta=pi).
    ajuste_fase = 0 if ponto == PERIASTRO else math.pi

    for i in range(passos + 1):
        theta = (i / passos) * 2 * math.pi
        
        # Equação Polar da Elipse
        r = (a * (1 - excentricidade**2)) / (1 + excentricidade * math.cos(theta))
        
        # Converter de Polar para Cartesiano relativo ao Sol
        # Subtraímos o ajuste_fase para que o ponto inicial bata com a posição real
        x_rel = r * math.cos(theta + angulo_offset - ajuste_fase)
        y_rel = r * math.sin(theta + angulo_offset - ajuste_fase)
        
        yield (x_cen + x_rel, y_cen + y_rel)

def verificar_massa(elementos:list[Elemento]):

    elemento_maior_massa = elementos[0]
    for elemento in elementos:
        if elemento.massa > elemento_maior_massa.massa: elemento_maior_massa = elemento

    return elemento_maior_massa

