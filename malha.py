import ctypes

import glm
import numpy as np
from OpenGL.GL import *
from PIL import Image
import os

# [ALTERAÇÃO - passo 3] Cache de texturas: a mesma imagem só é enviada à GPU uma vez.
# Antes, visaoIsometrica.py chamava MalhaOBJ.carregarTextura() a cada frame,
# criando uma textura nova por quadro (vazamento de memória de GPU).
_texturas_carregadas = {}


def carregar_textura(caminho):
    caminho = os.path.abspath(caminho)
    if caminho in _texturas_carregadas:
        return _texturas_carregadas[caminho]

    imagem = Image.open(caminho).convert("RGB")
    imagem = imagem.transpose(Image.Transpose.FLIP_TOP_BOTTOM)

    largura, altura = imagem.size
    dados = imagem.tobytes()

    textura = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, textura)

    glTexImage2D(
        GL_TEXTURE_2D,
        0,
        GL_RGB,
        largura,
        altura,
        0,
        GL_RGB,
        GL_UNSIGNED_BYTE,
        dados
    )

    glGenerateMipmap(GL_TEXTURE_2D)

    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)

    glTexParameteri(
        GL_TEXTURE_2D,
        GL_TEXTURE_MIN_FILTER,
        GL_LINEAR_MIPMAP_LINEAR
    )

    glTexParameteri(
        GL_TEXTURE_2D,
        GL_TEXTURE_MAG_FILTER,
        GL_LINEAR
    )

    glBindTexture(GL_TEXTURE_2D, 0)

    _texturas_carregadas[caminho] = textura
    return textura


# [ALTERAÇÃO - passo 3] criar_vao() reúne o código que estava repetido em
# criandoObjetos.abrindoVao/abrindoVbo, Cubo.__init__ e nas duas versões de
# MalhaOBJ.__init__. A lógica é a mesma: um VBO intercalado com
# posição (3 floats), normal (3 floats) e UV (2 floats) por vértice.
def criar_vao(dados):
    dados = np.ascontiguousarray(dados, dtype=np.float32)

    vao = glGenVertexArrays(1)
    vbo = glGenBuffers(1)
    glBindVertexArray(vao)
    glBindBuffer(GL_ARRAY_BUFFER, vbo)
    glBufferData(GL_ARRAY_BUFFER, dados.nbytes, dados, GL_STATIC_DRAW)

    passo = 8 * 4
    for local, tamanho, deslocamento in (
        (0, 3, 0),   # posição
        (1, 3, 12),  # normal
        (2, 2, 24),  # UV
    ):
        glVertexAttribPointer(
            local, tamanho, GL_FLOAT, GL_FALSE,
            passo, ctypes.c_void_p(deslocamento)
        )
        glEnableVertexAttribArray(local)

    glBindVertexArray(0)
    return vao

VERT = """
#version 330 core
layout(location = 0) in vec3 aPos;
layout(location = 1) in vec3 aNormal;
layout(location = 2) in vec2 aUV;
uniform mat4 uModel, uView, uProj;
out vec3 vPos;
out vec3 vNormal;
out vec2 vUV;
void main() {
    vec4 mundo = uModel * vec4(aPos, 1.0);
    vPos = mundo.xyz;
    vNormal = mat3(transpose(inverse(uModel))) * aNormal;
    vUV = aUV;
    gl_Position = uProj * uView * mundo;
}
"""

FRAG = """
#version 330 core
#define MAX_LUZES 4
#define DIRECIONAL 0
#define PONTUAL 1
struct Luz {
            int tipo;
            vec3 posicao; 
            vec3 cor;
            vec3 direcao;
            float constante;
            float linear;
            float quadratica;
            };
struct Material { vec3 cor; float especular; float brilho; };

in vec3 vPos;
in vec3 vNormal;
in vec2 vUV;
uniform Luz uLuzes[MAX_LUZES];
uniform int uNumLuzes;
uniform vec3 uLuzAmbiente;
uniform Material uMaterial;
uniform vec3 uViewPos;
uniform bool uUsarTextura;
uniform sampler2D uTextura;

uniform float uAlturaCorte;
uniform bool uDestaque;
uniform vec3 uCorDestaque;
uniform float uAlfa;
uniform bool uEmissivo;
out vec4 FragColor;

vec3 calcular_luz(Luz luz, vec3 n, vec3 v, vec3 base) {
    vec3 l;
    float atenuacao = 1.0;
    if (luz.tipo == DIRECIONAL) {
        l = normalize(-luz.direcao);
    } else {
        vec3 paraLuz = luz.posicao - vPos;
        float d = length(paraLuz);
        l = paraLuz / d;
        atenuacao = 1.0 / (luz.constante + luz.linear * d + luz.quadratica * d * d);
    }
    vec3 r = reflect(-l, n);
    vec3 difusa = max(dot(n, l), 0.0) * luz.cor * base;
    vec3 espec  = uMaterial.especular * pow(max(dot(v, r), 0.0), uMaterial.brilho) * luz.cor;
    return (difusa + espec) * atenuacao;
}
void main() {
    if (vPos.y > uAlturaCorte){
        discard;
    }

    vec3 base = uMaterial.cor;

    if (uUsarTextura) {
        vec3 textura = texture(uTextura, vUV).rgb;
        base = textura * uMaterial.cor;
    }

    if (uEmissivo) {
        FragColor = vec4(base, 1.0);
        return;
    }

    vec3 n = normalize(vNormal);
    vec3 v = normalize(uViewPos - vPos);
    vec3 cor = uLuzAmbiente * base;

    for (int i = 0; i < uNumLuzes; i++){
        cor += calcular_luz(uLuzes[i], n, v, base);
    }
    if (uDestaque) cor = mix(cor, uCorDestaque, 0.5);
    FragColor = vec4(cor, uAlfa);
}
"""




class Shader:
    def __init__(self, vert=VERT, frag=FRAG):
        self.id = glCreateProgram()
        glAttachShader(self.id, self._compilar(vert, GL_VERTEX_SHADER))
        glAttachShader(self.id, self._compilar(frag, GL_FRAGMENT_SHADER))
        glLinkProgram(self.id)
        if not glGetProgramiv(self.id, GL_LINK_STATUS):
            raise RuntimeError(glGetProgramInfoLog(self.id).decode())
        self._locs = {}

    @staticmethod
    def _compilar(src, tipo):
        s = glCreateShader(tipo)
        glShaderSource(s, src)
        glCompileShader(s)
        if not glGetShaderiv(s, GL_COMPILE_STATUS):
            raise RuntimeError(glGetShaderInfoLog(s).decode())
        return s

    def int(self, nome, i):
        glUniform1i(self._loc(nome), i)

    def usar(self):
        glUseProgram(self.id)

    def _loc(self, nome):
        if nome not in self._locs:
            self._locs[nome] = glGetUniformLocation(self.id, nome)
        return self._locs[nome]

    def mat4(self, nome, m):
        glUniformMatrix4fv(self._loc(nome), 1, GL_FALSE, glm.value_ptr(m))

    def vec3(self, nome, v):
        glUniform3f(self._loc(nome), *v)

    def float(self, nome, x):
        glUniform1f(self._loc(nome), x)

    def bool(self, nome, b):
        glUniform1i(self._loc(nome), int(b))

    def sampler2D(self, nome, unidade):
        glUniform1i(self._loc(nome), unidade)

    def material(self, cor, especular=0.1, brilho=8.0):
        self.vec3("uMaterial.cor", cor)
        self.float("uMaterial.especular", especular)
        self.float("uMaterial.brilho", brilho)


class Cubo:
    
    def __init__(self):
        faces = [  # normal, eixo u, eixo v  (u x v = normal)
            ((0, 0, 1), (1, 0, 0), (0, 1, 0)), ((0, 0, -1), (-1, 0, 0), (0, 1, 0)),
            ((1, 0, 0), (0, 0, -1), (0, 1, 0)), ((-1, 0, 0), (0, 0, 1), (0, 1, 0)),
            ((0, 1, 0), (1, 0, 0), (0, 0, -1)), ((0, -1, 0), (1, 0, 0), (0, 0, 1)),
        ]
        uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
        dados = []
        for n, u, v in faces:
            n, u, v = map(np.array, (n, u, v))
            c = n * 0.5
            cantos = [c - u / 2 - v / 2, c + u / 2 - v / 2, c + u / 2 + v / 2, c - u / 2 + v / 2]
            for i in (0, 1, 2, 0, 2, 3):
                dados += [*cantos[i], *n, *uvs[i]]
        verts = np.array(dados, dtype=np.float32)
        self.n = len(verts) // 8
        self.vao = criar_vao(verts)

    def desenhar(self, shader, modelo):
        shader.mat4("uModel", modelo)
        glBindVertexArray(self.vao)
        glDrawArrays(GL_TRIANGLES, 0, self.n)


class MalhaOBJ:
    # [ALTERAÇÃO - passo 3] Ficou a versão da master (lê as cores de cada material do
    # MTL e calcula normais quando faltam). Da versão da branch lights veio a ideia da
    # textura, agora como parâmetro opcional: textura = id devolvido por carregar_textura().
    def __init__(self, cena, textura=None, especular=0.1, brilho=8.0):
        self.partes = []
        self.textura = textura
        self.especular = especular
        self.brilho = brilho

        todas_posicoes = []
        for mesh in cena.meshes.values():
            for material in mesh.materials:
                dados = np.asarray(material.vertices, dtype=np.float32)
                if dados.size == 0:
                    continue

                campos = {}
                deslocamento = 0
                for campo in material.vertex_format.split("_"):
                    tipo = campo[0]
                    quantidade = int(campo[1:-1])
                    campos[tipo] = (deslocamento, quantidade)
                    deslocamento += quantidade

                if deslocamento == 0 or dados.size % deslocamento != 0:
                    raise ValueError(
                        f"Formato de vértices inválido: {material.vertex_format}"
                    )

                dados = dados.reshape(-1, deslocamento)
                if "V" not in campos or campos["V"][1] != 3:
                    raise ValueError(
                        f"Esperava posições V3F; recebi {material.vertex_format}"
                    )

                inicio, tamanho = campos["V"]
                posicoes = dados[:, inicio:inicio + tamanho]

                if "N" in campos and campos["N"][1] == 3:
                    inicio, tamanho = campos["N"]
                    normais = dados[:, inicio:inicio + tamanho]
                else:
                    if len(posicoes) % 3 != 0:
                        raise ValueError(
                            "A malha sem normais não contém triângulos completos"
                        )

                    triangulos = posicoes.reshape(-1, 3, 3)
                    normais_face = np.cross(
                        triangulos[:, 1] - triangulos[:, 0],
                        triangulos[:, 2] - triangulos[:, 0],
                    )
                    comprimentos = np.linalg.norm(
                        normais_face, axis=1, keepdims=True
                    )
                    normais_face = np.divide(
                        normais_face,
                        comprimentos,
                        out=np.zeros_like(normais_face),
                        where=comprimentos != 0,
                    )
                    normais = np.repeat(normais_face, 3, axis=0)

                if "T" in campos and campos["T"][1] >= 2:
                    inicio, _ = campos["T"]
                    uv = dados[:, inicio:inicio + 2]
                else:
                    uv = np.zeros((len(posicoes), 2), dtype=np.float32)

                vertices = np.concatenate(
                    (posicoes, normais, uv), axis=1
                ).astype(np.float32, copy=False)
                cor = np.asarray(material.diffuse, dtype=np.float32)[:3]
                if cor.shape != (3,):
                    raise ValueError(
                        f"Cor difusa inválida no material {material.name}: {cor}"
                    )

                vao = criar_vao(vertices)
                self.partes.append((vao, len(vertices), tuple(cor)))
                posicoes = dados[:, inicio:inicio + tamanho]
                todas_posicoes.append(posicoes)
        pts = np.concatenate(todas_posicoes)
        self.minimo = glm.vec3(*pts.min(axis = 0))
        self.maximo = glm.vec3(*pts.max(axis = 0))
    def desenhar(self, shader, modelo):
        shader.mat4("uModel", modelo)
        # [ALTERAÇÃO - passo 3] glActiveTexture + glBindTexture no lugar de
        # glBindTextureUnit, que é do OpenGL 4.5 (a janela pede contexto 3.3).
        if self.textura is not None:
            glActiveTexture(GL_TEXTURE0)
            glBindTexture(GL_TEXTURE_2D, self.textura)
            shader.sampler2D("uTextura", 0)
        shader.bool("uUsarTextura", self.textura is not None)

        for vao, quantidade, cor in self.partes:
            shader.material(cor, self.especular, self.brilho)
            glBindVertexArray(vao)
            glDrawArrays(GL_TRIANGLES, 0, quantidade)
        glBindVertexArray(0)
        shader.bool("uUsarTextura", False)
