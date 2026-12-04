# Prepara as imagens da página de imprensa (press/).
# Uso: python -X utf8 ferramentas/montar_imprensa.py
#
# Fotos: cada ArteParaAprovacao/imprensa/<jogo>_<n>.png vira
#   press/img/<jogo>_<n>.jpg    (tamanho para baixar, lado maior até 1920 px)
#   press/img/<jogo>_<n>_p.jpg  (miniatura que aparece na página)
# Logos: copia os logos aprovados (já em uso no site) para press/img/, sem a sobra transparente.
# Foto nova de um jogo: pôr o PNG em ArteParaAprovacao/imprensa/ e rodar de novo.
import glob, os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "ArteParaAprovacao", "imprensa")
OUT = os.path.join(ROOT, "press", "img")
LOGOS = os.path.join(ROOT, "ArteParaAprovacao", "ja_no_jogo")
os.makedirs(OUT, exist_ok=True)


def caber(im, w, h):
    im = im.copy()
    im.thumbnail((w, h), Image.LANCZOS)
    return im


for f in sorted(glob.glob(os.path.join(SRC, "*.png"))):
    nome = os.path.splitext(os.path.basename(f))[0]
    im = Image.open(f).convert("RGB")
    caber(im, 1920, 1920).save(os.path.join(OUT, nome + ".jpg"), quality=88, optimize=True, progressive=True)
    caber(im, 640, 360).save(os.path.join(OUT, nome + "_p.jpg"), quality=82, optimize=True, progressive=True)
    print("foto", nome, im.size)

for origem, destino, lado in [
    ("logo_lippe_completo_claude_r4.png", "lippe_studios_logo.png", None),
    ("logo_lippe_completo_claro_claude_r4.png", "lippe_studios_logo_light.png", None),
    ("logo_lippe_marca_claude_r3.png", "lippe_studios_symbol.png", 1024),
]:
    im = Image.open(os.path.join(LOGOS, origem)).convert("RGBA")
    caixa = im.getbbox()
    pad = 24
    im = im.crop((max(0, caixa[0] - pad), max(0, caixa[1] - pad),
                  min(im.width, caixa[2] + pad), min(im.height, caixa[3] + pad)))
    if lado:
        im = caber(im, lado, lado)
    im.save(os.path.join(OUT, destino), optimize=True)
    print("logo", destino, im.size, os.path.getsize(os.path.join(OUT, destino)) // 1024, "KB")
