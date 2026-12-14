# Siteye yeni içerik ekleme (Claude için)

Site: https://ozanbeydilli403-debug.github.io/kopya-media/ (GitHub Pages, main /docs)

Her yeni bölüm ya da kısa film Instagram'a planlanırken (video repoya Zapier için yüklendiği aynı adımda):
1. 540p küçük kopya: `ffmpeg -i <video> -vf scale=540:-2 -c:v libx264 -crf 28 -preset veryfast -c:a aac -b:a 96k -movflags +faststart docs/video/<id>.mp4`
2. Kapak: `docs/img/cat/<id>.jpg` (film) ya da `docs/img/bolum/<id>.jpg` (bölüm), 540 px genişlik.
3. `docs/icerik.json` içine satır ekle:
   - Bölüm: {"id","dizi","kur","sezon","bolum","ad","kelime":[ilk,son],"video","kapak","instagram","yayin"}
   - "instagram": reel paylaşıldıktan sonra reel linki (https://www.instagram.com/reel/KOD/). Filmlerde de aynı alan olur, varsa filmin altında "Instagram'da aç" çıkar. Bilinmiyorsa profil linki kalır.
   - Film:  {"id","kur","baslik","kelimeler":[[en,tr],...],"quiz","video","kapak","yayin"}
   - "yayin" = Instagram paylaşım saati (UTC, ISO). Saat gelince sitede kendiliğinden görünür, önceden gizli.
4. Commit + push. Kelime listesi değişirse: `python3 kod/site/build_data.py`.
Sınav tarihleri (geri sayım) da icerik.json → "sinavlar".
Sayfa kodu: docs/index.html + 5 kur sayfası (elementary.html … pre-faculty.html) ve sitemap.xml, hepsi `python3 kod/site/birlestir.py` ile kod/site/ parçalarından üretilir; elle düzenleme.
