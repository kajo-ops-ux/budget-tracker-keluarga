from datetime import date
import calendar
import pandas as pd
import plotly.express as px
import requests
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
        .block-container {padding-top: 1.1rem; padding-bottom: 2.5rem;}
        div.stButton > button, div.stFormSubmitButton > button {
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
    ("2026-11-30", "Telur Ayam - Minggu 1", 26000, "Makan", "Belanja Mingguan Dapur & Bumbu (4 Minggu)", "Cash (Yunita)"),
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


def get_webhook_url() -> str:
    if "webhook_url" in st.session_state and st.session_state.webhook_url.strip():
        return st.session_state.webhook_url.strip()
    try:
        return str(st.secrets.get("WEBHOOK_URL", "")).strip()
    except Exception:
        return ""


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


@st.cache_data(ttl=20)
def fetch_sheet_data(webhook_url: str) -> pd.DataFrame | None:
    if not webhook_url:
        return None
    try:
        resp = requests.get(webhook_url, timeout=20)
        resp.raise_for_status()
        payload = resp.json()
        raw_rows = payload.get("data", [])
        if not raw_rows:
            return pd.DataFrame(columns=["Tanggal", "Keterangan", "Nominal", "Kategori", "Pos Budget", "Sumber Dana & PIC", "Periode Siklus Gaji"])
        df = pd.DataFrame(raw_rows)
        df["Nominal"] = pd.to_numeric(df["Nominal"], errors="coerce").fillna(0).astype(int)
        df["Tanggal"] = df["Tanggal"].astype(str).str.strip()
        df["Tanggal_dt"] = pd.to_datetime(df["Tanggal"], errors="coerce")
        df["Periode Siklus Gaji"] = df.apply(
            lambda r: str(r.get("Periode Siklus Gaji", "")).strip()
            if str(r.get("Periode Siklus Gaji", "")).strip()
            else (hitung_periode(r["Tanggal_dt"].date()) if pd.notna(r["Tanggal_dt"]) else ""),
            axis=1,
        )
        return df[["Tanggal", "Keterangan", "Nominal", "Kategori", "Pos Budget", "Sumber Dana & PIC", "Periode Siklus Gaji"]]
    except Exception:
        return None


def kirim_ke_sheets(webhook_url: str, row_dict: dict) -> tuple[bool, str]:
    if not webhook_url:
        return False, "URL Web App Google Sheets belum diisi."
    try:
        resp = requests.post(webhook_url, json=row_dict, timeout=20)
        resp.raise_for_status()
        res_json = resp.json()
        if res_json.get("status") == "ok":
            st.cache_data.clear()
            return True, f"Tersimpan ke Google Sheets (baris {res_json.get('row', '-')})!"
        return False, res_json.get("message", "Gagal menyimpan ke Sheets.")
    except Exception as e:
        return False, f"Error koneksi ke Sheets: {e}"


st.title("💰 Budget Tracker Keluarga")

with st.expander("🔗 Koneksi Otomatis Google Sheets (Web App URL)"):
    saved_url = get_webhook_url()
    input_url = st.text_input(
        "URL Web App Apps Script",
        value=saved_url,
        placeholder="https://script.google.com/macros/s/.../exec",
    )
    if st.button("Simpan URL & Tarik Data Terbaru"):
        st.session_state.webhook_url = input_url.strip()
        st.cache_data.clear()
        st.rerun()

active_url = get_webhook_url()
sheet_df = fetch_sheet_data(active_url)

if sheet_df is not None:
    df_all = sheet_df.copy()
    st.caption("🟢 Terhubung otomatis ke Google Sheets (Log Transaksi)")
else:
    df_all = build_default_df()
    st.caption("🟡 Mode offline/awal — masukkan URL Web App di atas agar otomatis sinkron dengan Google Sheets.")

periode_list = [
    hitung_periode(date(2026, 11, 25)),
    hitung_periode(date(2026, 12, 25)),
    hitung_periode(date(2027, 1, 25)),
    hitung_periode(date(2027, 2, 25)),
    hitung_periode(date(2027, 3, 25)),
]
periode_aktif = st.selectbox("Pilih Periode Siklus Gaji (Tgl 25 – 24)", periode_list, index=0)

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
        simpan = st.form_submit_button("💾 Simpan & Update Google Sheets", type="primary")

        if simpan:
            if not ket_in.strip() or nom_in <= 0:
                st.warning("Isi keterangan dan nominal (lebih dari 0) dulu ya.")
            else:
                payload = {
                    "Tanggal": tgl_in.strftime("%Y-%m-%d"),
                    "Keterangan": ket_in.strip(),
                    "Nominal": int(nom_in),
                    "Kategori": kat_in,
                    "Pos Budget": pos_in,
                    "Sumber Dana & PIC": pic_in,
                }
                ok, msg = kirim_ke_sheets(active_url, payload)
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)

    st.caption("5 Transaksi Terakhir")
    if not df_all.empty:
        last5 = df_all.tail(5).iloc[::-1][["Tanggal", "Keterangan", "Nominal", "Sumber Dana & PIC"]].copy()
        last5["Nominal"] = last5["Nominal"].apply(format_rp)
        st.dataframe(last5, use_container_width=True, hide_index=True)

with t2:
    c1, c2, c3, c4 = st.columns(4)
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
    st.dataframe(pd.DataFrame(pos_rows), width="stretch", hide_index=True)

    if not df_exp.empty:
        df_k = df_exp.groupby("Kategori", as_index=False)["Nominal"].sum()
        st.plotly_chart(
            px.pie(df_k, names="Kategori", values="Nominal", hole=0.45, title="Pengeluaran per Kategori"),
            width="stretch",
        )

with t3:
    if df_p.empty:
        st.info("Belum ada data di periode ini.")
    else:
        disp = df_p.copy()
        disp["Nominal"] = disp["Nominal"].apply(format_rp)
        st.dataframe(disp, use_container_width=True, hide_index=True)
