"""
  W  andar até um ponto aleatório
  S  sentar / levantar
  F  comer
  C  carinho
  B  brincar
  1  laranja    2  cinza        3  frajola
  Setas esquerda/direita  girar a câmera
  ESC  sair
"""
from pathlib import Path
import math
import random

import glfw
import glm
from OpenGL.GL import *

from criandoObjetos import catBed, mouse, tunnel
from gato import Gato
from malha import Cubo, MalhaOBJ, Shader, carregar_textura
from quarto import Quarto


def matriz_objeto(objeto):
    # Os objetos foram posicionados para o chão antigo, centrado em (1.1, 1, 1.1).
    posicao = glm.vec3(*objeto.position) - glm.vec3(1.1, 1.0, 1.1)
    modelo = glm.translate(glm.mat4(1), posicao)
    modelo = glm.rotate(
        modelo, glm.radians(objeto.rotation[0]), glm.vec3(1, 0, 0)
    )
    modelo = glm.rotate(
        modelo, glm.radians(objeto.rotation[1]), glm.vec3(0, 1, 0)
    )
    modelo = glm.rotate(
        modelo, glm.radians(objeto.rotation[2]), glm.vec3(0, 0, 1)
    )
    return glm.scale(modelo, glm.vec3(*objeto.scale))


def main():
    glfw.init()
    glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
    glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
    glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)
    glfw.window_hint(glfw.OPENGL_FORWARD_COMPAT, True)
    janela = glfw.create_window(1000, 650, "Gato", None, None)
    glfw.make_context_current(janela)
    glfw.swap_interval(1)
    glEnable(GL_DEPTH_TEST)

    shader = Shader()
    cubo = Cubo()
    # [ALTERAÇÃO - merge] A branch lights criava o gato em y = 0.25, mas o chão do
    # quarto fica em y = 0 e ir_para() leva o gato para y = 0 (ele "descia" ao andar).
    # Ficou a posição da master: o gato nasce no chão.
    gato = Gato(cubo)
    cama = MalhaOBJ(catBed.obj)
    rato = MalhaOBJ(mouse.obj)
    tunel = MalhaOBJ(tunnel.obj)
    # [ALTERAÇÃO - passo 5] O quarto da branch lights substitui o cubo achatado
    # que servia de chão. A escala dele agora é calculada em quarto.py.
    quarto = Quarto()

    # Carrega a textura do pelo do gato
    caminho_textura = Path(__file__).resolve().parent / "textures" / "pelagemGato.jpg"
    textura_gato = carregar_textura(str(caminho_textura))

    shader.usar()
    shader.sampler2D("uTextura", 0)

    dinheiro = 0
    angulo_camera = 0.8

    def tecla(janela, key, scancode, acao, mods):
        nonlocal dinheiro
        if acao != glfw.PRESS:
            return
        if key == glfw.KEY_ESCAPE:
            glfw.set_window_should_close(janela, True)
        elif key == glfw.KEY_W:
            gato.ir_para(random.uniform(-1, 1), random.uniform(-1, 1))
        elif key == glfw.KEY_S:
            gato.sentar()
        elif key == glfw.KEY_F:
            dinheiro += gato.interagir("comendo")
        elif key == glfw.KEY_C:
            dinheiro += gato.interagir("carinho")
        elif key == glfw.KEY_B:
            dinheiro += gato.interagir("brincando")
        elif key == glfw.KEY_1:
            gato.trocar_pelagem("laranja")
        elif key == glfw.KEY_2:
            gato.trocar_pelagem("cinza")
        elif key == glfw.KEY_3:
            gato.trocar_pelagem("frajola")

    glfw.set_key_callback(janela, tecla)
    anterior = glfw.get_time()

    while not glfw.window_should_close(janela):
        agora = glfw.get_time()
        dt = min(agora - anterior, 0.05)
        anterior = agora

        if glfw.get_key(janela, glfw.KEY_LEFT) == glfw.PRESS:
            angulo_camera -= 1.5 * dt
        if glfw.get_key(janela, glfw.KEY_RIGHT) == glfw.PRESS:
            angulo_camera += 1.5 * dt

        gato.update(dt)

        w, h = glfw.get_framebuffer_size(janela)
        glViewport(0, 0, w, h)
        glClearColor(0.75, 0.82, 0.88, 1)
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        # câmera girando em volta do gato
        # [ALTERAÇÃO - merge] Distância e altura da câmera e posição da luz vieram da
        # branch lights (1.75 / 1.0 e luz no centro do teto), que foram ajustadas para
        # o quarto com paredes. Os valores da master (0.8 / 0.2) eram para o chão solto.
        alvo = gato.posicao + glm.vec3(0, 0.2, 0)
        olho = alvo + glm.vec3(1.75 * math.sin(angulo_camera),
                               1.0, 1.75 * math.cos(angulo_camera))
        shader.usar()
        shader.mat4("uView", glm.lookAt(olho, alvo, glm.vec3(0, 1, 0)))
        shader.mat4("uProj", glm.perspective(
            glm.radians(45), w / max(h, 1), 0.05, 50))
        shader.vec3("uViewPos", olho)
        shader.vec3("uLuz.posicao", (0.0, 5.0, 0.0))
        shader.vec3("uLuz.cor", (1, 1, 1))
        shader.vec3("uLuzAmbiente", (0.35, 0.35, 0.4))

        quarto.desenhar(shader)

        # Ativa a textura para o gato (depois do quarto, que usa a madeira na unidade 0)
        glActiveTexture(GL_TEXTURE0)
        glBindTexture(GL_TEXTURE_2D, textura_gato)
        gato.desenhar(shader)
        # Desvincula a textura após desenhar o gato
        glBindTexture(GL_TEXTURE_2D, 0)
        shader.bool("uUsarTextura", False)

        cama.desenhar(shader, matriz_objeto(catBed))
        rato.desenhar(shader, matriz_objeto(mouse))
        tunel.desenhar(shader, matriz_objeto(tunnel))

        glfw.set_window_title(
            janela, f"Gato  |  {gato.estado}  |  dinheiro: ${dinheiro}")
        glfw.swap_buffers(janela)
        glfw.poll_events()

    glfw.terminate()


if __name__ == "__main__":
    main()
