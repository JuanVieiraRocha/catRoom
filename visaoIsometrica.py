import glfw
from OpenGL.GL import *
from camera import Camera
from malha import Shader
from quarto import Quarto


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
    camera = Camera(quarto)
    tempo_anterior = glfw.get_time()

    while not glfw.window_should_close(janela):
        glfw.poll_events()
        tempo_atual = glfw.get_time()
        delta_tempo = min(tempo_atual - tempo_anterior, 0.05)
        tempo_anterior = tempo_atual
        camera.atualizar(janela, delta_tempo, None)

        largura, altura = glfw.get_framebuffer_size(janela)
        if largura == 0 or altura == 0:
            continue

        glViewport(0, 0, largura, altura)
        glClearColor(0.10, 0.22, 0.07, 1.0) # rgba(26, 57, 19, 0.8)
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        aspect_ratio = largura / altura

        shader.usar()
        shader.mat4("uView", camera.view())
        shader.mat4("uProj", camera.projecao(aspect_ratio))
        shader.vec3("uViewPos", camera.posicao_olho())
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
