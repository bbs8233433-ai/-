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
st.markdown('<div translate="no">', unsafe_allow_html=True)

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
        df = pd.read_csv(path, encoding="utf-8-sig", dtype=str, keep_default_na=False)
    except UnicodeDecodeError:
        df = pd.read_csv(path, encoding="cp950", dtype=str, keep_default_na=False)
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


def render_floating_radio(trigger_label, menu_title, options_list, state_key, radio_key, default_value=None):
    """渲染編號下拉選單，並在手機版最佳化觸控高度與字體。"""
    if not options_list:
        return ""

    fallback = default_value if default_value in options_list else options_list[0]
    if state_key not in st.session_state or st.session_state[state_key] not in options_list:
        st.session_state[state_key] = fallback

    current_idx = options_list.index(st.session_state[state_key])
    picked = st.selectbox(
        trigger_label,
        options=options_list,
        index=current_idx,
        key=radio_key,
    )
    st.session_state[state_key] = picked
    return picked


# ------------------------- 頁面樣式 -------------------------
st.markdown(
    """
    <style>
    .block-container {padding-top: 1.5rem; padding-bottom: 2rem;}
    [data-testid="stMetricValue"] {font-size: 1.65rem;}
    @media (max-width: 768px) {
        div[data-testid="stSelectbox"] > div > div {
            min-height: 48px;
            font-size: 1.05rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)
st.title("自動化成本估價系統")
st.caption("材料成本估價｜CSV 資料庫｜Excel 匯出")

df_database = load_database()

# ------------------------- 側邊欄資料庫維護 -------------------------
st.sidebar.title("資料庫管理")
db_option = st.sidebar.radio(
    "管理功能",
    ["查看／編輯資料庫", "新增品項", "匯入更新", "備份與還原"],
)

if db_option == "查看／編輯資料庫":
    st.sidebar.subheader(f"目前共 {len(df_database)} 筆品項")
    edited_db = st.sidebar.data_editor(
        df_database,
        key="db_editor",
        num_rows="dynamic",
        use_container_width=True,
        column_config={
            "單價": st.column_config.NumberColumn("單價", min_value=0, step=1, format="%d"),
        },
    )
    if st.sidebar.button("儲存資料庫修改", type="primary", use_container_width=True):
        cleaned = normalize_database(edited_db)
        duplicates = cleaned[cleaned["物品編號"].ne("") & cleaned["物品編號"].duplicated(keep=False)]
        if not duplicates.empty:
            st.sidebar.error("物品編號有重複，請先修正後再儲存。")
        else:
            save_database(cleaned)
            st.sidebar.success("資料庫已備份並儲存。")
            st.rerun()

elif db_option == "新增品項":
    st.sidebar.subheader("新增材料")
    with st.sidebar.form("add_item_form", clear_on_submit=True):
        code = st.text_input("物品編號")
        name = st.text_input("品名")
        category = st.text_input("類別／品牌")
        unit = st.text_input("單位", value="只")
        price = st.number_input("標準單價（NT$）", min_value=0, value=0, step=1)
        supplier = st.text_input("主要供應商")
        submitted = st.form_submit_button("新增品項", type="primary", use_container_width=True)

    if submitted:
        if not name.strip():
            st.sidebar.error("品名為必填欄位。")
        elif code.strip() and (df_database["物品編號"] == code.strip()).any():
            st.sidebar.error("此物品編號已存在，請確認是否重複。")
        else:
            new_row = pd.DataFrame([{
                "物品編號": code.strip(),
                "品名": name.strip(),
                "類別": category.strip(),
                "單位": unit.strip() or "只",
                "單價": int(price),
                "主要供應商": supplier.strip(),
            }])
            save_database(pd.concat([df_database, new_row], ignore_index=True))
            st.sidebar.success(f"已新增：{name.strip()}")
            st.rerun()

elif db_option == "匯入更新":
    st.sidebar.subheader("匯入 CSV／Excel")
    st.sidebar.caption("檔案必須包含：" + "、".join(COLUMNS))
    uploaded_file = st.sidebar.file_uploader("選擇檔案", type=["csv", "xlsx"])
    import_mode_map = {
        "01. 合併更新（依品名）": "合併更新（依品名）",
        "02. 整份覆蓋": "整份覆蓋",
    }
    selected_import_label = st.sidebar.radio("匯入方式", list(import_mode_map.keys()))
    import_mode = import_mode_map[selected_import_label]

    if uploaded_file is not None:
        try:
            if uploaded_file.name.lower().endswith(".csv"):
                try:
                    imported = pd.read_csv(uploaded_file, encoding="utf-8-sig", dtype=str)
                except UnicodeDecodeError:
                    uploaded_file.seek(0)
                    imported = pd.read_csv(uploaded_file, encoding="cp950", dtype=str)
            else:
                imported = pd.read_excel(uploaded_file, dtype=str)

            missing = [col for col in COLUMNS if col not in imported.columns]
            if missing:
                st.sidebar.error("缺少欄位：" + "、".join(missing))
            else:
                imported = normalize_database(imported[COLUMNS])
                imported = imported[imported["品名"].ne("")]
                st.sidebar.write(f"讀取到 {len(imported)} 筆有效資料。")
                if st.sidebar.button("確認匯入資料庫", type="primary", use_container_width=True):
                    if import_mode == "整份覆蓋":
                        final_df = imported
                    else:
                        base = df_database.copy()
                        for _, row in imported.iterrows():
                            matches = base.index[base["品名"] == row["品名"]].tolist()
                            if matches:
                                base.loc[matches, COLUMNS] = row[COLUMNS].values
                            else:
                                base = pd.concat([base, pd.DataFrame([row])], ignore_index=True)
                        final_df = base
                    duplicate_codes = final_df[
                        final_df["物品編號"].ne("") & final_df["物品編號"].duplicated(keep=False)
                    ]
                    if not duplicate_codes.empty:
                        st.sidebar.error("匯入後物品編號重複，請修正來源檔再匯入。")
                    else:
                        save_database(final_df)
                        st.sidebar.success(f"匯入完成，共 {len(final_df)} 筆資料。")
                        st.rerun()
        except Exception as exc:
            st.sidebar.error(f"讀取或匯入失敗：{exc}")

elif db_option == "備份與還原":
    st.sidebar.subheader("備份管理")
    if st.sidebar.button("立即建立手動備份", use_container_width=True):
        path = backup_database()
        if path:
            st.sidebar.success(f"備份完成：{os.path.basename(path)}")
        else:
            st.sidebar.info("目前資料庫尚不存在，無需備份。")

    os.makedirs(BACKUP_DIR, exist_ok=True)
    backup_files = sorted(
        [f for f in os.listdir(BACKUP_DIR) if f.startswith("database_") and f.endswith(".csv")],
        reverse=True,
    )
    if backup_files:
        backup_map = {f"{idx:02d}. {fname}": fname for idx, fname in enumerate(backup_files, start=1)}
        selected_backup_label = st.sidebar.selectbox("選擇備份檔", list(backup_map.keys()))
        selected_backup = backup_map[selected_backup_label]
        confirm_restore = st.sidebar.checkbox("我確認要以此備份取代目前資料庫")
        if st.sidebar.button("還原選定備份", disabled=not confirm_restore, type="primary", use_container_width=True):
            backup_database()
            shutil.copy2(os.path.join(BACKUP_DIR, selected_backup), DB_FILE)
            st.sidebar.success(f"已還原：{selected_backup}")
            st.rerun()
    else:
        st.sidebar.info("目前沒有備份紀錄。")

# ------------------------- 報價單主畫面 -------------------------
st.header("報價估價單製作")

if "cart" not in st.session_state:
    st.session_state.cart = []
if "selected_items" not in st.session_state:
    st.session_state.selected_items = []

companies = load_companies()
company_map = {"00. 手動輸入新客戶": ""}
for idx, comp in enumerate(companies, start=1):
    company_map[f"{idx:02d}. {comp}"] = comp
company_labels = list(company_map.keys())

company_col1, company_col2 = st.columns([1, 2])
with company_col1:
    picked_company_label = render_floating_radio(
        trigger_label="歷史公司快速帶入",
        menu_title="請選擇歷史公司",
        options=company_labels,
        state_key="selected_company_label_state",
        radio_key="company_selector",
        default_value="00. 手動輸入新客戶",
    )
    selected_company = company_map.get(picked_company_label, "")
with company_col2:
    if "company_name" not in st.session_state:
        st.session_state.company_name = selected_company
    elif selected_company != st.session_state.get("last_selected_company", ""):
        st.session_state.company_name = selected_company
    st.session_state.last_selected_company = selected_company
    company_name = st.text_input("客戶／公司名稱", key="company_name")

st.divider()
st.subheader("1. 搜尋並加入報價項目")

categories = sorted([x for x in df_database["類別"].dropna().astype(str).str.strip().unique() if x])
cat_map = {"00. 全部類別": "全部類別"}
for idx, cat in enumerate(categories, start=1):
    cat_map[f"{idx:02d}. {cat}"] = cat
cat_labels = list(cat_map.keys())

filter_col1, filter_col2 = st.columns([1, 2])
with filter_col1:
    picked_cat_label = render_floating_radio(
        trigger_label="依類別篩選",
        menu_title="請選擇類別",
        options=cat_labels,
        state_key="selected_cat_label_state",
        radio_key="category_selector",
        default_value="00. 全部類別",
    )
    selected_category = cat_map.get(picked_cat_label, "全部類別")
with filter_col2:
    keyword = st.text_input("搜尋品名、編號、類別或供應商", placeholder="例如：士林、和泉、PLC、三雨")

filtered = df_database.copy()
if selected_category != "全部類別":
    filtered = filtered[filtered["類別"] == selected_category]
if keyword.strip():
    key = keyword.strip().casefold()
    search_columns = ["物品編號", "品名", "類別", "主要供應商"]
    mask = pd.Series(False, index=filtered.index)
    for col in search_columns:
        mask |= filtered[col].astype(str).str.casefold().str.contains(key, na=False, regex=False)
    filtered = filtered[mask]

sorted_filtered = filtered.sort_values("品名").drop_duplicates(subset=["品名"]).reset_index(drop=True)
item_label_map = {
    f"{idx + 1:02d}. {row['品名']}": row["品名"]
    for idx, row in sorted_filtered.iterrows()
}

st.multiselect(
    "勾選要加入的材料（可多選）",
    options=list(item_label_map.keys()),
    key="selected_items",
    placeholder="輸入編號或關鍵字搜尋材料",
)


def add_selected_items():
    selected_labels = st.session_state.get("selected_items", [])
    if not selected_labels:
        st.session_state.notice = ("warning", "請先選擇至少一個品項。")
        return

    existing = {item["品名"] for item in st.session_state.cart}
    added, skipped = 0, 0
    for label in selected_labels:
        item_name = item_label_map.get(label, label)
        if item_name in existing:
            skipped += 1
            continue
