#!/usr/bin/env bash
# parca.sh — repodan dosyanın tamamını okumadan sadece gereken parçayı çek.
# Klon gerekmez; raw.githubusercontent.com'dan çeker, ~/.cache/kopya-media'da 10 dk saklar.
#
#   bash parca.sh liste [klasör]          repodaki dosyalar (videolar hariç), boyutlarıyla
#   bash parca.sh kelime <kur> <bas> [son] wordlist CSV'den numara aralığı (başlık dahil)
#   bash parca.sh ara <kur> <kelime>       CSV'de kelimeyi ara (büyük/küçük harf fark etmez)
#   bash parca.sh satir <dosya> <bas> <son> dosyadan satır aralığı (numaralı)
#   bash parca.sh bul <dosya> <desen>      desenin geçtiği satırlar (numaralı, grep -n)
#   bash parca.sh fonk <dosya.py> <ad>     Python'da tek def/class (Sınıf.metot da olur)
#   bash parca.sh cek <dosya>              dosyayı önbelleğe indir, yolunu yaz (python ile çalıştırmak için)
#   bash parca.sh kontrol <senaryo.txt> --kur X --hedef ... (kontrol.py + CSV'leri çekip çalıştırır)
set -euo pipefail
REPO="ozanbeydilli403-debug/kopya-media"; BR="main"
RAW="https://raw.githubusercontent.com/$REPO/$BR"
C="${PARCA_CACHE:-$HOME/.cache/kopya-media}"
CA=(); [ -f "$HOME/.ccr/ca-bundle.crt" ] && CA=(--cacert "$HOME/.ccr/ca-bundle.crt")

cek() {  # $1 = repo içi yol -> önbellek yolu
  local f="$C/$1"; mkdir -p "$(dirname "$f")"
  if [ ! -s "$f" ] || [ -n "$(find "$f" -mmin +10 2>/dev/null)" ]; then
    curl -fsSL --retry 4 --retry-connrefused "${CA[@]}" "$RAW/$1" -o "$f.tmp" || { rm -f "$f.tmp"; echo "Çekilemedi: $1" >&2; return 1; }
    mv "$f.tmp" "$f"
  fi
  echo "$f"
}
agac() {  # "boyut yol" satırları, videolar hariç (blobsuz git klonu: sadece dosya ağacı iner, hızlı)
  local g="$C/.agac"
  if [ ! -d "$g/.git" ]; then
    rm -rf "$g"; git clone -q --depth 1 --filter=blob:none --no-checkout "https://github.com/$REPO" "$g" >&2
  elif [ -n "$(find "$g/.git/FETCH_HEAD" "$g/.git/HEAD" -maxdepth 0 -mmin +10 2>/dev/null | head -1)" ]; then
    git -C "$g" fetch -q --depth 1 --filter=blob:none origin "$BR" >&2 && git -C "$g" update-ref HEAD FETCH_HEAD
  fi
  git -C "$g" ls-tree -r --long HEAD | awk '$5 !~ /\.mp4$/ {print $4, $5}'
}
csvyol() { echo "toast-kontrol/wordlist/k$1_tum.csv"; }

cmd="${1:-}"; shift || true
case "$cmd" in
  liste)
    agac | awk -v p="${1:-}" 'index($2, p)==1 {printf "%8s  %s\n", $1, $2}';;
  kelime)
    f=$(cek "$(csvyol "$1")") || exit 1; s="${3:-$2}"
    awk -F';' -v a="$2" -v b="$s" 'FNR==1 || ($1~/^[0-9]+$/ && $1>=a && $1<=b)' "$f";;
  ara)
    f=$(cek "$(csvyol "$1")") || exit 1; awk -F';' -v w="$(echo "$2" | tr 'A-Z' 'a-z')" 'FNR==1 || index(tolower($2), w)' "$f";;
  satir)
    f=$(cek "$1") || exit 1; awk -v a="$2" -v b="$3" 'NR>=a && NR<=b {printf "%5d  %s\n", NR, $0}' "$f";;
  bul)
    f=$(cek "$1") || exit 1; grep -n -E -- "$2" "$f" || echo "(bulunamadı)";;
  fonk)
    f=$(cek "$1") || exit 1; python3 -I - "$f" "$2" <<'PY'
import ast, sys
src = open(sys.argv[1], encoding="utf-8").read(); lines = src.splitlines(); hedef = sys.argv[2].split(".")
def ara(govde, yol):
    for n in govde:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.name == yol[0]:
            return n if len(yol) == 1 else ara(n.body, yol[1:])
n = ara(ast.parse(src).body, hedef) or next((x for x in ast.walk(ast.parse(src))
     if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and x.name == hedef[-1]), None)
if not n: sys.exit(f"bulunamadı: {sys.argv[2]}")
bas = min([d.lineno for d in n.decorator_list] + [n.lineno])
for i in range(bas, n.end_lineno + 1): print(f"{i:5d}  {lines[i-1]}")
PY
    ;;
  cek) cek "$1";;
  kontrol)
    k=$(cek toast-kontrol/kontrol.py); cek toast-kontrol/cefr.csv >/dev/null
    for n in 1 2 3 4 5; do cek "$(csvyol $n)" >/dev/null 2>&1 || true; done   # olmayan kur sessizce atlanır
    python3 -I "$k" "$@";;
  *) sed -n '2,13p' "$0"; exit 1;;
esac
