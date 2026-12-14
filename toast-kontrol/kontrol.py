#!/usr/bin/env python3
"""Senaryo kontrolü (Toast Truck, KOPYA, tüm kurlar) — kelime işini makine yapar, Claude'a kısa özet kalır.

Kullanım:
  python kontrol.py senaryo.txt --kur 5 --hedef boost,treat,hire [--eski rumor,shade] [--wl KLASOR] [--en]

  --kur    Hangi kurun wordlist'i hedef sayılsın (1-5).
  --hedef  Bölümün hedef kelimeleri (wordlist'teki yazımıyla, virgülle).
  --eski   Önceki bölümlerden tekrar edilmesi beklenen kelimeler (opsiyonel).
  --wl     wordlist klasörü: k<kur>_tum.csv (yoksa eski *-kur-detailed-wordlist.md) (varsayılan: script klasörü ve alt klasörleri).
  --en     Türkçe harf (çğıöşü) içeren satırları yok say (altyazı satırlarını eler).
  --cefr   CEFR CSV (kelime,seviye). Verilmezse script'in yanındaki cefr.csv kullanılır.
           cefr.csv kaynağı: CEFR-J Wordlist 1.5 (A1–B2) + Octanove C1/C2 (CC BY-SA 4.0),
           github.com/openlanguageprofiles/olp-en-cefrj

Çıktı: hedef kelime sayıları + collocation + farklı form, eski kelime tekrarları,
wordlist dışı kelimeler, cümle istatistikleri. Hepsi birkaç satır.
"""
import argparse, csv, glob, os, re, sys
from collections import Counter

PLACEHOLDERS = {"sb", "sth", "sb's", "sth's", "your", "yourself", "one's", "…", "...", "x", "y", "a", "b", "to/for", "of/to"}
STOP = set("""a an the i you he she it we they me him her us them my your his its our their mine yours
is am are was were be been being do does did done have has had having will would shall should can could
may might must not no yes and or but so if then than because when while where what who whom whose which why how
this that these those there here to of in on at by for with from up down out off over under about into onto
just very too also only all any some more most much many few lot lots oh ok okay hey hi wow yeah well like
get got go goes going went come came let let's don't i'm you're it's that's can't isn't aren't didn't doesn't
won't wasn't weren't i'll you'll we're they're i've you've what's there's he's she's""".split())

TR = re.compile(r"[çğıöşüÇĞİÖŞÜ]")
TOK = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")


def variants(w):
    """Basit çekim varyantları."""
    w = w.lower()
    out = {w, w + "s", w + "es", w + "ed", w + "d", w + "ing", w + "er", w + "est", w + "ly"}
    if w.endswith("e"):
        out |= {w[:-1] + "ing", w[:-1] + "ed"}
    if w.endswith("y"):
        out |= {w[:-1] + "ies", w[:-1] + "ied", w[:-1] + "ily"}
    if len(w) > 2 and w[-1] not in "aeiouwy" and w[-2] in "aeiou" and w[-3] not in "aeiou":
        out |= {w + w[-1] + "ing", w + w[-1] + "ed"}
    return out


LEVEL = {"A1": 1, "A2": 2, "B1": 3, "B2": 4, "C1": 5, "C2": 6}
MAXLV = {1: 2, 2: 2, 3: 3, 4: 3, 5: 4}  # kurun kendi seviyesi (4. kur B1+ → B1 sayılır)


def lemmas(t):
    """Çekimli kelimeden olası kök adayları."""
    c = [t]
    for suf, rep in (("ies", "y"), ("ied", "y"), ("ier", "y"), ("iest", "y"), ("es", ""), ("s", ""),
                     ("ed", ""), ("ed", "e"), ("d", ""), ("ing", ""), ("ing", "e"),
                     ("er", ""), ("est", ""), ("ly", ""), ("'s", "")):
        if t.endswith(suf) and len(t) - len(suf) >= 2:
            b = t[: -len(suf)] + rep
            c.append(b)
            if len(b) > 2 and b[-1] == b[-2]:
                c.append(b[:-1])
    return c


def split_heads(word):
    word = re.sub(r"\(.*?\)", "", word).strip()
    return [p.strip().lower() for p in word.split("/") if p.strip()]


def expand_colloc(c):
    """'take|catch the tube' -> ['take the tube', 'catch the tube'] (| = kelime alternatifi)."""
    out = [""]
    for tok in c.split():
        alts = [x for x in tok.split("|") if x] or [tok]
        out = [(o + " " + a).strip() for o in out for a in alts][:32]
    return out


def load_csv_wordlists(folder):
    """k<kur>_tum.csv (no;kelime;tür;türkçe;collocation;collocation türkçe;form;diğer anlamlar;hafta)."""
    data = {}
    for f in sorted(glob.glob(os.path.join(folder, "**", "k[0-9]_*.csv"), recursive=True)):
        kur = int(re.match(r"k(\d)", os.path.basename(f)).group(1))
        rows = data.setdefault(kur, [])
        for cells in csv.reader(open(f, encoding="utf-8-sig"), delimiter=";"):
            if len(cells) < 2 or not cells[0].strip().isdigit():
                continue
            cells += [""] * (9 - len(cells))
            word = cells[1].strip()
            heads = split_heads(word)
            fset = set()
            for h in heads:
                for part in h.split():
                    fset |= variants(part)
            for fm in cells[6].split("|"):
                fm = fm.strip().lower()
                if fm and len(fm.split()) == 1:
                    fset |= variants(fm)
            col = cells[4].strip()
            collocs = []
            if col and not col.lower().endswith(" usage"):   # "X usage" = doldurulmamış şablon
                for c in re.split(r"\s*[•,|]\s*", col):   # | = ayrı collocation
                    collocs += expand_colloc(c)
            rows.append({"word": word, "heads": heads, "forms": fset, "collocs": collocs})
    return data


def load_wordlists(folder):
    """{kur: [ {word, heads, forms, collocs} ]} — önce k*_tum.csv, yoksa eski *-kur-detailed-wordlist.md."""
    data = load_csv_wordlists(folder)
    files = glob.glob(os.path.join(folder, "**", "*-kur-detailed-wordlist.md"), recursive=True)
    for f in files:
        kur = int(re.match(r"(\d)", os.path.basename(f)).group(1))
        if kur in data:
            continue
        rows = []
        for line in open(f, encoding="utf-8"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 5 or not cells[0].isdigit():
                continue
            word, forms, coll = cells[1], cells[3], cells[4]
            heads = split_heads(word)
            fset = set()
            for h in heads:
                for part in h.split():
                    fset |= variants(part)
            for fm in re.findall(r"([A-Za-z][A-Za-z\-' ]*?)\s*\(", forms):
                fm = fm.strip().lower()
                if fm and len(fm.split()) == 1:
                    fset |= variants(fm)
            collocs = [re.sub(r"\(.*?\)", "", c).strip() for c in coll.split("•") if c.strip() and c.strip() != "–"]
            rows.append({"word": word, "heads": heads, "forms": fset, "collocs": collocs})
        data[kur] = rows
    return data


def colloc_hit(colloc, toks):
    words = [w.lower() for w in TOK.findall(colloc) if w.lower() not in PLACEHOLDERS]
    if not words:
        return False
    for i in range(len(toks)):
        j, k = i, 0
        while j < len(toks) and j - i < len(words) + 3 and k < len(words):
            if toks[j] in variants(words[k]):
                k += 1
            j += 1
        if k == len(words):
            return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("senaryo")
    ap.add_argument("--kur", type=int, required=True)
    ap.add_argument("--hedef", default="")
    ap.add_argument("--eski", default="")
    ap.add_argument("--wl", default=os.path.dirname(os.path.abspath(__file__)))
    ap.add_argument("--en", action="store_true")
    ap.add_argument("--cefr")
    a = ap.parse_args()

    lines = open(a.senaryo, encoding="utf-8").read().splitlines()
    # "İBAN: ..." gibi konuşan etiketi Türkçe harf içerse de İngilizce repliği eleme: etiketi at, sonra bak
    lines = [re.sub(r"^\s*[^\s:]{1,20}( [^\s:]{1,20})?:\s*", "", l) for l in lines]
    if a.en:
        lines = [l for l in lines if not TR.search(l)]
    text = "\n".join(lines)
    toks = [t.lower() for t in TOK.findall(text)]
    tc = Counter(toks)

    wl = load_wordlists(a.wl)
    by_word = {}
    for r in wl.get(a.kur, []):
        by_word[r["word"].lower()] = r
        for h in r["heads"]:
            by_word.setdefault(h, r)
    # Wordlist dosyası yoksa: --hedef "kelime:colloc1|colloc2:form1|form2" ile elle verilir
    parsed = []
    for item in [x.strip() for x in (a.hedef + "," + a.eski).split(",") if x.strip()]:
        parts = item.split(":")
        w = parts[0].strip().lower()
        if w not in by_word:
            forms = set()
            for h in split_heads(w):
                for pp in h.split():
                    forms |= variants(pp)
            if len(parts) > 2:
                for fm in parts[2].split("|"):
                    forms |= variants(fm.strip())
            by_word[w] = {"word": w, "heads": split_heads(w), "forms": forms,
                          "collocs": [c.strip() for c in parts[1].split("|")] if len(parts) > 1 and parts[1] else []}
    a.hedef = ",".join(x.split(":")[0] for x in a.hedef.split(",") if x.strip())
    a.eski = ",".join(x.split(":")[0] for x in a.eski.split(",") if x.strip())

    print(f"== KUR {a.kur} | {len(toks)} kelime ==")

    def report(names, title, need):
        if not names:
            return
        print(f"\n-- {title} --")
        for n in [x.strip().lower() for x in names.split(",") if x.strip()]:
            r = by_word.get(n)
            if not r:
                print(f"  ? {n}: wordlist'te yok")
                continue
            base = set().union(*(variants(p) for h in r["heads"] for p in h.split()))
            n_all = sum(tc[f] for f in r["forms"])
            other = sorted({t for t in tc if t in r["forms"] and t not in base})
            col = [c for c in r["collocs"] if colloc_hit(c, toks)]
            flag = "OK" if n_all >= need else "AZ"
            line = f"  {flag} {r['word']}: {n_all}x"
            if title.startswith("Hedef"):
                line += f" | colloc: {', '.join(col) if col else 'YOK'} | farklı form: {', '.join(other) if other else '-'}"
            print(line)

    report(a.hedef, "Hedef kelimeler (en az 2)", 2)
    report(a.eski, "Eski kelime tekrarı (en az 1)", 1)

    known = set()
    for k, rows in wl.items():
        if k <= a.kur:
            for r in rows:
                known |= r["forms"]
    for r in by_word.values():
        known |= r["forms"]
    cefr = {}
    cpath = a.cefr or os.path.join(os.path.dirname(os.path.abspath(__file__)), "cefr.csv")
    if os.path.exists(cpath):
        for row in csv.reader(open(cpath, encoding="utf-8")):
            if len(row) >= 2:
                cefr[row[0].strip().lower()] = row[1].strip().upper()
    outside = sorted(t for t in tc if t not in known and t not in STOP and len(t) > 2)
    print(f"\n-- Wordlist dışı ({len(outside)} farklı kelime) --")
    if cefr:
        groups = {}
        for t in outside:
            lv = next((cefr[c] for c in lemmas(t) if c in cefr), "?")
            groups.setdefault(lv, []).append(t)
        for lv in sorted(groups):
            note = f" (KUR {a.kur} ÜSTÜ?)" if lv != "?" and LEVEL[lv] > MAXLV[a.kur] else ""
            print(f"  {lv}{note}: {', '.join(groups[lv])}")
        print("  (?: listede yok — özel isim ya da gözle bak)")
    else:
        print("  " + ", ".join(outside))

    sents = [s for s in re.split(r"(?<=[.!?])\s+|\n", text) if TOK.search(s)]
    lens = [len(TOK.findall(s)) for s in sents]
    q = sum(s.strip().endswith("?") for s in sents)
    ex = sum(s.strip().endswith("!") for s in sents)
    neg = sum(bool(re.search(r"\b(not|never|no)\b|n't", s, re.I)) for s in sents)
    if lens:
        print(f"\n-- Cümle -- {len(sents)} cümle | ort. {sum(lens)/len(lens):.1f} kelime | soru {q} | ünlem {ex} | olumsuz {neg}")


if __name__ == "__main__":
    main()
