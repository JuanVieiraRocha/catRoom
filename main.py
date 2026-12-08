from pathlib import Path
import random
import glfw
import glm
from OpenGL.GL import *
from malha import Cubo, Shader, carregar_textura
from quarto import Quarto
from cena import criar_moveis_iniciais, criar_objeto, CATALOGO
from camera import Camera, ISOMETRICA, SEGUIR_GATO
from gato import Gato
from luzes import Luz, PONTUAL, DIRECIONAL

PASTA = Path(__file__).resolve().parent
MATERIAIS = { # especular brilho aparência
    "madeira": (0.15, 8.0), # fosca, reflexo largo e fraco
    "tecido": (0.02, 2.0), # quase sem brilho
    "papelao": (0.05, 4.0),
    "plastico": (0.50, 32.0), # reflexo médio
    "ceramica": (0.60, 48.0),
    "metal": (0.90, 96.0), # reflexo forte e pequeno
}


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
        self.abajur_ligado = True
        self.luzes = [
            Luz(PONTUAL, (0.9, 0.9, 0.85), posicao=(0, 3.5, 0), linear=0.09, quadratica=0.032),
            Luz(DIRECIONAL, (0.35, 0.40, 0.55), direcao=(-0.6, -0.5, 0.3)),
        ]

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
        # [ALTERAÇÃO - passo 4] Tecla L alterna o abajur nos dois modos
        if key == glfw.KEY_L: self.abajur_ligado = not self.abajur_ligado

        # Passo 9: mapa de teclas separado por modo (acaba com os conflitos:
        # hoje W/S é zoom na isométrica e andar/sentar no gato)
        if self.camera.modo == SEGUIR_GATO:
            # mesmas teclas e mesma lógica de demo_gato.tecla()
            if key == glfw.KEY_W:
                self.gato.ir_para(random.uniform(-2, 2), random.uniform(-2, 2))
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

    def rolar(self, janela, xoffset, yoffset):
        if self.camera.modo == ISOMETRICA: 
            self.camera.zoom(yoffset)

# ------------------------------------------------------------ update

    def atualizar(self, dt):
        self.gato.update(dt)               # o gato anda sozinho também no modo decorar
        self.camera.atualizar(self.janela, dt, self.gato)

    # [ALTERAÇÃO - passo 4] Vetor de luzes (teto + janela + abajures) e remoção da versão antiga duplicada
    def configurar_luzes(self):
        luzes = self.luzes + self.luzes_dos_abajures()
        for i, luz in enumerate(luzes[:4]):
            luz.enviar(self.shader, i)
        self.shader.int("uNumLuzes", min(len(luzes), 4))
        self.shader.vec3("uLuzAmbiente", (0.25, 0.25, 0.30))
        self.shader.float("uAlturaCorte", 100.0)
        self.shader.float("uAlfa", 1.0)
        self.shader.bool("uDestaque", False)
        self.shader.bool("uEmissivo", False)

# ------------------------------------------------------------ desenho

    def luzes_dos_abajures(self):
        resultado = []
        for movel in self.moveis:
            if movel.nome == "abajur":
                x0, x1, y0, y1, z0, z1 = movel.caixa()
                pos = glm.vec3((x0 + x1) / 2, y0 + (y1 - y0) * 0.82, (z0 + z1) / 2)
                luz = Luz(PONTUAL, (1.0, 0.6, 0.25), posicao=pos, linear=0.7, quadratica=1.8)
                luz.ligada = self.abajur_ligado
                resultado.append(luz)
        return resultado
        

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
        self.shader.float("uAlturaCorte", 100.0)
        if self.camera.modo == ISOMETRICA:
            self.shader.float("uAlturaCorte", 0.6)
        self.quarto.desenhar(self.shader)
        self.shader.float("uAlturaCorte", 100.0)
        # gato: mesma ordem de demo_gato.py (textura depois do quarto)
        glActiveTexture(GL_TEXTURE0)
        glBindTexture(GL_TEXTURE_2D, self.textura_gato)
        self.gato.desenhar(self.shader)
        glBindTexture(GL_TEXTURE_2D, 0)
        self.shader.bool("uUsarTextura", False)

        for movel in self.moveis: 
            movel.desenhar(self.shader)

        # [ALTERAÇÃO - passo 4] Cubo emissivo na lâmpada do abajur quando ligado
        for luz in self.luzes_dos_abajures():
            if luz.ligada:
                self.shader.bool("uEmissivo", True)
                self.shader.material((1.0, 0.85, 0.5))
                self.cubo.desenhar(self.shader, glm.translate(luz.posicao) * glm.scale(glm.vec3(0.06)))
                self.shader.bool("uEmissivo", False)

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