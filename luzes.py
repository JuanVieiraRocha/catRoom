import glm
DIRECIONAL, PONTUAL = 0, 1

class Luz:
    def __init__(self, tipo, cor, posicao=(0,0,0), direcao=(0,-1,0), constante=1.0, linear=0.0, quadratica=0.0):
        self.tipo = tipo
        self.cor = glm.vec3(cor)
        self.posicao = glm.vec3(posicao)
        self.direcao = glm.vec3(direcao)
        self.constante, self.linear, self.quadratica = constante, linear, quadratica
        self.ligada = True

    def enviar(self, shader, i):
        prefixo = f"uLuzes[{i}]."
        cor = self.cor if self.ligada else glm.vec3(0)
        shader.int(prefixo + "tipo", self.tipo)
        shader.vec3(prefixo + "posicao", self.posicao)
        shader.vec3(prefixo + "direcao", self.direcao)
        shader.vec3(prefixo + "cor", cor)
        shader.float(prefixo + "constante", self.constante)
        shader.float(prefixo + "linear" , self.linear)
        shader.float(prefixo + "quadratica", self.quadratica)

    def alternar(self):
        self.ligada = not self.ligada
    