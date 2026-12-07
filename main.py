# =============================================================================
# main.py  -  PASSOS 7, 8, 9 e 10 DO PLANO: o jogo único com a classe Jogo
# =============================================================================
# Arquivo só com pseudocódigo comentado. Implementar seguindo o PDF
# "Passo a passo de implementação" (seções Passo 7 a Passo 10).
#
# Este arquivo depende de cena.py (passo 4) e camera.py (passo 6).
# Enquanto ele não estiver pronto, os programas que rodam são:
#   python demo_gato.py         (visão do gato)
#   python visaoIsometrica.py   (visão isométrica)
#
# Ideia: um mundo só (quarto, móveis, gato) e duas câmeras sobre ele.
#   - modo "decorar": câmera isométrica, mover móveis
#   - modo "brincar": câmera seguindo o gato, ações do gato
# O loop é o mesmo nos dois modos; só mudam a câmera e o que as teclas fazem.
#
# -----------------------------------------------------------------------------
# IMPORTS
# -----------------------------------------------------------------------------
from pathlib import Path
import random
import glfw
import glm
from OpenGL.GL import *
from malha import Cubo, Shader, carregar_textura
from quarto import Quarto
from cena import criar_moveis_iniciais
from camera import Camera, ISOMETRICA, SEGUIR_GATO
from gato import Gato

PASTA = Path(__file__).resolve().parent

# -----------------------------------------------------------------------------
# CLASSE Jogo  (passo 7)
# -----------------------------------------------------------------------------
class Jogo:

    def __init__(self):
       # 1. Janela: o mesmo bloco de demo_gato.py / visaoIsometrica.py
        glfw.init()
        glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
        glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
        glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)
        glfw.window_hint(glfw.OPENGL_FORWARD_COMPAT, True)
        self.janela = glfw.create_window(1000, 700, "catRoom", None, None)
        glfw.make_context_current(self.janela)
        glfw.swap_interval(1)
        glEnable(GL_DEPTH_TEST)

        # 2. Recursos criados UMA vez (só depois do contexto existir)
        self.shader = Shader()
        self.cubo = Cubo()
        self.quarto = Quarto()
        self.moveis = criar_moveis_iniciais()          # lista de ObjetoCena
        self.gato = Gato(self.cubo)
        self.textura_gato = carregar_textura(str(PASTA / "textures" / "pelagemGato.jpg"))
        self.camera = Camera(self.quarto)

        # 3. Estado do jogo
        self.dinheiro = 0
        self.anterior = glfw.get_time()

        # 4. Callbacks de entrada
        glfw.set_key_callback(self.janela, self.tecla)
        glfw.set_scroll_callback(self.janela, self.rolar)

    # ------------------------------------------------------------ entrada
    def tecla(self, janela, key, scancode, acao, mods):     # passos 8 e 9
        if acao != glfw.PRESS:
            return

        # Teclas que valem nos dois modos
        if key == glfw.KEY_ESCAPE: glfw.set_window_should_close(janela, True)
        if key == glfw.KEY_TAB: self.camera.alternar()             # passo 8: troca de modo

        # Passo 9: mapa de teclas separado por modo (acaba com os conflitos:
        # hoje W/S é zoom na isométrica e andar/sentar no gato)
        if self.camera.modo == SEGUIR_GATO:
            # mesmas teclas e mesma lógica de demo_gato.tecla()
            if key == glfw.KEY_W:
                self.gato.ir_para(random.uniform(-1, 1), random.uniform(-1, 1))
            if key == glfw.KEY_S:
                self.gato.sentar()
            if key == glfw.KEY_F:
                self.dinheiro += self.gato.interagir("comendo")
            if key == glfw.KEY_C:
                self.dinheiro += self.gato.interagir("carinho")
            if key == glfw.KEY_B:
                self.dinheiro += self.gato.interagir("brincando")
            if key == glfw.KEY_1:
                self.gato.trocar_pelagem("laranja")
            if key == glfw.KEY_2:
                self.gato.trocar_pelagem("cinza")
            if key == glfw.KEY_3:
                self.gato.trocar_pelagem("frajola")
        else:
            (ISOMETRICA)
            # W/A/S/D movem a câmera (lidas com get_key dentro de camera.atualizar)
            # Aqui entram depois as teclas de decorar: escolher móvel, girar,
            # confirmar posição (documento de próximos passos, etapa 3).

    def rolar(self, janela, xoffset, yoffset):
        if self.camera.modo == ISOMETRICA: 
            self.camera.zoom(yoffset)

    # ------------------------------------------------------------ update
    def atualizar(self, dt):
        self.gato.update(dt)               # o gato anda sozinho também no modo decorar
        self.camera.atualizar(self.janela, dt, self.gato)

    # ------------------------------------------------------------ desenho
    def configurar_luzes(self):
        # mesmos valores de demo_gato.py e visaoIsometrica.py (eram iguais nos dois)
        self.shader.vec3("uLuz.posicao", (0.0, 5.0, 0.0))
        self.shader.vec3("uLuz.cor", (1, 1, 1))
        self.shader.vec3("uLuzAmbiente", (0.35, 0.35, 0.4))

    def desenhar(self):
        largura, altura = glfw.get_framebuffer_size(self.janela)
        if largura == 0 or altura == 0:
            return   # janela minimizada
        glViewport(0, 0, largura, altura)
        glClearColor(0.10, 0.22, 0.07, 1.0)        # escolher uma cor (gato usava azul claro, isométrica verde)
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        self.shader.usar()
        self.shader.mat4("uView", self.camera.view())
        self.shader.mat4("uProj", self.camera.projecao(largura / altura))
        self.shader.vec3("uViewPos", self.camera.posicao_olho())
        self.configurar_luzes()

        self.quarto.desenhar(self.shader)

        # gato: mesma ordem de demo_gato.py (textura depois do quarto)
        glActiveTexture(GL_TEXTURE0)
        glBindTexture(GL_TEXTURE_2D, self.textura_gato)
        self.gato.desenhar(self.shader)
        glBindTexture(GL_TEXTURE_2D, 0)
        self.shader.bool("uUsarTextura", False)

        for movel in self.moveis: 
            movel.desenhar(self.shader)

        modo = "decorar" if self.camera.modo == ISOMETRICA else "brincar"
        glfw.set_window_title(self.janela,
            f"catRoom  |  {modo}  |  {self.gato.estado}  |  dinheiro: ${self.dinheiro}")

    # ------------------------------------------------------------ loop
    def rodar(self):
        while not glfw.window_should_close(self.janela):
            glfw.poll_events()
            agora = glfw.get_time()
            dt = min(agora - self.anterior, 0.05)
            self.anterior = agora
            self.atualizar(dt)
            self.desenhar()
            glfw.swap_buffers(self.janela)
        glfw.terminate()

# -----------------------------------------------------------------------------
# PONTO DE ENTRADA
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    Jogo().rodar()

# -----------------------------------------------------------------------------
# PASSO 10 (depois que este arquivo fizer tudo que os outros faziam)
# -----------------------------------------------------------------------------
# - Apagar demo_gato.py, visaoIsometrica.py e projecao.py.
# - Atualizar LEIA.txt: "rode python main.py" + lista de teclas por modo.
