"""Port Python dari mesin klasifikasi pada Mutu_Sagu_pratinjau.html.

Model (AdaBoost 150 pohon, MLP 64-32, mean/scale z-score) diambil apa adanya dari berkas itu
(model.json), dan aturan R1-R8 memakai logika yang sama dengan aplikasi aslinya.
"""
import json
import math
import os

import numpy as np

with open(os.path.join(os.path.dirname(__file__), "model.json"), encoding="utf8") as f:
    M = json.load(f)

FITUR_ML = ["kadar_air", "kadar_abu", "kadar_pati", "serat_kasar", "kehalusan"]
KOLOM = FITUR_ML + ["derajat_asam", "benda_asing", "serangga"]
KELAS = ["Lulus", "Perbaikan", "Ditolak"]
RENTANG = {"kadar_air": (0, 40), "kadar_abu": (0, 5), "kadar_pati": (10, 100), "serat_kasar": (0, 5),
           "kehalusan": (20, 100), "derajat_asam": (0, 15), "benda_asing": (0, 1), "serangga": (0, 1)}
CONTOH = [
    ("Mutu prima R7", [11.2, .28, 76.5, .25, 97.8, 2.4, 0, 0]),
    ("Air dan ayakan R6", [14.3, .42, 68, .38, 91.5, 3.5, 0, 0]),
    ("Asam sedang R4", [12.4, .35, 70.2, .31, 96.2, 4.45, 0, 0]),
    ("Benda asing R1", [11.8, .4, 72, .33, 96.5, 2.9, 1, 0]),
    ("Penyimpangan berat R5", [17.8, .78, 50.5, .72, 74, 5.3, 0, 0]),
]


def _softmax(v):
    v = np.asarray(v, dtype=float)
    e = np.exp(v - v.max())
    return e / e.sum()


def prob_ada(z):
    n = [0.0, 0.0, 0.0]
    tot = 0.0
    for tree, w in zip(M["ada"]["trees"], M["ada"]["w"]):
        i = 0
        while tree["l"][i] != -1:
            i = tree["l"][i] if float(np.float32(z[tree["f"][i]])) <= tree["t"][i] else tree["r"][i]
        tot += w
        for k in range(3):
            n[k] += w if tree["c"][i] == k else -w / 2
    return _softmax([x / tot / 2 for x in n])


def prob_mlp(z):
    h = np.asarray(z, dtype=float)
    W, B = M["mlp"]["W"], M["mlp"]["b"]
    for li, (w, b) in enumerate(zip(W, B)):
        h = h @ np.asarray(w) + np.asarray(b)
        if li < len(W) - 1:
            h = np.maximum(h, 0)
    return _softmax(h)


def _o(e):
    """Pembulatan 1 desimal yang sama dengan fungsi o() pada aplikasi asli."""
    if (e * 20) % 2 == 1 and (e * 4) % 1 == 0:
        e = (math.floor(e * 10) + math.floor(e * 10) % 2) / 10
    return f"{e:.1f}".replace(".", ",")


def _s(x):
    return math.floor(x * 1e4 + 0.5) / 1e4


def klasifikasi(n):
    """n: dict 8 parameter -> hasil keputusan hibrida, identik dengan fungsi u() aplikasi asli."""
    z = [(n[t] - M["mean"][i]) / M["scale"][i] for i, t in enumerate(FITUR_ML)]
    pa, pm = prob_ada(z), prob_mlp(z)
    f = [.5 * (a + b) for a, b in zip(pa, pm)]
    ia, im = int(np.argmax(pa)), int(np.argmax(pm))
    h = max(0, (n["kadar_air"] - 13) / 13 * 100, (n["kadar_abu"] - .5) / .5 * 100, (n["serat_kasar"] - .5) / .5 * 100,
            (65 - n["kadar_pati"]) / 65 * 100, (95 - n["kehalusan"]) / 95 * 100)
    g = max(0, (n["derajat_asam"] - 4) / 4 * 100)
    batas = (12.74 <= n["kadar_air"] <= 13 or .49 <= n["kadar_abu"] <= .5 or 65 <= n["kadar_pati"] <= 66.3
             or .49 <= n["serat_kasar"] <= .5 or 95 <= n["kehalusan"] <= 96.9)
    v, y = [], []
    b = lambda kode, kelas, cf, ket: v.append(dict(kode=kode, kelas=kelas, cf=cf, ket=ket))
    kom = lambda x: f"{x:.2f}".replace(".", ",")
    if n["benda_asing"] == 1:
        b("R1", "Ditolak", 1, "Terdeteksi cemaran benda asing (benda_asing == 1).")
        y.append("Tolak sampel; bersihkan ulang dan saring cemaran fisik pati sagu.")
    if n["serangga"] == 1:
        b("R2", "Ditolak", 1, "Terdeteksi cemaran serangga (serangga == 1).")
        y.append("Tolak sampel; lakukan sanitasi ruang penyimpanan dan pengemasan.")
    if n["derajat_asam"] > 4.8:
        b("R3", "Ditolak", .95, f"Derajat asam {kom(n['derajat_asam'])} > 4,80 (deviasi {_o(g)}% > 20%).")
        y.append("Tolak sampel; fermentasi berlebih akibat perendaman/penyimpanan basah terlalu lama.")
    elif n["derajat_asam"] > 4:
        b("R4", "Perbaikan", .85, f"Derajat asam {kom(n['derajat_asam'])} melampaui SNI 4,00 namun <= 4,80.")
        y.append("Perbaiki proses pencucian pati dengan air bersih dan percepat pengeringan.")
    if h > 20:
        b("R5", "Ditolak", _s(min(.99, .9 * (.75 + .25 * f[2]))), f"Deviasi parameter fisikokimia mencapai {_o(h)}% (> 20% ambang SNI).")
        y.append("Tolak sampel; mutu fisikokimia jauh di luar baku mutu SNI 3729:2008.")
    elif h > 0:
        b("R6", "Perbaikan", _s(min(.95, .8 * (.75 + .25 * f[1]))), f"Deviasi parameter fisikokimia {_o(h)}% (<= 20% ambang SNI).")
        if n["kadar_air"] > 13: y.append("Keringkan ulang pati sagu hingga kadar air <= 13,0%.")
        if n["kehalusan"] < 95: y.append("Lakukan pengayakan ulang menggunakan saringan 100 mesh hingga lolos >= 95,0%.")
        if n["kadar_pati"] < 65 or n["kadar_abu"] > .5 or n["serat_kasar"] > .5:
            y.append("Ulangi proses pengendapan dan penyaringan serat halus untuk meningkatkan kemurnian pati.")
    if not v:
        if batas and (ia == 1 or im == 1):
            b("R8", "Perbaikan", _s(min(.92, .75 * (.75 + .25 * f[1]))), "Nilai ukur berada di batas toleransi SNI namun model ML memprediksi Perbaikan.")
            y.append("Lakukan pemeriksaan ulang laboratorium di area batas galat RSD sebelum pengemasan.")
        else:
            b("R7", "Lulus", _s(min(.99, .95 * (.75 + .25 * f[0]))), "Seluruh 8 parameter memenuhi ambang batas baku mutu SNI 3729:2008.")
            y.append("Pati sagu layak edar dan memenuhi standar mutu SNI 3729:2008.")
    x = KELAS[max(KELAS.index(r["kelas"]) for r in v)]
    S = [r for r in v if r["kelas"] == x]
    cf = S[0]["cf"]
    for r in S[1:]:
        cf = cf + r["cf"] * (1 - cf)
    return dict(keputusan=x, cf=_s(cf), rules=v, recs=list(dict.fromkeys(y)),
                pred_ada=KELAS[ia], prob_ada=pa, pred_mlp=KELAS[im], prob_mlp=pm)


# ---------- Uji berkas CSV (port dari fungsi C/N/w/T pada aplikasi asli) ----------
def parse_csv(teks):
    """Kembalikan (header, baris) atau lempar ValueError berpesan sama dengan aplikasi asli."""
    import csv
    import io
    teks = teks.lstrip("﻿")
    baris1 = teks.split("\n", 1)[0]
    sep = ";" if baris1.count(";") > baris1.count(",") else ","
    rows = [r for r in csv.reader(io.StringIO(teks), delimiter=sep) if any(c.strip() for c in r)]
    if len(rows) < 2:
        raise ValueError("Berkas kosong. Isi baris judul kolom dan minimal satu sampel.")
    head = [c.strip() for c in rows[0]]
    hilang = [k for k in KOLOM if k not in head]
    if hilang:
        raise ValueError("Kolom belum lengkap. Tambahkan: " + ", ".join(hilang) + ".")
    out = []
    for no, r in enumerate(rows[1:], start=2):
        n = {}
        for k in KOLOM:
            i = head.index(k)
            mentah = (r[i] if i < len(r) else "").strip()
            try:
                x = float(mentah.replace(",", ".") if sep == ";" else mentah)
                if not math.isfinite(x):
                    raise ValueError
            except ValueError:
                raise ValueError(f'Baris {no}, kolom {k}: nilai "{mentah}" tidak valid.') from None
            lo, hi = RENTANG[k]
            if x < lo or x > hi or (k in ("benda_asing", "serangga") and x not in (0, 1)):
                raise ValueError(f'Baris {no}, kolom {k}: nilai "{mentah}" tidak valid.')
            n[k] = x
        out.append((r, n))
    return head, out


def aman_csv(v):
    """Cegah formula injection saat hasil dibuka di Excel (sama dengan fungsi w asli)."""
    t = str(v)
    if t[:1] in "=+-@\t\r" and t[:1] != "":
        try:
            float(t)
        except ValueError:
            t = "'" + t
    return t


def templat_csv():
    baris = [["kode_sampel"] + KOLOM] + [[f"SGU-00{i + 1}"] + [str(x) for x in v] for i, (_, v) in enumerate(CONTOH)]
    return "\n".join(",".join(r) for r in baris)


def proses_csv(teks):
    head, data = parse_csv(teks)
    kolom_hasil = ["Prediksi_AdaBoost", "Prediksi_MLP", "Keputusan_Hibrida", "Certainty_Factor", "Aturan_Aktif", "Rekomendasi"]
    hasil = []
    for r, n in data:
        h = klasifikasi(n)
        hasil.append(([r[i] if i < len(r) else "" for i in range(len(head))],
                      [h["pred_ada"], h["pred_mlp"], h["keputusan"], h["cf"], ", ".join(x["kode"] for x in h["rules"]), h["recs"][0]], h))
    return head, kolom_hasil, hasil
