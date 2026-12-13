import warnings
import streamlit as st
import engine

warnings.filterwarnings("ignore")

st.set_page_config(page_title="Klasifikasi Mutu Pati Sagu", layout="wide")

# Palet: hijau hutan (dasar), krem kertas (latar), emas sagu (aksen tunggal).
# Tiga warna kelas mutu (Lulus hijau, Perbaikan emas, Ditolak bata) dipakai konsisten
# di setiap bagian sebagai motif identitas.
G, GOLD, RED = "#123524", "#D9A441", "#A5402E"
PAPER, SOFT, RULE, MUTE = "#F6F0E2", "#ECE4D0", "#C9BFA6", "#4B5B50"

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700;9..144,800&family=Public+Sans:wght@400;500;600;700&display=swap');
html, body, [class*="st-"], .stApp {{ font-family: 'Public Sans', system-ui, sans-serif; }}
h1, h2, h3, .serif {{ font-family: 'Fraunces', Georgia, serif !important; color: {G}; }}
header[data-testid="stHeader"] {{ background: transparent; }}
.stApp, [data-testid=stMain] {{ overflow-x: clip; }}
.block-container {{ max-width: 1240px; padding-top: 0; padding-bottom: 3rem; }}
.hero {{ background: {G}; color: {PAPER}; width: 100vw; margin: 0 0 2rem calc(50% - 50vw); padding: 2.4rem max(1rem, calc(50vw - 540px)) 1.4rem; box-sizing: border-box; }}
.hero h1 {{ color: {PAPER}; font-size: clamp(1.9rem, 4.2vw, 2.9rem); line-height: 1.1; margin: 0 0 .6rem; text-wrap: balance; }}
.hero .sub {{ font-size: clamp(1rem, 1.8vw, 1.25rem); color: #DCD3BB; margin: 0 0 1rem; }}
.hero .sub b {{ color: #E8B84F; }}
.hero .meta {{ border-top: 1px solid rgba(246,240,226,.3); padding-top: .8rem; display: flex; flex-wrap: wrap; gap: .6rem 2rem; justify-content: space-between; font-size: .88rem; color: #DCD3BB; }}
.hero .meta b {{ color: {PAPER}; }}
.hero .jr {{ text-align: right; }}
.hero .jr .n {{ font-family: 'Fraunces', serif; font-weight: 800; font-size: 1.6rem; color: #E8B84F; line-height: 1.1; }}
.sec {{ border-top: 2px solid {G}; padding-top: .7rem; margin: 2rem 0 .8rem; font-family: 'Fraunces', serif; font-weight: 700; font-size: 1.25rem; color: {G}; }}
.sec span {{ color: #3B6A4F; margin-right: .5rem; }}
.big {{ font-family: 'Fraunces', serif; font-weight: 800; color: {G}; line-height: 1; }}
.cap {{ font-size: .85rem; color: {MUTE}; }}
table.t {{ width: 100%; border-collapse: collapse; font-size: .9rem; font-variant-numeric: tabular-nums; }}
table.t th, table.t td {{ text-align: left; padding: .4rem .5rem; border-bottom: 1px solid {RULE}; vertical-align: top; }}
table.t thead th {{ border-bottom: 2px solid {G}; }}
table.t tr:last-child td, table.t tr:last-child th {{ border-bottom: 2px solid {G}; }}
table.t tr.ex td, table.t tr.ex th {{ background: #E4ECDD; }}
.sw {{ display: inline-block; width: .65rem; height: .65rem; margin-right: .4rem; }}
.formula {{ background: #E4ECDD; border: 1px solid {G}; border-radius: 2px; padding: .6rem .9rem; font-family: 'Fraunces', serif; font-weight: 600; color: {G}; }}
.bar {{ display: flex; align-items: center; gap: .6rem; margin: .25rem 0; font-size: .85rem; }}
.bar .l {{ flex: 0 0 5.5rem; }}
.bar .tr {{ flex: 1; min-width: 0; }}
.bar .v {{ flex: 0 0 3.6rem; text-align: right; font-weight: 600; font-variant-numeric: tabular-nums; }}
.bar i {{ display: block; height: 14px; box-sizing: border-box; }}
.mx {{ border-collapse: separate; border-spacing: 3px; width: 100%; max-width: 440px; text-align: center; }}
.mx td {{ height: 3.1rem; font-family: 'Fraunces', serif; font-weight: 700; font-size: 1.35rem; }}
.mx th {{ font-size: .8rem; font-weight: 600; }}
.stButton button[kind="primaryFormSubmit"], .stFormSubmitButton button {{ background: {G}; color: {PAPER}; border: 0; border-radius: 2px; }}
.foot {{ background: {G}; color: {PAPER}; width: 100vw; margin: 2.5rem 0 -3rem calc(50% - 50vw); padding: 1.8rem max(1rem, calc(50vw - 540px)); box-sizing: border-box; }}
.foot h3 {{ color: {PAPER}; font-size: 1.15rem; margin: 0 0 .6rem; }}
.foot p {{ color: #DCD3BB; font-size: .88rem; line-height: 1.5; margin: 0 0 .3rem; }}
.foot b {{ color: {PAPER}; }}
.foot .gold {{ color: #E8B84F; }}
@media (max-width: 760px) {{ .hero .jr {{ text-align: left; }} }}
</style>
""", unsafe_allow_html=True)

def kom(t): return t.replace(".", ",")
def idn(x, n=2): return f"{x:.{n}f}".replace(".", ",")

COL = {"Lulus": G, "Perbaikan": GOLD, "Ditolak": RED}
def sw(k): return f'<span class="sw" style="background:{COL[k]}"></span>'

st.markdown("""
<div class="hero" style="padding-top:1.6rem;padding-bottom:1.2rem">
  <h1 style="font-size:clamp(1.6rem,3.4vw,2.3rem)">Uji mutu pati sagu, SNI 3729:2008</h1>
  <p class="sub" style="margin:0">Ukur delapan parameter. AdaBoost dan MLP membaca lima sifat fisikokimia, lalu aturan R1 sampai R8 memutuskan: Lulus, Perbaikan, atau Ditolak.</p>
</div>
""", unsafe_allow_html=True)

# ---------- Uji sampel (model asli dari Mutu_Sagu_pratinjau.html) ----------
import csv, io
import pandas as pd

LIM = {"kadar_air": (13.0, "max"), "kadar_abu": (0.5, "max"), "kadar_pati": (65.0, "min"),
       "serat_kasar": (0.5, "max"), "kehalusan": (95.0, "min"), "derajat_asam": (4.0, "max")}
LABEL = {"kadar_air": ("Kadar air", "% b/b", "Maks. 13"), "kadar_abu": ("Kadar abu", "% b/b", "Maks. 0,50"),
         "kadar_pati": ("Kadar pati", "% b/b", "Min. 65"), "serat_kasar": ("Serat kasar", "% b/b", "Maks. 0,50"),
         "kehalusan": ("Kehalusan 100 mesh", "% lolos", "Min. 95"),
         "derajat_asam": ("Derajat asam", "mL NaOH 1N/100 g, hanya aturan", "Maks. 4")}
STEP = {"kadar_air": 0.1, "kadar_abu": 0.01, "kadar_pati": 0.1, "serat_kasar": 0.01, "kehalusan": 0.1, "derajat_asam": 0.05}
YN = ["Tidak ada", "Ada"]


def muat_contoh(vals):
    for k, v in zip(engine.KOLOM, vals):
        st.session_state[k] = YN[int(v)] if k in ("benda_asing", "serangga") else float(v)


for k, v in zip(engine.KOLOM, engine.CONTOH[0][1]):
    st.session_state.setdefault(k, YN[int(v)] if k in ("benda_asing", "serangga") else float(v))

tab1, tab2 = st.tabs(["Uji satu sampel", "Uji berkas CSV"])

with tab1:
    st.markdown("**Contoh sampel**")
    cc = st.columns(5)
    for col, (nama, vals) in zip(cc, engine.CONTOH):
        col.button(nama, key="c_" + nama, on_click=muat_contoh, args=(vals,), width="stretch")
    st.markdown("**Hasil ukur sampel**")
    cols = st.columns(3)
    for i, k in enumerate(["kadar_air", "kadar_abu", "kadar_pati", "serat_kasar", "kehalusan", "derajat_asam"]):
        nama, sat, bts = LABEL[k]
        lo, hi = engine.RENTANG[k]
        with cols[i % 3]:
            x = st.number_input(f"{nama} ({sat})", float(lo), float(hi), step=STEP[k], key=k, format="%.2f", help=f"SNI: {bts}")
            lim, op = LIM[k]
            ok = x <= lim if op == "max" else x >= lim
            dev = 0 if ok else abs(x - lim) / lim * 100
            warna = "#2F6B47" if ok else RED
            st.markdown(f'<div style="font-size:.82rem;color:{warna};font-weight:600;margin:-.4rem 0 .6rem">{bts}: '
                        + ("Memenuhi" if ok else f"Menyimpang {idn(dev, 1)}%") + "</div>", unsafe_allow_html=True)
    ca, cb = st.columns(2)
    ca.radio("Benda asing", YN, key="benda_asing", horizontal=True)
    cb.radio("Serangga", YN, key="serangga", horizontal=True)

    n = {k: (1 if st.session_state[k] == "Ada" else 0) if k in ("benda_asing", "serangga") else st.session_state[k] for k in engine.KOLOM}
    r = engine.klasifikasi(n)
    warna = {"Lulus": G, "Perbaikan": GOLD, "Ditolak": RED}[r["keputusan"]]
    fg = "#14211A" if r["keputusan"] == "Perbaikan" else "#fff"
    st.markdown('<div class="sec" style="margin-top:1.2rem"><span></span>Keputusan sistem hibrida</div>', unsafe_allow_html=True)
    v1, v2 = st.columns([4, 6], gap="large")
    with v1:
        st.markdown(f'<div style="background:{warna};color:{fg};padding:1.1rem 1.3rem;border-radius:2px">'
                    f'<div style="font-size:.85rem">Keputusan</div>'
                    f'<div class="big" style="color:{fg};font-size:2.6rem;margin:.2rem 0">{r["keputusan"]}</div>'
                    f'<div style="font-size:.95rem">Certainty factor: <b>{idn(r["cf"] * 100)}%</b></div>'
                    f'<div style="height:6px;background:rgba(255,255,255,.35);margin-top:.5rem"><div style="height:6px;width:{r["cf"] * 100:.1f}%;background:{fg}"></div></div></div>',
                    unsafe_allow_html=True)
        st.markdown('<div class="cap" style="margin-top:1rem">Pendapat tiap model</div>', unsafe_allow_html=True)
        for nm, pred, pr in (("AdaBoost", r["pred_ada"], r["prob_ada"]), ("MLP 64-32", r["pred_mlp"], r["prob_mlp"])):
            bars = "".join(f'<div class="bar"><div class="l">{k}</div><div class="tr"><i style="width:{p * 100:.1f}%;background:{COL[k]}"></i></div>'
                           f'<div class="v">{idn(p * 100, 1)}%</div></div>' for k, p in zip(engine.KELAS, pr))
            st.markdown(f'<div style="margin-top:.4rem"><b>{nm}</b>: {pred}</div>{bars}', unsafe_allow_html=True)
    with v2:
        st.markdown('<div class="cap">Jejak penalaran</div>', unsafe_allow_html=True)
        for x in r["rules"]:
            st.markdown(f'<div style="border-top:1px solid {RULE};padding:.5rem 0">{sw(x["kelas"])}<b>{x["kode"]} · {x["kelas"]} · CF {idn(x["cf"])}</b>'
                        f'<div style="font-size:.9rem;margin-left:1.05rem">{x["ket"]}</div></div>', unsafe_allow_html=True)
        st.markdown('<div class="cap" style="margin-top:.8rem">Tindakan</div>', unsafe_allow_html=True)
        for t in r["recs"]:
            st.markdown(f'<div style="border-top:1px solid {RULE};padding:.5rem 0;font-size:.92rem">{t}</div>', unsafe_allow_html=True)

with tab2:
    st.markdown("**Uji banyak sampel sekaligus**")
    st.markdown("Berkas CSV dengan kolom " + ", ".join(f"`{k}`" for k in engine.KOLOM) + ". Berkas diproses di server aplikasi ini selama sesi berjalan; jalankan lokal bila data Anda sensitif.")
    up = st.file_uploader("Pilih berkas CSV", type=["csv"], key="csv_up")
    b1, b2 = st.columns(2)
    if b1.button("Pakai 5 contoh", width="stretch"):
        st.session_state["csv_teks"] = engine.templat_csv()
    b2.download_button("Unduh templat CSV", engine.templat_csv(), "templat-sampel-sagu.csv", "text/csv", width="stretch")
    if up is not None:
        try:
            st.session_state["csv_teks"] = up.getvalue().decode("utf-8-sig")
        except UnicodeDecodeError:
            st.session_state["csv_teks"] = None
            st.error("Berkas tidak bisa dibaca sebagai teks UTF-8. Simpan ulang sebagai CSV UTF-8.")
    teks = st.session_state.get("csv_teks")
    if not teks:
        st.info("Belum ada sampel. Pilih berkas, atau pakai 5 contoh untuk melihat bentuk hasilnya.")
    else:
        try:
            head, kh, hasil = engine.proses_csv(teks)
        except ValueError as e:
            st.error(str(e))
        else:
            hit = lambda k: sum(1 for *_, h in hasil if h["keputusan"] == k)
            st.markdown(f"**{len(hasil)} sampel: {hit('Lulus')} Lulus, {hit('Perbaikan')} Perbaikan, {hit('Ditolak')} Ditolak.**"
                        + (" Tabel menampilkan 200 baris pertama; unduhan memuat semua." if len(hasil) > 200 else ""))
            df = pd.DataFrame([a + b for a, b, _ in hasil], columns=head + kh)
            st.dataframe(df.head(200), hide_index=True, width="stretch")
            buf = io.StringIO()
            wr = csv.writer(buf)
            wr.writerow(head + kh)
            for a, b, _ in hasil:
                wr.writerow([engine.aman_csv(c) for c in a + b])
            st.download_button("Unduh hasil CSV", buf.getvalue(), "hasil-klasifikasi-sagu.csv", "text/csv")


st.caption("Muh. Zayyan (E1E125083), Teknik Informatika, Universitas Halu Oleo. Model dilatih dari data sintetis terkalibrasi SNI 3729:2008, jadi hasilnya belum menggambarkan kondisi lapangan.")
