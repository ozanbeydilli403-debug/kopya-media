#!/usr/bin/env python3
"""k<kur>_tum.csv -> words_<kur>kur.py (ep.py/run.py'nin okuduğu kelime modülü).

Kullanım:
  python csv2words.py --kur 3 --label "INTERMEDIATE WORDLIST" [--csv YOL] [--out YOL] [--force]

- Çıktı biçimi words_5kur.py ile aynı: W = {no: (kelime, türkçe, collocation, collocation türkçe)}
  + LABEL, TOTAL, SETS (hafta sütunundan) + M = {no: "diğer anlamlar"} (tekrar kartı için).
- Tekrar kartı metni: kart(no) -> "longevity (uzun ömür · kalıcılık)".
- Var olan dosyanın üzerine yazmaz (5. kurdaki words_5kur.py korunur); yazmak için --force.
- Türkçesi doldurulmamış satırları (kelime = türkçe, "X usage") sayar ve uyarır.
"""
import argparse, csv, os, re, sys

ap = argparse.ArgumentParser()
ap.add_argument("--kur", type=int, required=True)
ap.add_argument("--label", required=True)
ap.add_argument("--csv")
ap.add_argument("--out")
ap.add_argument("--force", action="store_true")
a = ap.parse_args()

here = os.path.dirname(os.path.abspath(__file__))
src = a.csv or os.path.join(here, "wordlist", f"k{a.kur}_tum.csv")
out = a.out or f"words_{a.kur}kur.py"
if os.path.exists(out) and not a.force:
    sys.exit(f"DUR: {out} zaten var, üzerine yazmıyorum (--force ile yazılır).")

W, M, sets, bos, bozuk = {}, {}, {}, [], []
for cells in csv.reader(open(src, encoding="utf-8-sig"), delimiter=";"):
    if not cells or not cells[0].strip().isdigit():
        continue
    if len(cells) < 9:
        bozuk.append(cells[0]); cells += [""] * (9 - len(cells))
    no = int(cells[0]); word, tr, col, ctr, other, week = (cells[i].strip() for i in (1, 3, 4, 5, 7, 8))
    if not tr or tr.lower() == word.lower() or col.lower().endswith(" usage"):
        bos.append(no)
    # tekrar kartı tek collocation gösterir: ilkini al (diğerleri CSV'de kalır, kontrol.py hepsini okur)
    W[no] = (word if word.isupper() else word.lower(), tr, col.split("|")[0].strip(), ctr.split("|")[0].strip())
    if other:
        M[no] = other
    m = re.match(r"(Set\s*(\d+)|PFC)", week, re.I)
    if m:
        key = int(m.group(2)) if m.group(2) else "PFC"
        lo, hi = sets.get(key, (no, no)); sets[key] = (min(lo, no), max(hi, no))

nums = sorted(W)
eksik = sorted(set(range(1, nums[-1] + 1)) - set(nums)) if nums else []
with open(out, "w", encoding="utf-8") as f:
    f.write(f"# {a.kur}. KUR — id: (word, Türkçe, collocation, collocation Türkçe)\n")
    f.write(f"# Kaynak: {os.path.basename(src)} (csv2words.py ile üretildi)\n")
    f.write(f"# Kullanım: WORDS={os.path.splitext(os.path.basename(out))[0]} python run.py <bolum> ...\n")
    f.write(f"LABEL = {a.label!r}\nTOTAL = {len(W)}\nSETS = {sets!r}\nW = {{\n")
    for n in nums:
        f.write(f"{n}: {W[n]!r},\n")
    f.write("}\nM = {\n")
    for n in sorted(M):
        f.write(f"{n}: {M[n]!r},\n")
    f.write("}\n\n\ndef kart(no):\n    w, tr = W[no][0], W[no][1]\n"
            "    return f\"{w} ({tr} · {M[no]})\" if no in M else f\"{w} ({tr})\"\n")

print(f"{out}: {len(W)} kelime ({nums[0] if nums else '-'}–{nums[-1] if nums else '-'}), setler: {list(sets)}")
if eksik: print(f"UYARI eksik numara ({len(eksik)}): {eksik[:15]}{' …' if len(eksik) > 15 else ''}")
if bozuk: print(f"UYARI bozuk satır: {bozuk}")
if bos: print(f"UYARI Türkçesi/collocation'ı boş ({len(bos)}): {bos[:10]}{' …' if len(bos) > 10 else ''}")
