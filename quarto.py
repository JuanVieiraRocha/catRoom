from pathlib import Path

import glm
import numpy as np
import pywavefront

from malha import MalhaOBJ, carregar_textura

PASTA = Path(__file__).resolve().parent


class Quarto:
    TAMANHO = 4.5    # largura e profundidade do quarto, em metros
    ESCALA_Y = 0.80  # mesma escala de altura usada na visão do gato

    def __init__(self,
                 caminho_obj=PASTA / "objects" / "Quarto.obj",
                 caminho_textura=PASTA / "textures" / "Wood_01-128x128.png"):
        cena = pywavefront.Wavefront(str(caminho_obj), collect_faces=True)
        vertices = np.asarray(cena.vertices, dtype=np.float32)[:, :3]

        limites_min = vertices.min(axis=0)
        limites_max = vertices.max(axis=0)
        escala_x = self.TAMANHO / (limites_max[0] - limites_min[0])
        escala_y = self.ESCALA_Y
        escala_z = self.TAMANHO / (limites_max[2] - limites_min[2])

        posicao_quarto = glm.vec3(
            -(limites_min[0] + limites_max[0]) * escala_x / 2,
            -limites_min[1] * escala_y,
            -(limites_min[2] + limites_max[2]) * escala_z / 2,
        )
        self.modelo = glm.translate(posicao_quarto) * glm.scale(
            glm.mat4(1), glm.vec3(escala_x, escala_y, escala_z)
        )

        self.altura = float((limites_max[1] - limites_min[1]) * escala_y)
        self.limites_chao = (-self.TAMANHO / 2, self.TAMANHO / 2,
                             -self.TAMANHO / 2, self.TAMANHO / 2)

        textura = carregar_textura(str(caminho_textura))
        self.malha = MalhaOBJ(cena, textura=textura, especular=0.25, brilho=10.0)

    def desenhar(self, shader):
        self.malha.desenhar(shader, self.modelo)