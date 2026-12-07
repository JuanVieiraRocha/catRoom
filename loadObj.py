import pywavefront


# [ALTERAÇÃO - passos 1 e 3] Havia três leitores de OBJ: esta classe com pywavefront
# (master), esta classe com um parser manual (lights) e a função load_obj (lights),
# que repetia o mesmo parser. Ficou só a leitura com pywavefront, que é o que
# malha.MalhaOBJ usa (ela lê as cores do MTL de cada material).
#
# O método draw() foi removido: ele desenhava com glPushMatrix/glTranslatef/glBegin
# (pipeline fixo), e o enunciado pede somente OpenGL moderno. O desenho agora é
# sempre MalhaOBJ(objeto.obj).desenhar(shader, matriz_modelo).
#
# A classe continua guardando posição, escala e rotação de cada móvel até que
# a classe ObjetoCena (cena.py, passo 4) seja implementada e a substitua.
class loadObj:
    def __init__(self, obj_path, scale=(1, 1, 1), position=(0, 0, 0), rotation=(0, 0, 0)):
        self.obj_path = obj_path
        self.scale = scale
        self.position = position
        self.rotation = rotation

        self.obj = pywavefront.Wavefront(self.obj_path, collect_faces=True)
