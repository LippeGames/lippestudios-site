# Monta press/lippe_studios_press_kit.zip (botão "Baixar tudo" do kit de imprensa):
# logos, a arte de capa de cada jogo próprio e as capturas grandes.
# Rodar de novo sempre que mudar uma arte ou captura:  python -X utf8 ferramentas/montar_zip_imprensa.py
import os, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOGOS = ["milim", "sarrafo", "sordim", "crav", "bonkatraz", "jellumble", "domiboom", "sunhalt", "gulpaburp"]
saida = os.path.join(ROOT, "press", "lippe_studios_press_kit.zip")

with zipfile.ZipFile(saida, "w", zipfile.ZIP_STORED) as z:  # JPG/PNG já são comprimidos
    for f in ["lippe_studios_logo.png", "lippe_studios_logo_light.png", "lippe_studios_symbol.png"]:
        z.write(os.path.join(ROOT, "press", "img", f), "logos/" + f)
    for j in JOGOS:
        z.write(os.path.join(ROOT, "img", j + ".jpg"), j + "/" + j + "_key_art.jpg")
        for n in range(1, 10):
            f = os.path.join(ROOT, "press", "img", "%s_%d.jpg" % (j, n))
            if os.path.exists(f):
                z.write(f, "%s/%s_screenshot_%d.jpg" % (j, j, n))
print(saida, os.path.getsize(saida) // 1024, "KB")
