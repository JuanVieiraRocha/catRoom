import math

import glfw
import glm

ISOMETRICA = "isometrica"     # modo decorar
SEGUIR_GATO = "seguir_gato"   # modo brincar


class Camera:
    def __init__(self, quarto):
        self.modo = ISOMETRICA

        # --- valores da visão isométrica (copiados de visaoIsometrica.py) ---
        proporcao = quarto.TAMANHO / 8.0
        self.alvo_iso = glm.vec3(0.0, quarto.altura / 2, 0.0)
        self.angulo_iso = math.pi / 4
        self.raio_iso = math.hypot(5.0, 5.0)
        self.altura_iso = 5.0
        self.altura_visao = 11.0 * proporcao          # "zoom" da ortográfica
        self.velocidade_zoom = 12.0 * proporcao
        self.altura_visao_min = 5.0 * proporcao
        self.altura_visao_max = 40.0 * proporcao

        # --- valores da visão do gato (copiados de demo_gato.py) ---
        self.angulo_gato = 0.8
        self.raio_gato = 1.75
        self.altura_gato = 1.0

        self.alvo = glm.vec3(self.alvo_iso)
        self.olho = self.alvo + glm.vec3(
            self.raio_iso * math.sin(self.angulo_iso),
            self.altura_iso,
            self.raio_iso * math.cos(self.angulo_iso),
        )

    def alternar(self):
        self.modo = SEGUIR_GATO if self.modo == ISOMETRICA else ISOMETRICA

    def atualizar(self, janela, dt, gato):
        # As setas esquerda/direita giram a câmera nos DOIS modos.
        giro = 0.0
        if glfw.get_key(janela, glfw.KEY_LEFT) == glfw.PRESS:
            giro -= 1.5 * dt
        if glfw.get_key(janela, glfw.KEY_RIGHT) == glfw.PRESS:
            giro += 1.5 * dt

        if self.modo == ISOMETRICA:
            self.angulo_iso += giro

            # Deslocar o alvo no plano do chão usando W/A/S/D:
            # o olho fica em alvo + (r*sin(a), h, r*cos(a)), então a direção
            # do olho para o alvo, projetada no chão, é (-sin(a), 0, -cos(a)).
            frente = glm.vec3(-math.sin(self.angulo_iso), 0, -math.cos(self.angulo_iso))
            direita = glm.cross(frente, glm.vec3(0, 1, 0))
            if glfw.get_key(janela, glfw.KEY_W) == glfw.PRESS:
                self.alvo_iso += frente * 3.0 * dt
            if glfw.get_key(janela, glfw.KEY_S) == glfw.PRESS:
                self.alvo_iso -= frente * 3.0 * dt
            if glfw.get_key(janela, glfw.KEY_D) == glfw.PRESS:
                self.alvo_iso += direita * 3.0 * dt
            if glfw.get_key(janela, glfw.KEY_A) == glfw.PRESS:
                self.alvo_iso -= direita * 3.0 * dt

            self.alvo = self.alvo_iso
            self.olho = self.alvo + glm.vec3(
                self.raio_iso * math.sin(self.angulo_iso),
                self.altura_iso,
                self.raio_iso * math.cos(self.angulo_iso),
            )
        else:
            self.angulo_gato += giro
            self.alvo = gato.posicao + glm.vec3(0, 0.2, 0)
            self.olho = self.alvo + glm.vec3(
                self.raio_gato * math.sin(self.angulo_gato),
                self.altura_gato,
                self.raio_gato * math.cos(self.angulo_gato),
            )

    def zoom(self, quantidade):
        self.altura_visao -= quantidade * self.velocidade_zoom * 0.1
        self.altura_visao = max(self.altura_visao_min, min(self.altura_visao, self.altura_visao_max))

    def view(self):
        return glm.lookAt(self.olho, self.alvo, glm.vec3(0, 1, 0))

    def projecao(self, aspecto):
        if self.modo == ISOMETRICA:
            a = self.altura_visao
            return glm.ortho(-a * aspecto / 2, a * aspecto / 2, -a / 2, a / 2, 0.1, 100.0)
        return glm.perspective(glm.radians(45), aspecto, 0.05, 50)

    def posicao_olho(self):
        return self.olho
