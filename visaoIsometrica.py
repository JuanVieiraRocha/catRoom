import math

import glfw
from OpenGL.GL import *
import glm
from malha import Shader
from quarto import Quarto
import projecao


def main():
    if not glfw.init():
        raise RuntimeError("Não foi possível inicializar o GLFW")

    glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
    glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
    glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)
    glfw.window_hint(glfw.OPENGL_FORWARD_COMPAT, True)
    janela = glfw.create_window(1000, 700, "Quarto - visão isométrica", None, None)
    if not janela:
        glfw.terminate()
        raise RuntimeError("Não foi possível criar a janela OpenGL")

    glfw.make_context_current(janela)
    glfw.swap_interval(1)
    glEnable(GL_DEPTH_TEST)

    shader = Shader()
    # [ALTERAÇÃO - passo 5] O quarto (malha, escala de 4,5 m e textura de madeira)
    # agora vem de quarto.py, o mesmo usado na visão do gato.
    quarto = Quarto()

    # Câmera
    # [ALTERAÇÃO - passo 5] O alvo era (3.5, ..., 3.5) e o zoom era 22 para o quarto
    # de 8,0 m. Com o quarto de 4,5 m, o alvo passa ao centro do quarto e os valores
    # de zoom foram multiplicados pela mesma proporção (4,5 / 8,0).
    proporcao = Quarto.TAMANHO / 8.0
    alvo = [0.0, quarto.altura / 2, 0.0]
    angulo_camera = math.pi / 4
    raio_camera = math.hypot(5.0, 5.0)
    altura_camera = 5.0
    olho = [
        alvo[0] + raio_camera * math.sin(angulo_camera),
        alvo[1] + altura_camera,
        alvo[2] + raio_camera * math.cos(angulo_camera),
    ]
    tempo_anterior = glfw.get_time()
    altura_visao = 22.0 * proporcao
    velocidade_zoom = 12.0 * proporcao
    altura_visao_min = 5.0 * proporcao
    altura_visao_max = 40.0 * proporcao

    while not glfw.window_should_close(janela):
        glfw.poll_events()
        tempo_atual = glfw.get_time()
        delta_tempo = min(tempo_atual - tempo_anterior, 0.05)
        tempo_anterior = tempo_atual
        olho, alvo = projecao.moverCamera(janela, olho, alvo, delta_tempo)
        if glfw.get_key(janela, glfw.KEY_W) == glfw.PRESS:
            altura_visao -= velocidade_zoom * delta_tempo
        if glfw.get_key(janela, glfw.KEY_S) == glfw.PRESS:
            altura_visao += velocidade_zoom * delta_tempo
        altura_visao = max(altura_visao_min, min(altura_visao, altura_visao_max))
        if glfw.get_key(janela, glfw.KEY_LEFT) == glfw.PRESS:
            angulo_camera -= 1.5 * delta_tempo
        if glfw.get_key(janela, glfw.KEY_RIGHT) == glfw.PRESS:
            angulo_camera += 1.5 * delta_tempo
        olho = [
            alvo[0] + raio_camera * math.sin(angulo_camera),
            alvo[1] + altura_camera,
            alvo[2] + raio_camera * math.cos(angulo_camera),
        ]

        largura, altura = glfw.get_framebuffer_size(janela)
        if largura == 0 or altura == 0:
            continue

        glViewport(0, 0, largura, altura)
        glClearColor(0.10, 0.22, 0.07, 1.0) # rgba(26, 57, 19, 0.8)
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        aspect_ratio = largura / altura
        projecao_isometrica = glm.ortho(
            -altura_visao * aspect_ratio / 2,
            altura_visao * aspect_ratio / 2,
            -altura_visao / 2,
            altura_visao / 2,
            0.1,
            100.0,
        )
        matriz_view = glm.lookAt(
            glm.vec3(*olho), glm.vec3(*alvo), glm.vec3(0, 1, 0)
        )

        shader.usar()
        shader.mat4("uView", matriz_view)
        shader.mat4("uProj", projecao_isometrica)
        shader.vec3("uViewPos", olho)
        shader.vec3("uLuz.posicao", (0.0, 5.0, 0.0))
        shader.vec3("uLuz.cor", (1.0, 1.0, 1.0))
        shader.vec3("uLuzAmbiente", (0.35, 0.35, 0.4))

        # [ALTERAÇÃO - passo 3] A textura era carregada aqui dentro do loop (uma
        # textura nova por frame). Agora é carregada uma vez dentro de Quarto().
        quarto.desenhar(shader)

        glfw.swap_buffers(janela)

    glfw.terminate()


if __name__ == "__main__":
    main()
