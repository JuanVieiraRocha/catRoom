from pathlib import Path
from loadObj import loadObj

# [ALTERAÇÃO - passo 3] As funções auxiliares de OpenGL deste arquivo foram removidas
# porque já existiam em malha.py com o mesmo papel:
#   abrindoVao / abrindoVbo          -> malha.criar_vao
#   shaderFacilitado / lendoArquivoGlsl -> malha.Shader
#   corDeFundo / limpaBuffer         -> glClearColor / glClear direto no loop
#   criarChao, criarTriangulo        -> o chão agora é o Quarto (quarto.py)
#   objetos()                        -> desenhava com OpenGL antigo (loadObj.draw)
# Ficou aqui só o catálogo de móveis. Ele será absorvido por cena.py (passo 4).

OBJ_DIR = Path(__file__).resolve().parent / "objects"

catBed = loadObj(obj_path=str(OBJ_DIR / "CatBed.obj"),
                 position=(1.5, 1.0, 1.5), scale=(0.5, 0.5, 0.5))
mouse = loadObj(obj_path=str(OBJ_DIR / "mouse.obj"), position=(
    1.5, 1.07, 1.5), scale=(0.16, 0.16, 0.16))
tunnel = loadObj(obj_path=str(OBJ_DIR / "tunnel.obj"), position=(
    0.9, 1.076, 0.9), scale=(1.8, 1.8, 1.8))
