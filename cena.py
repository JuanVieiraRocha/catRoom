# =============================================================================
# cena.py  -  PASSO 4 DO PLANO: uma classe para objeto da cena
# =============================================================================
# Arquivo só com pseudocódigo comentado. Implementar seguindo o PDF
# "Passo a passo de implementação" (seção Passo 4).
#
# Objetivo: um único jeito de guardar e desenhar móveis. Esta classe substitui:
#   - loadObj.loadObj (que hoje só guarda position/scale/rotation e o .obj)
#   - demo_gato.matriz_objeto (que monta a matriz de modelo)
#   - o catálogo em criandoObjetos.py (catBed, mouse, tunnel)
#
# -----------------------------------------------------------------------------
# IMPORTS
# -----------------------------------------------------------------------------
# from pathlib import Path
# import glm
# import pywavefront
# from malha import MalhaOBJ, carregar_textura
#
# PASTA_OBJ = Path(__file__).resolve().parent / "objects"
#
# -----------------------------------------------------------------------------
# CLASSE ObjetoCena
# -----------------------------------------------------------------------------
# classe ObjetoCena:
#
#     __init__(self, nome, malha, posicao=(0, 0, 0), rotacao_y=0.0,
#              escala=(1, 1, 1)):
#         self.nome = nome                    # ex.: "cama", "rato", "tunel"
#         self.malha = malha                  # um MalhaOBJ já criado (GPU)
#         self.posicao = glm.vec3(posicao)    # metros, coordenadas do quarto
#         self.rotacao_y = rotacao_y          # graus, giro em torno do eixo Y
#         self.escala = glm.vec3(escala)
#
#     matriz_modelo(self):
#         # Mesma lógica de demo_gato.matriz_objeto, mas SEM o desconto de
#         # (1.1, 1.0, 1.1): as posições já são guardadas no quarto novo.
#         m = glm.translate(glm.mat4(1), self.posicao)
#         m = glm.rotate(m, glm.radians(self.rotacao_y), glm.vec3(0, 1, 0))
#         m = glm.scale(m, self.escala)
#         devolver m
#
#     desenhar(self, shader):
#         self.malha.desenhar(shader, self.matriz_modelo())
#
#     # Usados mais tarde no modo decorar (mover / girar / escalar):
#     mover(self, dx, dz):        self.posicao.x += dx ; self.posicao.z += dz
#     girar(self, graus):         self.rotacao_y = (self.rotacao_y + graus) % 360
#     redimensionar(self, fator): self.escala *= fator
#
# -----------------------------------------------------------------------------
# CARREGAR UMA MALHA SÓ UMA VEZ
# -----------------------------------------------------------------------------
# Se dois objetos usam o mesmo .obj, a malha deve ir para a GPU uma vez só.
#
# _malhas = {}   # dicionário: nome do arquivo -> MalhaOBJ
#
# função carregar_malha(arquivo_obj, textura=None):
#     se arquivo_obj já está em _malhas: devolver _malhas[arquivo_obj]
#     cena = pywavefront.Wavefront(str(PASTA_OBJ / arquivo_obj), collect_faces=True)
#     malha = MalhaOBJ(cena, textura)
#     _malhas[arquivo_obj] = malha
#     devolver malha
#
# IMPORTANTE: MalhaOBJ cria VAO/VBO, então carregar_malha só pode ser chamada
# DEPOIS que a janela GLFW e o contexto OpenGL existem (dentro de Jogo.__init__).
#
# -----------------------------------------------------------------------------
# CATÁLOGO (substitui criandoObjetos.py)
# -----------------------------------------------------------------------------
# Posições convertidas do chão antigo para o quarto novo, subtraindo
# (1.1, 1.0, 1.1) dos valores de criandoObjetos.py:
#
# CATALOGO = {
#     "cama":  {"arquivo": "CatBed.obj", "posicao": (0.4, 0.0, 0.4),     "escala": (0.5, 0.5, 0.5)},
#     "rato":  {"arquivo": "mouse.obj",  "posicao": (0.4, 0.07, 0.4),    "escala": (0.16, 0.16, 0.16)},
#     "tunel": {"arquivo": "tunnel.obj", "posicao": (-0.2, 0.076, -0.2), "escala": (1.8, 1.8, 1.8)},
#     # os 4 objetos novos entram aqui (pote, novelo, caixa, abajur)
# }
#
# função criar_objeto(nome):
#     dados = CATALOGO[nome]
#     malha = carregar_malha(dados["arquivo"])
#     devolver ObjetoCena(nome, malha, dados["posicao"], 0.0, dados["escala"])
#
# função criar_moveis_iniciais():
#     devolver [criar_objeto("cama"), criar_objeto("rato"), criar_objeto("tunel")]
#
# -----------------------------------------------------------------------------
# DEPOIS DE IMPLEMENTAR
# -----------------------------------------------------------------------------
# - Trocar em demo_gato.py:  cama/rato/tunel + matriz_objeto  ->  moveis = criar_moveis_iniciais()
#                            e no loop:  for movel in moveis: movel.desenhar(shader)
# - Apagar criandoObjetos.py e loadObj.py (ninguém mais usa).
# - Opcional: fazer a classe Quarto (quarto.py) herdar de ObjetoCena.
