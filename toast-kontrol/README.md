# toast-kontrol
Toast Truck senaryo kontrolü (kelime sayımı, collocation, CEFR seviyesi, cümle istatistikleri).
Claude her sohbette bu klasörü çeker ve `kontrol.py`'yi kendisi çalıştırır.
cefr.csv: CEFR-J Wordlist 1.5 + Octanove C1/C2 (CC BY-SA 4.0), github.com/openlanguageprofiles/olp-en-cefrj

## Kullanım (Claude için: dosyanın tamamını okuma, parça çek)
Kökteki `parca.sh` klon istemez, sadece gereken parçayı getirir:
- `bash parca.sh kelime 5 120 140` → k5 CSV'nin 120–140. kelimeleri
- `bash parca.sh ara 5 boost` → kelimeyi ara
- `bash parca.sh fonk kod/s1/ep.py tts` → tek fonksiyon; `satir`, `bul`, `liste` da var
- `bash parca.sh kontrol senaryo.txt --kur 5 --hedef boost,treat --en` → kontrol.py'yi CSV'lerle çalıştırır

`kontrol.py` artık `wordlist/k<kur>_tum.csv` okur. `csv2words.py --kur 3 --label "INTERMEDIATE WORDLIST"` CSV'den `words_3kur.py` üretir (var olanın üzerine yazmaz).
Render kodu: `kod/` (s1/, lp/ + KOPYA dosyaları; bkz. kod/KOPYA-OKU-BENI.md).
