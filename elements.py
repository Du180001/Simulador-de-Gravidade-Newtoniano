import header

sagittariosA = header.Elemento(11500000000,1.19e5,cor=(255,255,255))
sol = header.Elemento(6.963e8, 1.408e3, (0,0), (255, 220, 0))
terra = header.Elemento(6371000, 5515, (1.49e11, 0), (10, 30, 250), 0, 29780, excentricidade=0, ponto=header.PERIASTRO)
lua = header.Elemento(1737400, 3344, ((1.49e11+384400000),0), (100,100,100), 0, 0, excentricidade=0)

terra.calcular_velocidade_kepleriana(sagittariosA)
lua.calcular_velocidade_kepleriana(terra)

#sol.velo_x, sol.velo_y = header.calcular_velocidade_baricentro(sol,terra)


elementos_registrados = [sagittariosA, terra]