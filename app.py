import os
import shutil
import tempfile
from datetime import datetime
from io import BytesIO

import pandas as pd
import streamlit as st
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

# ============================================================
# 成本估價系統（CSV 版本）
# 安裝：pip install streamlit pandas openpyxl
# 執行：streamlit run app.py
# ============================================================

st.set_page_config(page_title="成本估價系統", layout="wide")

DB_FILE = "database.csv"
COMPANY_FILE = "companies.csv"
BACKUP_DIR = "backups"
MAX_BACKUPS = 10

COLUMNS = ["物品編號", "品名", "類別", "單位", "單價", "主要供應商"]

INITIAL_DATA = [
    ["BHA32C20", "士林回路保護器2P20A 380V/6KA", "2P-20A", "只", 226, "三雨水電材料有限公司"],
    ["BHA32C05", "士林回路保護器2P5A 380V/6KA", "2P-5A", "只", 249, "三雨水電材料有限公司"],
    ["BHA32C63", "士林回路保護器2P63A 380V/6KA", "2P-63A", "只", 314, "三雨水電材料有限公司"],
    ["BHA33C10", "士林回路保護器3P10A 380V/6KA", "3P-10A", "只", 345, "三雨水電材料有限公司"],
    ["BHA33C16", "士林回路保護器3P16A 380V/6KA", "3P-16A", "只", 345, "三雨水電材料有限公司"],
    ["BHA33C50", "士林回路保護器3P50A 380V/6KA", "3P-50A", "只", 488, "三雨水電材料有限公司"],
    ["B1Z-10MR", "永宏PLC-10點(價格暫定)", "PLC", "只", 2000, "巨曜"],
    ["FBS-24MAR2-AC", "永宏PLC-24點", "PLC", "只", 3410, "巨曜"],
    ["H3M-B 220V 3S-30M", "士研多段式限時繼電器 220V", "士研電機/限時繼電器", "只", 250, "三雨水電材料有限公司"],
    ["JJB1-303015-1.0ST", "白鐵明箱300*300*150 厚1.0 ST底", "白鐵箱", "只", 1300, "三雨水電材料有限公司"],
    ["JJB1-363615-1.0ST訂", "白鐵明箱360*360*150 厚1.0 ST底", "白鐵箱", "只", 2200, "三雨水電材料有限公司"],
    ["CU-10/4P 220V4大A", "東元電熱專用接觸器220V4大A 25A", "東元電機/電磁接觸器", "只", 210, "三雨水電材料有限公司"],
    ["TN2BHR-1B", "天德連續按鈕-紅-1B", "急停扭", "只", 100, "三雨水電材料有限公司"],
    ["YW1B-V4E01R", "和泉連鎖押扣-1B-紅", "急停扭", "只", 120, "三雨水電材料有限公司"],
    ["TN2-EBS", "連瑣式窄版護座-黃色", "急停防護蓋", "只", 70, "三雨水電材料有限公司"],
    ["LSED-M3YN", "和泉LED 燈泡 AC/DC230/240 黃", "指示燈", "只", 42, "三雨水電材料有限公司"],
    ["YW1P-2EQ0Y", "和泉22半球形指示燈座無燈泡 黃", "指示燈座", "只", 36, "三雨水電材料有限公司"],
    ["YW1B-M1E01R", "和泉平頭押扣-1B-紅", "按鈕(紅)", "只", 55, "三雨水電材料有限公司"],
    ["YW1B-M1E10G", "和泉平頭押扣-1A-綠", "按鈕(綠)", "只", 55, "三雨水電材料有限公司"],
    ["TN2-B1", "單孔開關盒", "按鈕盒", "只", 78, "三雨水電材料有限公司"],
    ["JJA1-242415-1.2T", "鐵明箱240*240*150 厚1.2mm 鐵底", "烤漆箱", "只", 650, "三雨水電材料有限公司"],
    ["JJA1-363615-1.2T", "鐵明箱360*360*150 厚1.2mm 鐵底", "烤漆箱", "只", 700, "三雨水電材料有限公司"],
    ["JJA1-454517-1.2T", "鐵明箱450*450*180 厚1.2mm 鐵底", "烤漆箱", "只", 1000, "三雨水電材料有限公司"],
    ["JJA1-604517-1.2T", "鐵明箱600*450*170 厚1.2mm 鐵底", "烤漆箱", "只", 1600, "三雨水電材料有限公司"],
    ["JJA1-705016-1.2T", "鐵明箱700*500*160 厚1.2mm 鐵底", "烤漆箱", "只", 3100, "三雨水電材料有限公司"],
    ["QCE-3P50A", "東元無熔絲3P50A", "無熔絲開關", "只", 334, "三雨水電材料有限公司"],
    ["MW-HDR-30-24 1.5A", "明緯軌道式電源供應器 30w 24V", "電源供應器 30w", "只", 350, "三雨水電材料有限公司"],
    ["LED-S9-220-Y", "卡式燈泡LED AC/220V", "燈泡 220V", "只", 35, "三雨水電材料有限公司"],
    ["TN2SS4B-1AA", "天德選擇三段 1A-0-1A黑", "選擇開關", "只", 96, "三雨水電材料有限公司"],
    ["YW1S-2E10", "和泉選擇開關二段 1A", "選擇開關", "只", 57, "三雨水電材料有限公司"],
    ["RJ2S-CL A220", "和泉薄型繼電器 2P AC220V", "繼電器 220V", "只", 90, "三雨水電材料有限公司"],
    ["RJ2S-CL D24", "和泉薄型繼電器 2P DC24V", "繼電器 24V", "只", 90, "三雨水電材料有限公司"],
    ["SJ2S-05BS", "和泉薄型繼電器座 2P", "繼電器座", "只", 50, "三雨水電材料有限公司"],
    ["EP", "變壓器1Φ5A 380V 轉 220V", "變壓器", "台", 1995, "利能電機"],
]


def safe_read_csv(path, columns=None):
    """以 UTF-8-SIG 讀取 CSV，並兼容舊檔案。"""
    if not os.path.exists(path):
        return pd.DataFrame(columns=columns or [])
    try:
        df = pd.read_csv(path, encoding="utf-8-sig", dtype=str, keep_default_na=False).fillna("")
    except UnicodeDecodeError:
        df = pd.read_csv(path, encoding="cp950", dtype=str, keep_default_na=False).fillna("")
    if columns:
        for col in columns:
            if col not in df.columns:
                df[col] = ""
        df = df[columns]
    return df


def atomic_write_csv(df, path):
    """先寫暫存檔，再取代正式檔，降低寫檔中斷造成資料損壞的風險。"""
    folder = os.path.dirname(os.path.abspath(path))
    os.makedirs(folder, exist_ok=True)
    fd, temp_path = tempfile.mkstemp(prefix="tmp_", suffix=".csv", dir=folder)
    os.close(fd)
    try:
        df.to_csv(temp_path, index=False, encoding="utf-8-sig")
        os.replace(temp_path, path)
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)


def normalize_database(df):
    df = df.copy()
    for col in COLUMNS:
        if col not in df.columns:
            df[col] = ""
    df = df[COLUMNS]
    for col in ["物品編號", "品名", "類別", "單位", "主要供應商"]:
        df[col] = df[col].fillna("").astype(str).str.strip()
    df["單價"] = pd.to_numeric(df["單價"], errors="coerce").fillna(0).clip(lower=0).round().astype(int)
    return df.reset_index(drop=True)


def load_database():
    if not os.path.exists(DB_FILE):
        initial_df = pd.DataFrame(INITIAL_DATA, columns=COLUMNS)
        atomic_write_csv(initial_df, DB_FILE)
    return normalize_database(safe_read_csv(DB_FILE, COLUMNS))


def backup_database():
    if not os.path.exists(DB_FILE):
        return None
    os.makedirs(BACKUP_DIR, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    backup_path = os.path.join(BACKUP_DIR, f"database_{timestamp}.csv")
    shutil.copy2(DB_FILE, backup_path)

    backups = sorted(
        [f for f in os.listdir(BACKUP_DIR) if f.startswith("database_") and f.endswith(".csv")],
        reverse=True,
    )
    for old_file in backups[MAX_BACKUPS:]:
        try:
            os.remove(os.path.join(BACKUP_DIR, old_file))
        except OSError:
            pass
    return backup_path


def save_database(df, create_backup=True):
    clean_df = normalize_database(df)
    if create_backup and os.path.exists(DB_FILE):
        backup_database()
    atomic_write_csv(clean_df, DB_FILE)


def load_companies():
    df = safe_read_csv(COMPANY_FILE, ["公司名稱"])
    names = [str(x).strip() for x in df["公司名稱"].tolist() if str(x).strip()]
    return sorted(set(names))


def save_company_name(name):
    name = str(name).strip()
    if not name:
        return
    names = set(load_companies())
    if name not in names:
        names.add(name)
        atomic_write_csv(pd.DataFrame({"公司名稱": sorted(names)}), COMPANY_FILE)


def money(value):
    return f"${int(value):,}"


# ------------------------- 頁面樣式 -------------------------
st.markdown(
    """
    <style>
    .block-container {padding-top: 1.5rem; padding-bottom: 2rem;}
    [data-testid="stMetricValue"] {font-size: 1.65rem;}
    div[data-testid="stDialog"] {width: min(94vw, 760px) !important;}
    div[data-testid="stDialog"] button {min-height: 44px;}
    @media (max-width: 768px) {
        div[data-testid="stDialog"] {width: 96vw !important;}
        div[data-testid="stDialog"] [data-testid="stVerticalBlock"] {gap: 0.65rem;}
        div[data-testid="stDialog"] label {font-size: 1rem;}
    }

    /* 下拉選單浮層：桌機與手機共用 */
    div[data-baseweb="popover"] {
        z-index: 2147483000 !important;
        border-radius: 12px !important;
        border: 1px solid rgba(160, 160, 160, 0.45) !important;
        box-shadow: 0 12px 32px rgba(0, 0, 0, 0.45) !important;
        max-width: calc(100vw - 24px) !important;
    }
    div[data-baseweb="popover"] [data-baseweb="menu"],
    div[data-baseweb="menu"] {
        max-height: 45vh !important;
        overflow
