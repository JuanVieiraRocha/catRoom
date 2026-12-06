# =============================================================================
# camera.py  -  PASSO 6 DO PLANO: uma classe Camera com dois modos
# =============================================================================
# Arquivo só com pseudocódigo comentado. Implementar seguindo o PDF
# "Passo a passo de implementação" (seção Passo 6).
#
# Objetivo: juntar numa classe o que hoje está espalhado em três lugares:
#   - visaoIsometrica.py: glm.ortho, ângulo, zoom (W/S) e deslocamento (setas)
#   - demo_gato.py:       glm.perspective orbitando gato.posicao (setas giram)
#   - projecao.py:        perspectiva(), olhar_para(), moverCamera()
# Depois que esta classe funcionar, projecao.py pode ser apagado.
#
# -----------------------------------------------------------------------------
# IMPORTS
# -----------------------------------------------------------------------------
# import math
# import glfw
# import glm
#
# ISOMETRICA = "isometrica"     # modo decorar
# SEGUIR_GATO = "seguir_gato"   # modo brincar
#
# -----------------------------------------------------------------------------
# CLASSE Camera
# -----------------------------------------------------------------------------
# classe Camera:
#
#     __init__(self, quarto):
#         self.modo = ISOMETRICA
#
#         # --- valores da visão isométrica (copiados de visaoIsometrica.py) ---
#         proporcao = quarto.TAMANHO / 8.0
#         self.alvo_iso = glm.vec3(0.0, quarto.altura / 2, 0.0)
#         self.angulo_iso = math.pi / 4
#         self.raio_iso = math.hypot(5.0, 5.0)
#         self.altura_iso = 5.0
#         self.altura_visao = 22.0 * proporcao          # "zoom" da ortográfica
#         self.velocidade_zoom = 12.0 * proporcao
#         self.altura_visao_min = 5.0 * proporcao
#         self.altura_visao_max = 40.0 * proporcao
#
#         # --- valores da visão do gato (copiados de demo_gato.py) ---
#         self.angulo_gato = 0.8
#         self.raio_gato = 1.75
#         self.altura_gato = 1.0
#
#         self.olho = glm.vec3(0)    # posição da câmera, recalculada todo frame
#         self.alvo = glm.vec3(0)    # para onde ela olha
#
#     alternar(self):
#         self.modo = SEGUIR_GATO se self.modo == ISOMETRICA, senão ISOMETRICA
#
#     atualizar(self, janela, dt, gato):
#         # As setas esquerda/direita giram a câmera nos DOIS modos.
#         giro = 0
#         se seta esquerda pressionada: giro -= 1.5 * dt
#         se seta direita pressionada:  giro += 1.5 * dt
#
#         se self.modo == ISOMETRICA:
#             self.angulo_iso += giro
#
#             # Deslocar o alvo (era projecao.moverCamera, que usava as setas e
#             # brigava com o giro). Agora usa W/A/S/D, no plano do chão:
#             # o olho fica em alvo + (r*sin(a), h, r*cos(a)), então a direção
#             # do olho para o alvo, projetada no chão, é (-sin(a), 0, -cos(a))
#             frente  = glm.vec3(-sin(angulo_iso), 0, -cos(angulo_iso))
#             direita = glm.cross(frente, glm.vec3(0, 1, 0))
#             se W: self.alvo_iso += frente  * 3.0 * dt
#             se S: self.alvo_iso -= frente  * 3.0 * dt
#             se D: self.alvo_iso += direita * 3.0 * dt
#             se A: self.alvo_iso -= direita * 3.0 * dt
#
#             # O zoom saiu do W/S (agora é deslocamento) e vai para o scroll do
#             # mouse: ver zoom() abaixo, chamado pelo callback de scroll no main.py.
#
#             self.alvo = self.alvo_iso
#             self.olho = alvo + (raio_iso * sin(angulo_iso), altura_iso, raio_iso * cos(angulo_iso))
#
#         senão (SEGUIR_GATO):
#             self.angulo_gato += giro
#             self.alvo = gato.posicao + (0, 0.2, 0)
#             self.olho = alvo + (raio_gato * sin(angulo_gato), altura_gato, raio_gato * cos(angulo_gato))
#
#     zoom(self, quantidade):          # quantidade = yoffset do scroll
#         self.altura_visao -= quantidade * self.velocidade_zoom * 0.1
#         limitar altura_visao entre altura_visao_min e altura_visao_max
#
#     view(self):
#         devolver glm.lookAt(self.olho, self.alvo, glm.vec3(0, 1, 0))
#
#     projecao(self, aspecto):
#         se self.modo == ISOMETRICA:
#             a = self.altura_visao
#             devolver glm.ortho(-a * aspecto / 2, a * aspecto / 2, -a / 2, a / 2, 0.1, 100.0)
#         senão:
#             devolver glm.perspective(glm.radians(45), aspecto, 0.05, 50)
#
#     posicao_olho(self):              # usado em shader.vec3("uViewPos", ...)
#         devolver self.olho
#
# -----------------------------------------------------------------------------
# COMO O main.py USA
# -----------------------------------------------------------------------------
# camera = Camera(quarto)
# a cada frame:
#     camera.atualizar(janela, dt, gato)
#     shader.mat4("uView", camera.view())
#     shader.mat4("uProj", camera.projecao(largura / altura))
#     shader.vec3("uViewPos", camera.posicao_olho())
# tecla Tab:      camera.alternar()
# scroll do mouse: camera.zoom(yoffset)   (só faz efeito no modo isométrico)
