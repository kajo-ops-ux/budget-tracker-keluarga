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
        .block-container {padding-top: 1.0rem; padding-bottom: 2.5rem;}
        div.stButton > button, div.stFormSubmitButton > button {
            width: 100%;
            height: 2.9rem;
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

BUDGET_PLAN_DEFAULT = [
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
def fetch_sheet_payload(webhook_url: str) -> dict | None:
    if not webhook_url:
        return None
    try:
        resp = requests.get(webhook_url, timeout=20)
        resp.raise_for_status()
        payload = resp.json()
        if payload.get("status") != "ok":
            return None
        raw_rows = payload.get("data", [])
        if not raw_rows:
            df = pd.DataFrame(
                columns=["Tanggal", "Keterangan", "Nominal", "Kategori", "Pos Budget", "Sumber Dana & PIC", "Periode Siklus Gaji"]
            )
        else:
            df = pd.DataFrame(raw_rows)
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
                lambda r: str(r.get("Periode Siklus Gaji", "")).strip()
                if str(r.get("Periode Siklus Gaji", "")).strip()
                else (hitung_periode(r["Tanggal_dt"].date()) if pd.notna(r["Tanggal_dt"]) else ""),
                axis=1,
            )
            df = df[["Tanggal", "Keterangan", "Nominal", "Kategori", "Pos Budget", "Sumber Dana & PIC", "Periode Siklus Gaji"]]
        return {"df": df, "budgets": payload.get("budgets", {}) or {}}
    except Exception:
        return None


def kirim_transaksi_ke_sheets(webhook_url: str, row_dict: dict) -> tuple[bool, str]:
    if not webhook_url:
        return False, "WEBHOOK_URL belum diset di Secrets."
    try:
        resp = requests.post(webhook_url, json={"action": "add_transaction", **row_dict}, timeout=20)
        resp.raise_for_status()
        res_json = resp.json()
        if res_json.get("status") == "ok":
            st.cache_data.clear()
            return True, f"Tersimpan ke Google Sheets (baris {res_json.get('row', '-')})!"
        return False, res_json.get("message", "Gagal menyimpan ke Sheets.")
    except Exception as e:
        return False, f"Error koneksi ke Sheets: {e}"


def simpan_budget_ke_sheets(webhook_url: str, periode: str, budgets: dict[str, int]) -> tuple[bool, str]:
    if not webhook_url:
        return False, "Tersimpan di sesi aktif (WEBHOOK_URL belum diset di Secrets)."
    try:
        resp = requests.post(
            webhook_url,
            json={"action": "save_budget", "periode": periode, "budgets": budgets},
            timeout=20,
        )
        resp.raise_for_status()
        res_json = resp.json()
        if res_json.get("status") == "ok":
            st.cache_data.clear()
            return True, f"Budget {periode} tersimpan permanen ke Google Sheets!"
        return False, res_json.get("message", "Gagal menyimpan budget ke Sheets.")
    except Exception as e:
        return False, f"Error simpan budget ke Sheets: {e}"


st.title("💰 Budget Tracker Keluarga")

webhook_url = get_webhook_url()
sheet_payload = fetch_sheet_payload(webhook_url)

if sheet_payload is not None:
    df_all = sheet_payload["df"].copy()
    remote_budgets = sheet_payload["budgets"]
else:
    if "fallback_transaksi" not in st.session_state:
        st.session_state.fallback_transaksi = build_default_df()
    df_all = st.session_state.fallback_transaksi.copy()
    remote_budgets = {}

if "period_budgets" not in st.session_state:
    st.session_state.period_budgets = {}

# Sinkronkan budget dari Google Sheets bila belum di-override di sesi ini
for p_key, pos_dict in remote_budgets.items():
    if p_key not in st.session_state.period_budgets:
        base_map = {pos_name: plan_nom for pos_name, plan_nom, _, _ in BUDGET_PLAN_DEFAULT}
        for pos_k, val_k in pos_dict.items():
            base_map[pos_k] = int(val_k)
        st.session_state.period_budgets[p_key] = base_map


def get_period_plan_map(periode_label: str) -> dict[str, int]:
    if periode_label not in st.session_state.period_budgets:
        st.session_state.period_budgets[periode_label] = {
            pos_name: plan_nom for pos_name, plan_nom, _, _ in BUDGET_PLAN_DEFAULT
        }
    return st.session_state.period_budgets[periode_label]


periode_list = [
    hitung_periode(date(2026, 11, 25)),
    hitung_periode(date(2026, 12, 25)),
    hitung_periode(date(2027, 1, 25)),
    hitung_periode(date(2027, 2, 25)),
    hitung_periode(date(2027, 3, 25)),
    "Semua Periode (All)",
]

col_p, col_r = st.columns([4, 1])
with col_p:
    periode_aktif = st.selectbox("Tampilan Periode (Tgl 25 – 24)", periode_list, index=0)
with col_r:
    st.write("")
    if st.button("🔄 Refresh"):
        st.cache_data.clear()
        for k in list(st.session_state.keys()):
            if k.startswith("draft_budget_"):
                del st.session_state[k]
        st.rerun()

is_all_periods = periode_aktif == "Semua Periode (All)"
df_p = df_all.copy() if is_all_periods else df_all[df_all["Periode Siklus Gaji"] == periode_aktif].copy()

is_inc = df_p["Kategori"].isin(["Kerja (pemasukan)", "Return (by investment)"])
income = int(df_p.loc[is_inc, "Nominal"].sum())
spending = int(df_p.loc[~is_inc, "Nominal"].sum())
saldo = income - spending

target_periods = [p for p in periode_list if p != "Semua Periode (All)"]
if is_all_periods:
    plan_total = sum(sum(get_period_plan_map(p).values()) for p in target_periods)
else:
    plan_map_aktif = get_period_plan_map(periode_aktif)
    plan_total = sum(plan_map_aktif.values())

pct_pakai = (spending / plan_total * 100) if plan_total else 0.0

t1, t2, t3, t4 = st.tabs(["✍️ Input", "📊 Dashboard", "⚙️ Atur Budget", "📜 Log"])

with t1:
    with st.form("form_input", clear_on_submit=True):
        tgl_in = st.date_input("Tanggal", value=date.today())
        ket_in = st.text_input("Keterangan / Item", placeholder="misal: jajan kirana, bensin")
        nom_in = st.number_input("Nominal (Rp)", min_value=0, step=1000, value=0)
        kat_in = st.selectbox("Kategori", KATEGORI_LIST, index=0)
        pos_in = st.selectbox("Pos Budget", POS_BUDGET_LIST, index=6)
        pic_in = st.selectbox("Sumber Dana & PIC", SUMBER_PIC_LIST, index=0)
        simpan = st.form_submit_button("💾 Simpan & Update Sheets", type="primary")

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
                if webhook_url:
                    ok, msg = kirim_transaksi_ke_sheets(webhook_url, payload)
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)
                else:
                    new_row = pd.DataFrame([{
                        **payload,
                        "Periode Siklus Gaji": hitung_periode(tgl_in),
                    }])
                    st.session_state.fallback_transaksi = pd.concat(
                        [st.session_state.fallback_transaksi, new_row], ignore_index=True
                    )
                    st.success("Tersimpan ke sesi aktif!")
                    st.rerun()

    st.caption("5 Transaksi Terakhir")
    if not df_all.empty:
        last5 = df_all.tail(5).iloc[::-1][["Tanggal", "Keterangan", "Nominal", "Sumber Dana & PIC"]].copy()
        last5["Nominal"] = last5["Nominal"].apply(format_rp)
        st.dataframe(last5, width="stretch", hide_index=True)

with t2:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Pemasukan", format_rp(income))
    c2.metric("Pengeluaran", format_rp(spending))
    c3.metric("Sisa Saldo", format_rp(saldo))
    c4.metric("% vs Plan", f"{pct_pakai:.1f}%", f"Plan {format_rp(plan_total)}")

    df_exp = df_p[~is_inc].copy()

    if not is_all_periods:
        st.subheader(f"Rencana vs Realisasi ({periode_aktif})")
        pos_rows = []
        for pos_name, _, _, pic_rek in BUDGET_PLAN_DEFAULT:
            plan_val = plan_map_aktif.get(pos_name, 0)
            akt_val = int(df_exp.loc[df_exp["Pos Budget"] == pos_name, "Nominal"].sum())
            sisa_val = plan_val - akt_val
            pos_rows.append({
                "Pos": pos_name,
                "PIC": pic_rek,
                "Plan": format_rp(plan_val),
                "Aktual": format_rp(akt_val),
                "Sisa": format_rp(sisa_val),
            })
        st.dataframe(pd.DataFrame(pos_rows), width="stretch", hide_index=True)
    else:
        st.subheader("Kondisi Keuangan Seluruh Periode")
        if not df_all.empty:
            period_summary = []
            for p_key in target_periods:
                sub = df_all[df_all["Periode Siklus Gaji"] == p_key]
                sub_inc_mask = sub["Kategori"].isin(["Kerja (pemasukan)", "Return (by investment)"])
                inc_p = int(sub.loc[sub_inc_mask, "Nominal"].sum())
                exp_p = int(sub.loc[~sub_inc_mask, "Nominal"].sum())
                plan_p = sum(get_period_plan_map(p_key).values())
                if inc_p > 0 or exp_p > 0 or p_key == hitung_periode(date(2026, 11, 25)):
                    period_summary.append({
                        "Periode": p_key,
                        "Pemasukan": format_rp(inc_p),
                        "Budget Plan": format_rp(plan_p),
                        "Pengeluaran": format_rp(exp_p),
                        "Surplus / Defisit": format_rp(inc_p - exp_p),
                    })
            if period_summary:
                st.dataframe(pd.DataFrame(period_summary), width="stretch", hide_index=True)

    if not df_exp.empty:
        col_g1, col_g2 = st.columns(2)
        with col_g1:
            df_k = df_exp.groupby("Kategori", as_index=False)["Nominal"].sum()
            st.plotly_chart(
                px.pie(df_k, names="Kategori", values="Nominal", hole=0.45, title="Pengeluaran per Kategori"),
                width="stretch",
            )
        with col_g2:
            df_exp["PIC"] = df_exp["Sumber Dana & PIC"].apply(
                lambda s: "Yunita" if "Yunita" in str(s) else ("Teja" if "Teja" in str(s) else "Lainnya")
            )
            df_pic = df_exp.groupby("PIC", as_index=False)["Nominal"].sum()
            st.plotly_chart(
                px.bar(df_pic, x="PIC", y="Nominal", title="Pengeluaran Teja vs Yunita"),
                width="stretch",
            )

with t3:
    st.subheader("Adjust Budget per Periode")
    default_target_idx = target_periods.index(periode_aktif) if periode_aktif in target_periods else 0
    periode_budget_target = st.selectbox(
        "Pilih Periode yang Mau Di-Adjust",
        options=target_periods,
        index=default_target_idx,
        key="select_budget_periode",
    )

    current_map = get_period_plan_map(periode_budget_target)
    state_key = f"draft_budget_{periode_budget_target}"
    if state_key not in st.session_state:
        st.session_state[state_key] = {
            pos_name: int(current_map.get(pos_name, default_nom))
            for pos_name, default_nom, _, _ in BUDGET_PLAN_DEFAULT
        }

    draft_vals = st.session_state[state_key]

    sub_inc = df_all[
        (df_all["Periode Siklus Gaji"] == periode_budget_target)
        & (df_all["Kategori"].isin(["Kerja (pemasukan)", "Return (by investment)"]))
    ]
    gaji_periode = int(sub_inc["Nominal"].sum()) if not sub_inc.empty else 7000000
    total_draft = sum(draft_vals.values())
    selisih_gaji = gaji_periode - total_draft

    m1, m2, m3 = st.columns(3)
    m1.metric("Total Budget Plan", format_rp(total_draft))
    m2.metric("Pemasukan Periode", format_rp(gaji_periode))
    m3.metric(
        "Sisa vs Pemasukan",
        format_rp(selisih_gaji),
        delta_color="normal" if selisih_gaji >= 0 else "inverse",
    )

    st.caption("Geser slider untuk estimasi cepat, atau ketik angka di kolom kanan untuk nominal presisi.")

    for pos_name, default_nom, _, pic_rek in BUDGET_PLAN_DEFAULT:
        val_now = int(draft_vals.get(pos_name, default_nom))
        max_slider = max(2500000, ((val_now // 500000) + 2) * 500000)
        k_s = f"sl_{periode_budget_target}_{pos_name}"
        k_n = f"num_{periode_budget_target}_{pos_name}"

        with st.container(border=True):
            st.markdown(f"**{pos_name}** · *{pic_rek}*")
            col_s, col_n = st.columns([3, 2])

            def _sync_from_slider(p=pos_name, ks=k_s, kn=k_n):
                v = int(st.session_state[ks])
                st.session_state[state_key][p] = v
                st.session_state[kn] = v

            def _sync_from_num(p=pos_name, ks=k_s, kn=k_n, mx=max_slider):
                v = int(st.session_state[kn])
                st.session_state[state_key][p] = v
                if v <= mx:
                    st.session_state[ks] = v

            col_s.slider(
                "Geser",
                min_value=0,
                max_value=max_slider,
                step=25000,
                value=min(val_now, max_slider),
                key=k_s,
                on_change=_sync_from_slider,
                label_visibility="collapsed",
            )
            col_n.number_input(
                "Nominal (Rp)",
                min_value=0,
                step=25000,
                value=val_now,
                key=k_n,
                on_change=_sync_from_num,
                label_visibility="collapsed",
            )

    col_b1, col_b2 = st.columns(2)
    with col_b1:
        if st.button("💾 Simpan Budget Periode Ini", type="primary", key="btn_save_budget"):
            saved_dict = {k: int(v) for k, v in st.session_state[state_key].items()}
            st.session_state.period_budgets[periode_budget_target] = dict(saved_dict)
            ok, msg = simpan_budget_ke_sheets(webhook_url, periode_budget_target, saved_dict)
            if ok:
                st.success(msg)
            else:
                st.warning(msg)
            st.rerun()
    with col_b2:
        if st.button("↩️ Reset ke Default", key="btn_reset_budget"):
            default_map = {pos_name: int(plan_nom) for pos_name, plan_nom, _, _ in BUDGET_PLAN_DEFAULT}
            st.session_state.period_budgets[periode_budget_target] = dict(default_map)
            st.session_state[state_key] = dict(default_map)
            for pos_name, plan_nom, _, _ in BUDGET_PLAN_DEFAULT:
                st.session_state[f"sl_{periode_budget_target}_{pos_name}"] = int(plan_nom)
                st.session_state[f"num_{periode_budget_target}_{pos_name}"] = int(plan_nom)
            ok, msg = simpan_budget_ke_sheets(webhook_url, periode_budget_target, default_map)
            if ok:
                st.success(f"Reset & tersimpan ke Sheets: {periode_budget_target}")
            else:
                st.info(f"Budget {periode_budget_target} dikembalikan ke default.")
            st.rerun()

with t4:
    st.subheader(f"Log Transaksi — {periode_aktif}")
    if df_p.empty:
        st.info("Belum ada transaksi untuk pilihan ini.")
    else:
        disp = df_p[["Tanggal", "Keterangan", "Nominal", "Kategori", "Pos Budget", "Sumber Dana & PIC", "Periode Siklus Gaji"]].copy()
        disp["Nominal"] = disp["Nominal"].apply(format_rp)
        st.dataframe(disp, width="stretch", hide_index=True)
