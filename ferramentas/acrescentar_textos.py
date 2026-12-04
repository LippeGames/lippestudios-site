# Acrescenta (ou troca) textos nos 14 lang/*.json sem mexer no resto.
# Os lang/*.json são a fonte dos textos do site; gerar_idiomas.py ficou velho
# (rodar ele apaga textos mudados depois) e não deve ser usado.
#
# Uso: python -X utf8 ferramentas/acrescentar_textos.py
# Para um texto novo: pôr a chave em NOVOS com as 14 línguas e rodar.
# Para tirar uma chave que não é mais usada: pôr em REMOVER.
import io, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ["en", "pt", "es", "fr", "de", "ru", "tr", "id", "vi", "hi", "ar", "ja", "ko", "zh"]

NOVOS = {
    "wishlist": ["Add to wishlist", "Lista de desejos", "Añadir a deseados", "Ajouter à la liste de souhaits",
                 "Auf die Wunschliste", "В список желаемого", "İstek listesine ekle", "Tambah ke daftar keinginan",
                 "Thêm vào danh sách mong muốn", "विशलिस्ट में जोड़ें", "أضف إلى قائمة الأمنيات",
                 "ウィッシュリストに追加", "찜 목록에 추가", "添加至愿望单"],
    "aria_close": ["Close", "Fechar", "Cerrar", "Fermer", "Schließen", "Закрыть", "Kapat", "Tutup", "Đóng",
                   "बंद करें", "إغلاق", "閉じる", "닫기", "关闭"],
    "aria_prev": ["Previous video", "Vídeo anterior", "Vídeo anterior", "Vidéo précédente", "Vorheriges Video",
                  "Предыдущее видео", "Önceki video", "Video sebelumnya", "Video trước", "पिछला वीडियो",
                  "الفيديو السابق", "前の動画", "이전 동영상", "上一个视频"],
    "aria_next": ["Next video", "Próximo vídeo", "Siguiente vídeo", "Vidéo suivante", "Nächstes Video",
                  "Следующее видео", "Sonraki video", "Video berikutnya", "Video tiếp theo", "अगला वीडियो",
                  "الفيديو التالي", "次の動画", "다음 동영상", "下一个视频"],
    "aria_video": ["Video", "Vídeo", "Vídeo", "Vidéo", "Video", "Видео", "Video", "Video", "Video", "वीडियो",
                   "فيديو", "動画", "동영상", "视频"],
    "press_kit": ["Press kit", "Kit de imprensa", "Kit de prensa", "Kit presse", "Pressematerial", "Пресс-кит",
                  "Basın kiti", "Kit pers", "Bộ tài liệu báo chí", "प्रेस किट", "الملف الصحفي", "プレスキット",
                  "보도 자료", "媒体资料"],
    # Bonkatraz (03/12; texto da conversa Bonkatraz, tirado dos textos da Steam)
    "bonkatraz_text": [
        "A cartoon brawl where nobody gets eliminated by damage: bonk your rivals, carry them on your back and lock them in the cage. Eight ridiculous fighters, giant super attacks and maps that want everyone gone.",
        "Uma briga de desenho animado em que ninguém morre de dano: acerte o rival, carregue ele nas costas e tranque na gaiola. Oito lutadores ridículos, super golpes gigantes e mapas que querem acabar com todo mundo.",
        "Una pelea de dibujos animados donde nadie cae por daño: golpea a tus rivales, cárgalos a la espalda y enciérralos en la jaula. Ocho luchadores ridículos, superataques gigantes y mapas que quieren acabar con todos.",
        "Une bagarre de dessin animé où personne n'est éliminé par les dégâts : assommez vos rivaux, portez-les sur votre dos et enfermez-les dans la cage. Huit combattants ridicules, des super attaques géantes et des cartes qui veulent se débarrasser de tout le monde.",
        "Eine Cartoon-Prügelei, bei der niemand durch Schaden ausscheidet: Hau deine Gegner um, trag sie auf dem Rücken und sperr sie in den Käfig. Acht lächerliche Kämpfer, riesige Superangriffe und Karten, die alle loswerden wollen.",
        "Мультяшная драка, где никто не выбывает от урона: оглушайте соперников, тащите их на спине и запирайте в клетке. Восемь нелепых бойцов, гигантские суперудары и карты, которые хотят избавиться от всех.",
        "Kimsenin hasarla elenmediği çizgi film tadında bir kavga: rakiplerini sersemlet, sırtında taşı ve kafese kilitle. Sekiz gülünç dövüşçü, dev süper saldırılar ve herkesi yok etmek isteyen haritalar.",
        "Perkelahian ala kartun tanpa ada yang tersingkir karena damage: pukul lawanmu, gendong di punggung, lalu kurung di kandang. Delapan petarung konyol, serangan super raksasa, dan peta yang ingin menyingkirkan semua orang.",
        "Một trận ẩu đả hoạt hình nơi không ai bị loại vì sát thương: hạ gục đối thủ, vác họ trên lưng và nhốt vào lồng. Tám đấu sĩ lố bịch, đòn siêu cấp khổng lồ và những bản đồ muốn loại bỏ tất cả.",
        "एक कार्टून लड़ाई जिसमें कोई भी चोट से बाहर नहीं होता: विरोधियों को धुनें, उन्हें पीठ पर उठाएँ और पिंजरे में बंद करें। आठ बेतुके योद्धा, विशाल सुपर हमले और ऐसे नक्शे जो सबको बाहर करना चाहते हैं।",
        "شجار كرتوني لا يُقصى فيه أحد بالضرر: اضرب خصومك واحملهم على ظهرك واحبسهم في القفص. ثمانية مقاتلين مضحكين، وضربات خارقة عملاقة، وخرائط تريد التخلص من الجميع.",
        "ダメージでは誰も脱落しないカートゥーン乱闘。ライバルをぶっ飛ばし、背負って運び、檻に閉じ込めよう。ばかげた8人のファイター、巨大な必殺技、そして全員を消し去ろうとするマップ。",
        "아무도 대미지로 탈락하지 않는 만화 같은 난투: 라이벌을 때려 기절시키고, 등에 업어 옮긴 뒤 감옥에 가두세요. 우스꽝스러운 전사 8명, 거대한 필살기, 모두를 날려 버리려는 맵이 기다립니다.",
        "一场卡通乱斗，没有人会因伤害出局：把对手打晕，扛在背上，关进笼子。八位滑稽的斗士、巨型超级招式，以及想把所有人都清场的地图。"],
    "about_bonkatraz": [
        "a cartoon brawl where you lock your rivals in a cage.",
        "uma briga de desenho animado em que você tranca os rivais na gaiola.",
        "una pelea de dibujos animados donde encierras a tus rivales en una jaula.",
        "une bagarre de dessin animé où l'on enferme ses rivaux dans une cage.",
        "eine Cartoon-Prügelei, in der du deine Gegner in einen Käfig sperrst.",
        "мультяшная драка, в которой вы запираете соперников в клетке.",
        "rakiplerini kafese kilitlediğin çizgi film tadında bir kavga.",
        "perkelahian ala kartun tempat kamu mengurung lawan di kandang.",
        "trận ẩu đả hoạt hình nơi bạn nhốt đối thủ vào lồng.",
        "एक कार्टून लड़ाई, जिसमें आप विरोधियों को पिंजरे में बंद करते हैं।",
        "شجار كرتوني تحبس فيه خصومك في قفص.",
        "ライバルを檻に閉じ込めるカートゥーン乱闘。",
        "라이벌을 감옥에 가두는 만화 같은 난투.",
        "把对手关进笼子的卡通乱斗。"],
    # Página de imprensa (/press/)
    "press_intro": [
        "Everything you need to write about Lippe Studios and our games. You may use these logos, images and videos in articles and videos about our games.",
        "Tudo o que você precisa para escrever sobre a Lippe Studios e os nossos jogos. Você pode usar estes logos, imagens e vídeos em matérias e vídeos sobre os nossos jogos.",
        "Todo lo que necesitas para escribir sobre Lippe Studios y nuestros juegos. Puedes usar estos logotipos, imágenes y vídeos en artículos y vídeos sobre nuestros juegos.",
        "Tout ce qu'il faut pour parler de Lippe Studios et de nos jeux. Vous pouvez utiliser ces logos, images et vidéos dans des articles et des vidéos sur nos jeux.",
        "Alles, was du brauchst, um über Lippe Studios und unsere Spiele zu schreiben. Du darfst diese Logos, Bilder und Videos in Artikeln und Videos über unsere Spiele verwenden.",
        "Всё, что нужно, чтобы написать о Lippe Studios и наших играх. Вы можете использовать эти логотипы, изображения и видео в статьях и роликах о наших играх.",
        "Lippe Studios ve oyunlarımız hakkında yazmak için gereken her şey. Bu logoları, görselleri ve videoları oyunlarımızla ilgili yazı ve videolarda kullanabilirsiniz.",
        "Semua yang kamu perlukan untuk menulis tentang Lippe Studios dan game kami. Kamu boleh memakai logo, gambar, dan video ini di artikel dan video tentang game kami.",
        "Mọi thứ bạn cần để viết về Lippe Studios và các trò chơi của chúng tôi. Bạn có thể dùng các logo, hình ảnh và video này trong bài viết và video về trò chơi của chúng tôi.",
        "Lippe Studios और हमारे गेम्स के बारे में लिखने के लिए ज़रूरी सब कुछ। आप इन लोगो, तस्वीरों और वीडियो का उपयोग हमारे गेम्स के बारे में लेखों और वीडियो में कर सकते हैं।",
        "كل ما تحتاجه للكتابة عن Lippe Studios وألعابنا. يمكنك استخدام هذه الشعارات والصور والفيديوهات في المقالات والفيديوهات عن ألعابنا.",
        "Lippe Studios と私たちのゲームについて書くために必要なものはすべてここにあります。これらのロゴ、画像、動画は、私たちのゲームを紹介する記事や動画で自由にお使いいただけます。",
        "Lippe Studios와 저희 게임에 대해 쓰는 데 필요한 모든 것이 여기 있습니다. 이 로고, 이미지, 동영상은 저희 게임에 관한 기사와 영상에 사용하셔도 됩니다.",
        "介绍 Lippe Studios 和我们的游戏所需的一切。您可以在介绍我们游戏的文章和视频中使用这些标志、图片和视频。"],
    "press_facts": ["Studio facts", "Sobre o estúdio", "Datos del estudio", "Le studio en bref", "Studio-Fakten",
                    "О студии", "Stüdyo bilgileri", "Fakta studio", "Thông tin studio", "स्टूडियो की जानकारी",
                    "معلومات الاستوديو", "スタジオ情報", "스튜디오 정보", "工作室简介"],
    "press_studio": ["Studio", "Estúdio", "Estudio", "Studio", "Studio", "Студия", "Stüdyo", "Studio", "Studio",
                     "स्टूडियो", "الاستوديو", "スタジオ", "스튜디오", "工作室"],
    "press_founded": ["Founded", "Fundação", "Fundación", "Création", "Gegründet", "Основана", "Kuruluş", "Didirikan",
                      "Thành lập", "स्थापना", "التأسيس", "設立", "설립", "成立"],
    "press_founded_val": ["November 2026", "Novembro de 2026", "Noviembre de 2026", "Novembre 2026", "November 2026",
                          "Ноябрь 2026", "Kasım 2026", "November 2026", "Tháng 11 năm 2026", "नवंबर 2026",
                          "نوفمبر 2026", "2026年11月", "2026년 11월", "2026年11月"],
    "press_based": ["Based in", "Sede", "Sede", "Siège", "Sitz", "Город", "Merkez", "Berbasis di", "Trụ sở",
                    "मुख्यालय", "المقر", "所在地", "소재지", "所在地"],
    "press_contact": ["Press contact", "Contato para imprensa", "Contacto de prensa", "Contact presse", "Pressekontakt",
                      "Контакт для прессы", "Basın iletişimi", "Kontak pers", "Liên hệ báo chí", "प्रेस संपर्क",
                      "التواصل الصحفي", "プレス窓口", "언론 문의", "媒体联系"],
    "press_website": ["Website", "Site", "Sitio web", "Site web", "Website", "Сайт", "Web sitesi", "Situs web",
                      "Trang web", "वेबसाइट", "الموقع", "ウェブサイト", "웹사이트", "网站"],
    "press_social": ["Social media", "Redes sociais", "Redes sociales", "Réseaux sociaux", "Soziale Medien",
                     "Соцсети", "Sosyal medya", "Media sosial", "Mạng xã hội", "सोशल मीडिया",
                     "وسائل التواصل", "SNS", "소셜 미디어", "社交媒体"],
    "press_logos": ["Logos", "Logos", "Logotipos", "Logos", "Logos", "Логотипы", "Logolar", "Logo", "Logo",
                    "लोगो", "الشعارات", "ロゴ", "로고", "标志"],
    "press_logo_dark": ["Full logo, for light backgrounds", "Logo completo, para fundo claro",
                        "Logotipo completo, para fondos claros", "Logo complet, pour fonds clairs",
                        "Volles Logo, für helle Hintergründe", "Полный логотип, для светлого фона",
                        "Tam logo, açık arka planlar için", "Logo lengkap, untuk latar terang",
                        "Logo đầy đủ, cho nền sáng", "पूरा लोगो, हल्की पृष्ठभूमि के लिए",
                        "الشعار الكامل، للخلفيات الفاتحة", "フルロゴ(明るい背景用)", "전체 로고, 밝은 배경용",
                        "完整标志，用于浅色背景"],
    "press_logo_light": ["Full logo, for dark backgrounds", "Logo completo, para fundo escuro",
                         "Logotipo completo, para fondos oscuros", "Logo complet, pour fonds sombres",
                         "Volles Logo, für dunkle Hintergründe", "Полный логотип, для тёмного фона",
                         "Tam logo, koyu arka planlar için", "Logo lengkap, untuk latar gelap",
                         "Logo đầy đủ, cho nền tối", "पूरा लोगो, गहरी पृष्ठभूमि के लिए",
                         "الشعار الكامل، للخلفيات الداكنة", "フルロゴ(暗い背景用)", "전체 로고, 어두운 배경용",
                         "完整标志，用于深色背景"],
    "press_logo_mark": ["Symbol only", "Só o símbolo", "Solo el símbolo", "Symbole seul", "Nur das Symbol",
                        "Только знак", "Yalnızca sembol", "Simbol saja", "Chỉ biểu tượng", "केवल प्रतीक",
                        "الرمز فقط", "シンボルのみ", "심볼만", "仅图形标志"],
    "press_download": ["Download PNG", "Baixar PNG", "Descargar PNG", "Télécharger le PNG", "PNG herunterladen",
                       "Скачать PNG", "PNG indir", "Unduh PNG", "Tải PNG", "PNG डाउनलोड करें", "تنزيل PNG",
                       "PNGをダウンロード", "PNG 다운로드", "下载 PNG"],
    "press_games": ["Games", "Jogos", "Juegos", "Jeux", "Spiele", "Игры", "Oyunlar", "Game", "Trò chơi", "गेम्स",
                    "الألعاب", "ゲーム", "게임", "游戏"],
    "press_screens": ["Screenshots (click to open full size)", "Capturas de tela (clique para abrir no tamanho original)",
                      "Capturas de pantalla (haz clic para verlas a tamaño completo)",
                      "Captures d'écran (cliquez pour les ouvrir en taille réelle)",
                      "Screenshots (anklicken für volle Größe)", "Скриншоты (нажмите, чтобы открыть в полном размере)",
                      "Ekran görüntüleri (tam boyut için tıklayın)", "Tangkapan layar (klik untuk ukuran penuh)",
                      "Ảnh chụp màn hình (bấm để mở kích thước đầy đủ)", "स्क्रीनशॉट (पूरे आकार में खोलने के लिए क्लिक करें)",
                      "لقطات الشاشة (انقر لفتحها بالحجم الكامل)", "スクリーンショット(クリックで原寸表示)",
                      "스크린샷 (클릭하면 원본 크기로 열림)", "截图(点击查看原图)"],
    "press_keyart": ["Key art", "Arte principal", "Arte principal", "Illustration principale", "Key Art",
                     "Ключевой арт", "Ana görsel", "Key art", "Ảnh bìa", "मुख्य आर्ट", "الصورة الرئيسية",
                     "キーアート", "키 아트", "主视觉图"],
    "press_back": ["Back to the website", "Voltar ao site", "Volver al sitio", "Retour au site", "Zurück zur Website",
                   "Вернуться на сайт", "Siteye dön", "Kembali ke situs", "Quay lại trang web", "वेबसाइट पर वापस जाएँ",
                   "العودة إلى الموقع", "サイトに戻る", "사이트로 돌아가기", "返回网站"],
}

# Selo igual ao de outro jogo (mesmo texto nas 14 línguas)
COPIAR = {"bonkatraz_tag": "sordim_tag"}

REMOVER =["about_p2"]  # texto dos nomes em hebraico: saiu do site em 27/11

for i, code in enumerate(LANGS):
    p = os.path.join(ROOT, "lang", code + ".json")
    d = json.load(io.open(p, encoding="utf-8"))
    for k, vals in NOVOS.items():
        assert len(vals) == len(LANGS), k
        d[k] = vals[i]
    for k, origem in COPIAR.items():
        d[k] = d[origem]
    for k in REMOVER:
        d.pop(k, None)
    io.open(p, "w", encoding="utf-8", newline="\n").write(json.dumps(d, ensure_ascii=False, indent=1))
    print(code, len(d), "chaves")
