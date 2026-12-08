from pathlib import Path
import random
import glfw
import glm
from OpenGL.GL import *
from malha import Cubo, Shader, carregar_textura
from quarto import Quarto
# [ALTERAÇÃO - passo 6] Importa ajustar_ao_lugar, pode_colocar, area_util e GRADE para regras e grade
from cena import (criar_moveis_iniciais, criar_objeto, CATALOGO,
                  ORDEM_CATALOGO, ajustar_ao_lugar, pode_colocar, area_util, GRADE)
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
        self.dinheiro = 30  # [ALTERAÇÃO - passo 8] Começa com $30 para comprar móveis no modo decorar
        self.anterior = glfw.get_time()
        self.abajur_ligado = True
        # [ALTERAÇÃO - passo 5] Estado da prévia de posicionamento no modo decorar
        self.previa = None
        self.original = None
        self.posicao_valida = False
        self.motivo = ""
        self.luzes = [
            Luz(PONTUAL, (0.9, 0.9, 0.85), posicao=(0, 3.5, 0), linear=0.09, quadratica=0.032),
            Luz(DIRECIONAL, (0.35, 0.40, 0.55), direcao=(-0.6, -0.5, 0.3)),
        ]

        # 4. Callbacks de entrada
        glfw.set_key_callback(self.janela, self.tecla)
        glfw.set_scroll_callback(self.janela, self.rolar)
        glfw.set_mouse_button_callback(self.janela, self.clicar)  # [ALTERAÇÃO - passo 5]

# ------------------------------------------------------------ entrada

    def tecla(self, janela, key, scancode, acao, mods):     # passos 8 e 9
        # [ALTERAÇÃO - passo 5] Aceita PRESS e REPEAT para segurar Q/E girar várias vezes
        if acao == glfw.RELEASE:
            return

        # Teclas que valem nos dois modos
        if key == glfw.KEY_ESCAPE:
            # [ALTERAÇÃO - passo 5] Esc primeiro cancela a prévia antes de fechar o jogo
            if self.previa is not None:
                self.cancelar_previa()
                return
            glfw.set_window_should_close(janela, True)
        if key == glfw.KEY_TAB and acao == glfw.PRESS:
            self.cancelar_previa()  # [ALTERAÇÃO - passo 5] não deixar prévia solta ao trocar de modo
            self.camera.alternar()             # passo 8: troca de modo
        # [ALTERAÇÃO - passo 4] Tecla L alterna o abajur nos dois modos
        if key == glfw.KEY_L and acao == glfw.PRESS:
            self.abajur_ligado = not self.abajur_ligado

        # Passo 9: mapa de teclas separado por modo (acaba com os conflitos:
        # hoje W/S é zoom na isométrica e andar/sentar no gato)
        if self.camera.modo == SEGUIR_GATO:
            if acao != glfw.PRESS:
                return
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
        else:
            # [ALTERAÇÃO - passo 5] Modo decorar: escolher objeto (1..8) e mover/girar/escalar prévia
            if glfw.KEY_1 <= key <= glfw.KEY_8 and acao == glfw.PRESS:
                indice = key - glfw.KEY_1
                if indice < len(ORDEM_CATALOGO):
                    self.cancelar_previa()
                    self.previa = criar_objeto(ORDEM_CATALOGO[indice])
                    self.original = None
            if self.previa is None:
                return
            dados = CATALOGO[self.previa.nome]
            if key == glfw.KEY_Q:
                self.previa.girar(90)
            if key == glfw.KEY_E:
                self.previa.girar(-90)
            if key in (glfw.KEY_EQUAL, glfw.KEY_KP_ADD, glfw.KEY_X):
                self.escalar_previa(1.1, dados)
            if key in (glfw.KEY_MINUS, glfw.KEY_KP_SUBTRACT, glfw.KEY_Z):
                self.escalar_previa(1 / 1.1, dados)
            if key in (glfw.KEY_ENTER, glfw.KEY_KP_ENTER):
                self.confirmar_previa()
            if key in (glfw.KEY_DELETE, glfw.KEY_BACKSPACE):
                # [ALTERAÇÃO - passo 8] Devolve metade do preço ao remover móvel que já estava no quarto
                if self.original is not None:
                    self.dinheiro += CATALOGO[self.previa.nome].get("preco", 0) // 2
                self.previa = None
                self.original = None

    def escalar_previa(self, fator, dados):
        atual = self.previa.escala.x
        padrao = dados["escala"][0]
        nova = atual * fator
        if dados.get("escala_min", 0) * padrao <= nova <= dados.get("escala_max", 99) * padrao:
            self.previa.redimensionar(fator)

    def mouse_no_plano(self, altura=0.0):
        x, y = glfw.get_cursor_pos(self.janela)
        larg, alt = glfw.get_window_size(self.janela)
        if larg == 0 or alt == 0:
            return None
        viewport = glm.vec4(0, 0, larg, alt)
        view = self.camera.view()
        proj = self.camera.projecao(larg / alt)
        y_gl = alt - y
        perto = glm.unProject(glm.vec3(x, y_gl, 0.0), view, proj, viewport)
        longe = glm.unProject(glm.vec3(x, y_gl, 1.0), view, proj, viewport)
        direcao = longe - perto
        if abs(direcao.y) < 1e-6:
            return None
        t = (altura - perto.y) / direcao.y
        if t < 0:
            return None
        return perto + direcao * t

    def clicar(self, janela, botao, acao, mods):
        if self.camera.modo != ISOMETRICA or acao != glfw.PRESS:
            return
        if botao == glfw.MOUSE_BUTTON_LEFT:
            if self.previa is not None:
                self.confirmar_previa()
            else:
                self.pegar_movel_sob_mouse()
        if botao == glfw.MOUSE_BUTTON_RIGHT and self.previa is not None:
            self.previa.girar(90)

    def pegar_movel_sob_mouse(self):
        ponto = self.mouse_no_plano(0.0)
        if ponto is None:
            return
        for movel in reversed(self.moveis):
            if movel.contem(ponto.x, ponto.z):
                # [ALTERAÇÃO - passo 8] Recusa pegar móvel que tenha outro apoiado nele
                if any(getattr(m, "apoiado_em", None) is movel for m in self.moveis):
                    return
                self.moveis.remove(movel)
                self.original = movel.copia()
                self.previa = movel
                self.posicao_valida = True
                return

    # [ALTERAÇÃO - passo 8] Cobra o preço ao comprar item novo do catálogo; mover item existente é grátis
    def confirmar_previa(self):
        if self.previa is None or not self.posicao_valida:
            return
        if self.original is None:
            preco = CATALOGO[self.previa.nome].get("preco", 0)
            if self.dinheiro < preco:
                self.motivo = f"faltam ${preco - self.dinheiro}"
                return
            self.dinheiro -= preco
        self.moveis.append(self.previa)
        self.previa = None
        self.original = None

    def cancelar_previa(self):
        if self.original is not None:
            self.moveis.append(self.original)
        self.previa = None
        self.original = None

    def rolar(self, janela, xoffset, yoffset):
        if self.camera.modo == ISOMETRICA: 
            self.camera.zoom(yoffset)

# ------------------------------------------------------------ update

    def atualizar(self, dt):
        self.gato.update(dt)               # o gato anda sozinho também no modo decorar
        self.camera.atualizar(self.janela, dt, self.gato)
        # [ALTERAÇÃO - passo 6] Ajusta a prévia ao lugar (chão/superfície/parede) e valida posição
        if self.camera.modo == ISOMETRICA and self.previa is not None:
            ponto = self.mouse_no_plano(0.0)
            if ponto is not None:
                ajustar_ao_lugar(self.previa, ponto, self.moveis, self.quarto)
                self.posicao_valida, self.motivo = pode_colocar(self.previa, self.moveis, self.quarto)
                # [ALTERAÇÃO - passo 8] Se for compra nova sem dinheiro suficiente, invalida a prévia (vermelha) e informa quanto falta
                if self.posicao_valida and self.original is None:
                    preco = CATALOGO[self.previa.nome].get("preco", 0)
                    if self.dinheiro < preco:
                        self.posicao_valida = False
                        self.motivo = f"faltam ${preco - self.dinheiro}"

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

    # [ALTERAÇÃO - passo 6] Grade no chão (25 cm) desenhada com Cubo e uEmissivo durante o posicionamento
    def desenhar_grade(self):
        xmin, xmax, zmin, zmax = area_util(self.quarto)
        self.shader.material((0.95, 0.95, 0.95), 0.0, 1.0)
        self.shader.bool("uEmissivo", True)
        largura_x = xmax - xmin
        largura_z = zmax - zmin
        x = xmin
        while x <= xmax + 1e-6:
            m = glm.translate(glm.vec3(x, 0.003, (zmin + zmax) / 2)) * glm.scale(glm.vec3(0.01, 0.002, largura_z))
            self.cubo.desenhar(self.shader, m)
            x += GRADE
        z = zmin
        while z <= zmax + 1e-6:
            m = glm.translate(glm.vec3((xmin + xmax) / 2, 0.003, z)) * glm.scale(glm.vec3(largura_x, 0.002, 0.01))
            self.cubo.desenhar(self.shader, m)
            z += GRADE
        self.shader.bool("uEmissivo", False)
        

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
        # [ALTERAÇÃO - passo 6] Grade no chão aparece somente no modo decorar com prévia ativa
        if self.camera.modo == ISOMETRICA and self.previa is not None:
            self.desenhar_grade()
        # gato: mesma ordem de demo_gato.py (textura depois do quarto)
        glActiveTexture(GL_TEXTURE0)
        glBindTexture(GL_TEXTURE_2D, self.textura_gato)
        self.gato.desenhar(self.shader)
        glBindTexture(GL_TEXTURE_2D, 0)
        self.shader.bool("uUsarTextura", False)

        for movel in self.moveis: 
            movel.desenhar(self.shader)

        # [ALTERAÇÃO - passo 6] Prévia transparente e colorida (verde se válida, vermelho se inválida)
        if self.previa is not None:
            cor = (0.2, 0.9, 0.3) if self.posicao_valida else (0.95, 0.15, 0.15)
            glEnable(GL_BLEND)
            glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
            glDepthMask(GL_FALSE)
            self.shader.bool("uDestaque", True)
            self.shader.vec3("uCorDestaque", cor)
            self.shader.float("uAlfa", 0.6)
            self.previa.desenhar(self.shader)
            self.shader.bool("uDestaque", False)
            self.shader.float("uAlfa", 1.0)
            glDepthMask(GL_TRUE)
            glDisable(GL_BLEND)

        # [ALTERAÇÃO - passo 4] Cubo emissivo na lâmpada do abajur quando ligado
        for luz in self.luzes_dos_abajures():
            if luz.ligada:
                self.shader.bool("uEmissivo", True)
                self.shader.material((1.0, 0.85, 0.5))
                self.cubo.desenhar(self.shader, glm.translate(luz.posicao) * glm.scale(glm.vec3(0.06)))
                self.shader.bool("uEmissivo", False)

        # [ALTERAÇÃO - passo 6/8] Título da janela com dicas de controle, preço de compra e motivo de posição inválida
        if self.camera.modo == ISOMETRICA:
            if self.previa is None:
                info = f"1-{len(ORDEM_CATALOGO)} escolhe | clique pega móvel"
            else:
                nome_preco = self.previa.nome
                if self.original is None:
                    nome_preco = f"{self.previa.nome} ${CATALOGO[self.previa.nome].get('preco', 0)}"
                if self.posicao_valida:
                    info = f"{nome_preco}: clique coloca | Q/E gira | +/- escala"
                else:
                    info = f"{nome_preco}: não pode ({self.motivo})"
            titulo = f"catRoom  |  decorar  |  {info}  |  dinheiro: ${self.dinheiro}"
        else:
            titulo = f"catRoom  |  brincar  |  {self.gato.estado}  |  dinheiro: ${self.dinheiro}"
        glfw.set_window_title(self.janela, titulo)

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