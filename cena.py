from pathlib import Path
import glm
import pywavefront
from malha import MalhaOBJ, carregar_textura
#
PASTA_OBJ = Path(__file__).resolve().parent / "objects"
PASTA_TEX = PASTA_OBJ.parent / "textures"
MATERIAIS = {  # especular brilho aparência
    "madeira": (0.15, 8.0),  # fosca, reflexo largo e fraco
    "tecido": (0.02, 2.0),  # quase sem brilho
    "papelao": (0.05, 4.0),
    "plastico": (0.50, 32.0),  # reflexo médio
    "ceramica": (0.60, 48.0),
    "metal": (0.90, 96.0),  # reflexo forte e pequeno
}
CATALOGO = {
    "cama":    {"arquivo": "CatBed.obj",         "posicao": (0.4, 0.0, 0.4),     "escala": (0.5, 0.5, 0.5),
                "lugar": "chao", "material": "tecido"},
    "rato":    {"arquivo": "mouse.obj",          "posicao": (0.4, 0.07, 0.4),    "escala": (0.16, 0.16, 0.16),
                "lugar": "superficie_ou_chao", "material": "plastico"},
    "tunel":   {"arquivo": "tunnel.obj",         "posicao": (-1.0, 0.076, -0.5), "escala": (1.8, 1.8, 1.8),
                "lugar": "chao", "material": "plastico"},
    # [ALTERAÇÃO - passo 3/4] Abajur (lampRoundFloor) e móveis adicionais (rugRound, tableCoffee)
    "abajur":  {"arquivo": "lampRoundFloor.obj", "posicao": (-1.5, 0.0, -1.5),   "escala": (1.4, 1.4, 1.4),
                "lugar": "superficie_ou_chao", "material": "metal", "luz": True},
    "tapete":  {"arquivo": "rugRound.obj",       "posicao": (-0.5, 0.0, 0.5),  "escala": (1.5, 1.0, 1.5),
                "lugar": "chao", "material": "tecido"},
    "mesinha": {"arquivo": "tableCoffee.obj",    "posicao": (1.0, 0.0, -1.2),    "escala": (1.5, 1.5, 1.5),
                "lugar": "chao", "material": "madeira", "superficie": True},
}

# [ALTERAÇÃO - passo 5] Ordem fixa para as teclas 1..8 e grade de 25 cm no modo decorar
ORDEM_CATALOGO = ["cama", "rato", "tunel", "abajur", "tapete", "mesinha"]
GRADE = 0.25


def na_grade(v):
    return round(v / GRADE) * GRADE

#
# -----------------------------------------------------------------------------
# CLASSE ObjetoCena
# -----------------------------------------------------------------------------


class ObjetoCena:

    def __init__(self, nome, malha, posicao=(0, 0, 0), rotacao_y=0.0, escala=(1, 1, 1)):
        self.nome = nome                    # ex.: "cama", "rato", "tunel"
        self.malha = malha                  # um MalhaOBJ já criado (GPU)
        self.posicao = glm.vec3(posicao)    # metros, coordenadas do quarto
        self.rotacao_y = rotacao_y          # graus, giro em torno do eixo Y
        self.escala = glm.vec3(escala)
        self.lugar = "chao"
        self.material = None

    def caixa(self):
        m = self.matriz_modelo()
        mn, mx = self.malha.minimo, self.malha.maximo
        cantos = []
        for x in (mn.x, mx.x):
            for y in (mn.y, mx.y):
                for z in (mn.z, mx.z):
                    p = m * glm.vec4(x, y, z, 1.0)
                    cantos.append(p)
        xs = [c.x for c in cantos]
        ys = [c.y for c in cantos]
        zs = [c.z for c in cantos]
        return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))

    def sobrepoe(self, outro):
        a = self.caixa()
        b = outro.caixa()
        folga = 0.01
        return (a[0] < b[1] - folga and a[1] > b[0] + folga and a[4] < b[5] - folga and a[5] > b[4] + folga)

    def topo(self):
        return self.caixa()[3]

    def contem(self, x, z):
        c = self.caixa()
        return c[0] <= x <= c[1] and c[4] <= z <= c[5]

    def copia(self):
        novo = ObjetoCena(self.nome, self.malha, self.posicao,
                          self.rotacao_y, self.escala)
        novo.lugar = self.lugar
        novo.material = self.material
        return novo

    def apoiar_em(self, altura_apoio):
        self.posicao.y = 0.0
        base = self.caixa()[2]
        self.posicao.y = altura_apoio - base

    def matriz_modelo(self):
        # Mesma lógica de demo_gato.matriz_objeto, mas SEM o desconto de
        # (1.1, 1.0, 1.1): as posições já são guardadas no quarto novo.
        m = glm.translate(glm.mat4(1), self.posicao)
        m = glm.rotate(m, glm.radians(self.rotacao_y), glm.vec3(0, 1, 0))
        m = glm.scale(m, self.escala)
        return m

    def desenhar(self, shader):
        self.malha.desenhar(shader, self.matriz_modelo())

     # Usados mais tarde no modo decorar (mover / girar / escalar):
    def mover(self, dx, dz):        self.posicao.x += dx; self.posicao.z += dz
    def girar(self, graus):         self.rotacao_y = (
        self.rotacao_y + graus) % 360

    def redimensionar(self, fator): self.escala *= fator

# -----------------------------------------------------------------------------
# CARREGAR UMA MALHA SÓ UMA VEZ
# -----------------------------------------------------------------------------
# Se dois objetos usam o mesmo .obj, a malha deve ir para a GPU uma vez só.


_malhas = {}   # dicionário: nome do arquivo -> MalhaOBJ


def carregar_malha(arquivo_obj, textura=None, material=None):
    if arquivo_obj not in _malhas:
        cena = pywavefront.Wavefront(
            str(PASTA_OBJ / arquivo_obj), collect_faces=True)
        especular, brilho = MATERIAIS.get(material, (0.1, 8.0))
        _malhas[arquivo_obj] = MalhaOBJ(cena, textura, especular, brilho)
    return _malhas[arquivo_obj]

# IMPORTANTE: MalhaOBJ cria VAO/VBO, então carregar_malha só pode ser chamada
# DEPOIS que a janela GLFW e o contexto OpenGL existem (dentro de Jogo.__init__).

# -----------------------------------------------------------------------------
# CATÁLOGO (substitui criandoObjetos.py)
# -----------------------------------------------------------------------------
# Posições convertidas do chão antigo para o quarto novo, subtraindo
# (1.1, 1.0, 1.1) dos valores de criandoObjetos.py:
#


def criar_objeto(nome):
    dados = CATALOGO[nome]
    textura = None
    if "textura" in dados:
        textura = carregar_textura(str(PASTA_TEX / dados["textura"]))
    malha = carregar_malha(dados["arquivo"], textura, dados.get("material"))
    obj = ObjetoCena(nome, malha, dados["posicao"], 0.0, dados["escala"])
    obj.lugar = dados.get("lugar", "chao")
    obj.material = dados.get("material")
    return obj


def criar_moveis_iniciais():
    return [
        criar_objeto("cama"),
        criar_objeto("rato"),
        criar_objeto("tunel"),
        criar_objeto("abajur"),
        criar_objeto("tapete"),
        criar_objeto("mesinha"),
    ]
