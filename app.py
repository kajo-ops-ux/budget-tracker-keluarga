from datetime import date
import calendar
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Budget Tracker Keluarga",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
        .block-container {padding-top: 1.2rem; padding-bottom: 2.5rem;}
        div.stButton > button {
            width: 100%;
            height: 3rem;
            font-weight: 700;
            border-radius: 10px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

BULAN_ID = {
    1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "Mei", 6: "Jun",
    7: "Jul", 8: "Agu", 9: "Sep", 10: "Okt", 11: "Nov", 12: "Des",
}

KATEGORI_LIST = [
    "Makan",
    "Belanja",
    "Kebutuhan Rumah",
    "Transport",
    "Hiburan",
    "Kesehatan",
    "Investasi",
    "Tabungan",
    "Tarik Uang (cash)",
    "Kerja (pemasukan)",
    "Return (by investment)",
]

POS_BUDGET_LIST = [
    "Pemasukan Gaji",
    "Cicilan (6 Bulanan & CC BCA)",
    "Listrik PLN (Token / Pasca)",
    "WiFi Home Internet + Paket Data HP",
    "Iuran Lingkungan (Sampah, RT, Kas)",
    "Kebutuhan Peliharaan (Pakan Kemasan)",
    "Budget Harian Jajan & Operasional Suami",
    "Belanja Mingguan Dapur & Bumbu (4 Minggu)",
    "Kebutuhan Anak Balita & Ibu Hamil",
    "Belanja Grosir Bulanan Rumah Tangga",
    "BPJS Kesehatan (Suami, Istri, Anak 1)",
    "Dana Darurat & Persalinan Anak Ke-2",
    "Tabungan Pendidikan Anak (Usia 2 Tahun)",
    "Budget Jalan-Jalan & Rekreasi Keluarga",
]

SUMBER_PIC_LIST = [
    "Cash (Teja)",
    "Card (Teja)",
    "Cash (Yunita)",
    "Card (Yunita)",
    "Salary",
]

BUDGET_PLAN = [
    ("Cicilan (6 Bulanan & CC BCA)", 1000000, "Lifestyle", "Teja - Rek Utama"),
    ("Listrik PLN (Token / Pasca)", 500000, "Needs", "Teja - Rek Utama"),
    ("WiFi Home Internet + Paket Data HP", 300000, "Needs", "Teja - Rek Utama"),
    ("Iuran Lingkungan (Sampah, RT, Kas)", 175000, "Needs", "Teja - Rek Utama"),
    ("Kebutuhan Peliharaan (Pakan Kemasan)", 100000, "Needs", "Teja - Rek Utama"),
    ("Budget Harian Jajan & Operasional Suami", 700000, "Needs", "Teja - Operasional"),
    ("Belanja Mingguan Dapur & Bumbu (4 Minggu)", 1400000, "Needs", "Yunita - Mingguan"),
    ("Kebutuhan Anak Balita & Ibu Hamil", 1450000, "Needs", "Yunita - Anak & Bumil"),
    ("Belanja Grosir Bulanan Rumah Tangga", 600000, "Needs", "Yunita - Bulanan"),
    ("BPJS Kesehatan (Suami, Istri, Anak 1)", 300000, "Needs", "Yunita - Proteksi"),
    ("Dana Darurat & Persalinan Anak Ke-2", 200000, "Goals", "Yunita - Tabungan"),
    ("Tabungan Pendidikan Anak (Usia 2 Tahun)", 150000, "Goals", "Yunita - Tabungan"),
    ("Budget Jalan-Jalan & Rekreasi Keluarga", 125000, "Lifestyle", "Yunita - Rekreasi"),
]

INITIAL_DATA = [
    ("2026-11-25", "Gaji Bulanan (Periode Nov - Des 2026)", 7000000, "Kerja (pemasukan)", "Pemasukan Gaji", "Salary"),
    ("2026-11-25", "Cicilan 6 Bulanan", 100000, "Kebutuhan Rumah", "Cicilan (6 Bulanan & CC BCA)", "Card (Teja)"),
    ("2026-11-25", "Cicilan Kartu Kredit BCA", 200000, "Kebutuhan Rumah", "Cicilan (6 Bulanan & CC BCA)", "Card (Teja)"),
    ("2026-11-26", "Iuran Sampah Lingkungan", 65000, "Kebutuhan Rumah", "Iuran Lingkungan (Sampah, RT, Kas)", "Cash (Teja)"),
    ("2026-11-26", "Subatech - Operasional Suami", 152000, "Belanja", "Budget Harian Jajan & Operasional Suami", "Card (Teja)"),
    ("2026-11-27", "Bensin Motor", 30000, "Transport", "Budget Harian Jajan & Operasional Suami", "Cash (Teja)"),
    ("2026-11-27", "Susu Kirana", 15000, "Makan", "Budget Harian Jajan & Operasional Suami", "Cash (Teja)"),
    ("2026-11-28", "Beli Pampers / Diapers Anak", 50000, "Belanja", "Kebutuhan Anak Balita & Ibu Hamil", "Cash (Yunita)"),
    ("2026-11-28", "Susu Pertumbuhan Balita - Pediasure", 14000, "Makan", "Kebutuhan Anak Balita & Ibu Hamil", "Cash (Yunita)"),
    ("2026-11-28", "Biskuit / Camilan Bumil - Tango", 9000, "Makan", "Kebutuhan Anak Balita & Ibu Hamil", "Cash (Yunita)"),
    ("2026-11-29", "Snack Anak - Es Krim, Es Jeruk, Kacang Ijo", 28000, "Makan", "Kebutuhan Anak Balita & Ibu Hamil", "Cash (Yunita)"),
    ("2026-11-29", "Nasi Uduk 2 Porsi - Minggu 1", 30000, "Makan", "Belanja Mingguan Dapur & Bumbu (4 Minggu)", "Cash (Yunita)"),
    ("2026-11-29", "Soto 2 Porsi - Minggu 1", 29000, "Makan", "Belanja Mingguan Dapur & Bumbu (4 Minggu)", "Cash (Yunita)"),
    ("2026-11-30", "Ayam Kobana - Minggu 1", 34000, "Makan", "Belanja Mingguan Dapur & Bumbu (4 Minggu)", "Cash (Yunita)"),
    ("2026-11-30", "Telur Ayam - Minggu 1", 26000, "Belanja", "Belanja Mingguan Dapur & Bumbu (4 Minggu)", "Cash (Yunita)"),
    ("2026-12-01", "Bensin Motor", 27000, "Transport", "Budget Harian Jajan & Operasional Suami", "Cash (Teja)"),
    ("2026-12-01", "Bensin & Jajan", 43000, "Makan", "Budget Harian Jajan & Operasional Suami", "Cash (Teja)"),
    ("2026-12-02", "Belanja Perlengkapan di MR.DIY", 184000, "Belanja", "Budget Harian Jajan & Operasional Suami", "Card (Teja)"),
    ("2026-12-03", "Bensin Motor", 24000, "Transport", "Budget Harian Jajan & Operasional Suami", "Cash (Teja)"),
    ("2026-12-03", "Biaya Print Dokumen", 14000, "Belanja", "Budget Harian Jajan & Operasional Suami", "Cash (Teja)"),
    ("2026-12-04", "Parkir & Es Teh Jumbo", 20000, "Makan", "Budget Harian Jajan & Operasional Suami", "Cash (Teja)"),
    ("2026-12-05", "Kondangan", 100000, "Hiburan", "Budget Harian Jajan & Operasional Suami", "Cash (Teja)"),
    ("2026-12-06", "Makan Harian & Parkir", 22000, "Makan", "Budget Harian Jajan & Operasional Suami", "Cash (Teja)"),
    ("2026-12-07", "jajan kirana", 18000, "Makan", "Budget Harian Jajan & Operasional Suami", "Cash (Teja)"),
    ("2026-12-07", "minyak goreng 1L", 19000, "Belanja", "Belanja Grosir Bulanan Rumah Tangga", "Cash (Teja)"),
]


def hitung_periode(tgl_obj: date) -> str:
    y, m, d = tgl_obj.year, tgl_obj.month, tgl_obj.day
    if d >= 25:
        sy, sm = y, m
        ey, em = (y + 1, 1) if m == 12 else (y, m + 1)
    else:
        sy, sm = (y - 1, 12) if m == 1 else (y, m - 1)
        ey, em = y, m
    ed = min(24, calendar.monthrange(ey, em)[1])
    s_str = f"25 {BULAN_ID[sm]}" + (f" {sy}" if sy != ey else "")
    e_str = f"{ed} {BULAN_ID[em]} {ey}"
    return f"{s_str} - {e_str}"


def format_rp(val: int | float) -> str:
    return f"Rp{int(round(val)):,}".replace(",", ".")


@st.cache_data(ttl=30)
def load_csv_from_url(csv_url: str) -> pd.DataFrame | None:
    if not csv_url.strip():
        return None
    try:
        df = pd.read_csv(csv_url.strip())
        needed = {"Tanggal", "Keterangan", "Nominal", "Kategori", "Pos Budget", "Sumber Dana & PIC"}
        if not needed.issubset(set(df.columns)):
            return None
        df = df[df["Tanggal"].notna() & (df["Tanggal"].astype(str).str.strip() != "")].copy()
        df["Nominal"] = (
            pd.to_numeric(
                df["Nominal"].astype(str).str.replace(r"[^0-9.-]", "", regex=True),
                errors="coerce",
            )
            .fillna(0)
            .astype(int)
        )
        df["Tanggal"] = df["Tanggal"].astype(str).str.strip()
        df["Tanggal_dt"] = pd.to_datetime(df["Tanggal"], errors="coerce")
        if "Periode Siklus Gaji" not in df.columns:
            df["Periode Siklus Gaji"] = ""
        df["Periode Siklus Gaji"] = df.apply(
            lambda r: str(r["Periode Siklus Gaji"]).strip()
            if str(r.get("Periode Siklus Gaji", "")).strip()
            else (hitung_periode(r["Tanggal_dt"].date()) if pd.notna(r["Tanggal_dt"]) else ""),
            axis=1,
        )
        return df[["Tanggal", "Keterangan", "Nominal", "Kategori", "Pos Budget", "Sumber Dana & PIC", "Periode Siklus Gaji"]]
    except Exception:
        return None


def build_default_df() -> pd.DataFrame:
    rows = []
    for tgl_s, ket, nom, kat, pos, pic in INITIAL_DATA:
        dt = date.fromisoformat(tgl_s)
        rows.append({
            "Tanggal": tgl_s,
            "Keterangan": ket,
            "Nominal": int(nom),
            "Kategori": kat,
            "Pos Budget": pos,
            "Sumber Dana & PIC": pic,
            "Periode Siklus Gaji": hitung_periode(dt),
        })
    return pd.DataFrame(rows)


if "transaksi" not in st.session_state:
    st.session_state.transaksi = build_default_df()

st.title("💰 Budget Tracker Keluarga")

with st.expander("🔗 Sinkronisasi Link CSV Google Sheets (Opsional)"):
    csv_link = st.text_input(
        "Paste Publish-to-CSV URL tab Log Transaksi",
        placeholder="https://docs.google.com/spreadsheets/d/.../pub?gid=...&single=true&output=csv",
    )
    if st.button("Muat Data dari Link CSV"):
        loaded = load_csv_from_url(csv_link)
        if loaded is not None and not loaded.empty:
            st.session_state.transaksi = loaded
            st.success("Data berhasil dimuat dari Google Sheets!")
            st.rerun()
        else:
            st.warning("Link belum valid atau belum di-publish sebagai CSV. Tetap pakai data aktif saat ini.")

periode_list = [
    hitung_periode(date(2026, 11, 25)),
    hitung_periode(date(2026, 12, 25)),
    hitung_periode(date(2027, 1, 25)),
    hitung_periode(date(2027, 2, 25)),
    hitung_periode(date(2027, 3, 25)),
]
periode_aktif = st.selectbox("Pilih Periode Siklus Gaji (Tgl 25 – 24)", periode_list, index=0)

df_all = st.session_state.transaksi.copy()
df_p = df_all[df_all["Periode Siklus Gaji"] == periode_aktif].copy()

is_inc = df_p["Kategori"].isin(["Kerja (pemasukan)", "Return (by investment)"])
income = int(df_p.loc[is_inc, "Nominal"].sum())
spending = int(df_p.loc[~is_inc, "Nominal"].sum())
saldo = income - spending
plan_total = sum(x[1] for x in BUDGET_PLAN)
pct_pakai = (spending / plan_total * 100) if plan_total else 0.0

t1, t2, t3 = st.tabs(["✍️ Form Input", "📊 Dashboard", "📜 Log Transaksi"])

with t1:
    with st.form("form_input", clear_on_submit=True):
        tgl_in = st.date_input("Tanggal", value=date.today())
        ket_in = st.text_input("Keterangan / Item", placeholder="misal: jajan kirana, bensin")
        nom_in = st.number_input("Nominal (Rp)", min_value=0, step=1000, value=0)
        kat_in = st.selectbox("Kategori", KATEGORI_LIST, index=0)
        pos_in = st.selectbox("Pos Budget", POS_BUDGET_LIST, index=6)
        pic_in = st.selectbox("Sumber Dana & PIC", SUMBER_PIC_LIST, index=0)
        simpan = st.form_submit_button("💾 Simpan Transaksi", type="primary")

        if simpan:
            if not ket_in.strip() or nom_in <= 0:
                st.warning("Isi keterangan dan nominal (lebih dari 0) dulu ya.")
            else:
                new_row = pd.DataFrame([{
                    "Tanggal": tgl_in.strftime("%Y-%m-%d"),
                    "Keterangan": ket_in.strip(),
                    "Nominal": int(nom_in),
                    "Kategori": kat_in,
                    "Pos Budget": pos_in,
                    "Sumber Dana & PIC": pic_in,
                    "Periode Siklus Gaji": hitung_periode(tgl_in),
                }])
                st.session_state.transaksi = pd.concat([st.session_state.transaksi, new_row], ignore_index=True)
                st.success("Tersimpan ke tampilan web app!")
                st.rerun()

    st.caption("5 Transaksi Terakhir")
    last5 = st.session_state.transaksi.tail(5).iloc[::-1][["Tanggal", "Keterangan", "Nominal", "Sumber Dana & PIC"]].copy()
    last5["Nominal"] = last5["Nominal"].apply(format_rp)
    st.dataframe(last5, use_container_width=True, hide_index=True)

with t2:
    c1, c2, c3, c4 = st.columns(2)
    c1.metric("Pemasukan", format_rp(income))
    c2.metric("Pengeluaran", format_rp(spending))
    c3.metric("Sisa Saldo", format_rp(saldo))
    c4.metric("% vs Plan", f"{pct_pakai:.1f}%")

    df_exp = df_p[~is_inc]
    pos_rows = []
    for pos_name, plan_nom, _, pic_rek in BUDGET_PLAN:
        akt = int(df_exp.loc[df_exp["Pos Budget"] == pos_name, "Nominal"].sum())
        pos_rows.append({
            "Pos": pos_name,
            "PIC": pic_rek,
            "Plan": format_rp(plan_nom),
            "Aktual": format_rp(akt),
            "Sisa": format_rp(plan_nom - akt),
        })
    st.dataframe(pd.DataFrame(pos_rows), use_container_width=True, hide_index=True)

    if not df_exp.empty:
        df_k = df_exp.groupby("Kategori", as_index=False)["Nominal"].sum()
        st.plotly_chart(px.pie(df_k, names="Kategori", values="Nominal", hole=0.45, title="Pengeluaran per Kategori"), use_container_width=True)

with t3:
    if df_p.empty:
        st.info("Belum ada data di periode ini.")
    else:
        disp = df_p.copy()
        disp["Nominal"] = disp["Nominal"].apply(format_rp)
        st.dataframe(disp, use_container_width=True, hide_index=True)
        st.download_button(
            "⬇️ Download CSV Log Transaksi",
            data=df_all.to_csv(index=False).encode("utf-8"),
            file_name="log_transaksi_keuangan.csv",
            mime="text/csv",
        )