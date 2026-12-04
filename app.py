import json
import os
import shutil
from datetime import datetime
from io import BytesIO
import pandas as pd
import streamlit as st

st.set_page_config(page_title="成本估價系統", layout="wide")
st.markdown('<div translate="no">', unsafe_allow_html=True)
st.title("自動化成本估價系統")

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


def load_database():
    if not os.path.exists(DB_FILE):
        df_init = pd.DataFrame(INITIAL_DATA, columns=COLUMNS)
        df_init.to_csv(DB_FILE, index=False, encoding="utf-8-sig")
    df = pd.read_csv(DB_FILE)
    for col in COLUMNS:
        if col not in df.columns:
            df[col] = ""
    df["單價"] = pd.to_numeric(df["單價"], errors="coerce").fillna(0).astype(int)
    return df[COLUMNS]


def backup_database():
    if not os.path.exists(DB_FILE):
        return
    os.makedirs(BACKUP_DIR, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    backup_path = os.path.join(BACKUP_DIR, f"database_{ts}.csv")
    shutil.copy2(DB_FILE, backup_path)

    files = sorted(
        [f for f in os.listdir(BACKUP_DIR) if f.startswith("database_") and f.endswith(".csv")],
        reverse=True,
    )
    for old_file in files[MAX_BACKUPS:]:
        try:
            os.remove(os.path.join(BACKUP_DIR, old_file))
        except OSError:
            pass


def save_database(df, create_backup=True):
    if create_backup:
        backup_database()
    clean_df = df[COLUMNS].copy()
    clean_df["單價"] = pd.to_numeric(clean_df["單價"], errors="coerce").fillna(0).astype(int)
    clean_df.to_csv(DB_FILE, index=False, encoding="utf-8-sig")


def load_companies():
    if not os.path.exists(COMPANY_FILE):
        pd.DataFrame(columns=["公司名稱"]).to_csv(COMPANY_FILE, index=False, encoding="utf-8-sig")
        return []
    df_c = pd.read_csv(COMPANY_FILE)
    if "公司名稱" not in df_c.columns:
        return []
    names = [str(x).strip() for x in df_c["公司名稱"].dropna().tolist() if str(x).strip()]
    return sorted(list(dict.fromkeys(names)))


def save_company_name(name):
    clean_name = str(name).strip()
    if not clean_name:
        return
    existing = load_companies()
    if clean_name not in existing:
        existing.append(clean_name)
        pd.DataFrame({"公司名稱": sorted(existing)}).to_csv(COMPANY_FILE, index=False, encoding="utf-8-sig")


df_database = load_database()

# 側邊欄：主資料庫管理
st.sidebar.header("主資料庫維護")
db_option = st.sidebar.radio("選擇操作", ["查看/編輯資料庫", "新增品項", "匯入更新", "備份與還原"])

if db_option == "查看/編輯資料庫":
    st.sidebar.subheader("當前品項資料庫")
    edited_db = st.sidebar.data_editor(df_database, num_rows="dynamic", key="db_editor")
    if not edited_db.equals(df_database):
        save_database(edited_db, create_backup=True)
        st.sidebar.success("資料庫已自動備份並儲存修改！")
        st.rerun()

elif db_option == "新增品項":
    st.sidebar.subheader("新增品項至資料庫")
    with st.sidebar.form("add_item_form"):
        code = st.text_input("物品編號")
        name = st.text_input("品名")
        category = st.text_input("品牌/類別")
        unit = st.text_input("單位", value="只")
        price = st.number_input("標準單價 (NT$)", min_value=0, value=None, placeholder="請輸入單價")
        supplier = st.text_input("主要供應商")
        submit = st.form_submit_button("新增品項")

        if submit and name.strip():
            actual_price = int(price) if price is not None else 0
            new_row = pd.DataFrame([{
                "物品編號": code.strip(),
                "品名": name.strip(),
                "類別": category.strip(),
                "單位": unit.strip() or "只",
                "單價": actual_price,
                "主要供應商": supplier.strip(),
            }])
            save_database(df_database, create_backup=True)
            updated_db = pd.concat([df_database, new_row], ignore_index=True)
            updated_db.to_csv(DB_FILE, index=False, encoding="utf-8-sig")
            st.sidebar.success(f"已備份並新增品項：{name.strip()}")
            st.rerun()

elif db_option == "匯入更新":
    st.sidebar.subheader("上傳 CSV 或 Excel 更新資料庫")
    st.sidebar.caption("需包含欄位：物品編號、品名、類別、單位、單價、主要供應商")
    uploaded_file = st.sidebar.file_uploader("選擇檔案", type=["csv", "xlsx"])
    import_mode = st.sidebar.radio("更新方式", ["合併更新（依品名更新/新增）", "整份覆蓋"])

    if uploaded_file is not None:
        try:
            if uploaded_file.name.lower().endswith(".csv"):
                imp_df = pd.read_csv(uploaded_file)
            else:
                imp_df = pd.read_excel(uploaded_file)

            missing_cols = [c for c in COLUMNS if c not in imp_df.columns]
            if missing_cols:
                st.sidebar.error(f"缺少必要欄位：{', '.join(missing_cols)}")
            else:
                imp_df = imp_df[COLUMNS].copy()
                imp_df["品名"] = imp_df["品名"].astype(str).str.strip()
                imp_df = imp_df[imp_df["品名"] != ""]
                imp_df["單價"] = pd.to_numeric(imp_df["單價"], errors="coerce").fillna(0).astype(int)

                if st.sidebar.button("確認匯入資料庫"):
                    save_database(df_database, create_backup=True)
                    if import_mode == "整份覆蓋":
                        final_db = imp_df.reset_index(drop=True)
                    else:
                        base_df = df_database.copy()
                        base_df["品名"] = base_df["品名"].astype(str).str.strip()
                        for _, row in imp_df.iterrows():
                            mask = base_df["品名"] == row["品名"]
                            if mask.any():
                                for c in COLUMNS:
                                    base_df.loc[mask, c] = row[c]
                            else:
                                base_df = pd.concat([base_df, pd.DataFrame([row])], ignore_index=True)
                        final_db = base_df.reset_index(drop=True)

                    final_db.to_csv(DB_FILE, index=False, encoding="utf-8-sig")
                    st.sidebar.success(f"已備份舊檔並匯入 {len(imp_df)} 筆資料！")
                    st.rerun()
        except Exception as e:
            st.sidebar.error(f"讀取檔案失敗：{e}")

elif db_option == "備份與還原":
    st.sidebar.subheader("資料庫備份紀錄")
    if st.sidebar.button("立即建立手動備份"):
        backup_database()
        st.sidebar.success("已建立最新備份！")
        st.rerun()

    os.makedirs(BACKUP_DIR, exist_ok=True)
    backup_files = sorted(
        [f for f in os.listdir(BACKUP_DIR) if f.startswith("database_") and f.endswith(".csv")],
        reverse=True,
    )
    if backup_files:
        selected_backup = st.sidebar.selectbox("選擇要還原的備份檔", options=backup_files)
        if st.sidebar.button("還原此備份"):
            backup_database()
            shutil.copy2(os.path.join(BACKUP_DIR, selected_backup), DB_FILE)
            st.sidebar.success(f"已還原至：{selected_backup}")
            st.rerun()
    else:
        st.sidebar.info("目前尚無備份紀錄。")

# 主畫面：報價估價單製作
st.header("報價估價單製作")

saved_companies = load_companies()
col_c1, col_c2 = st.columns([1, 2])
with col_c1:
    picked_company = st.selectbox("歷史公司快速帶入：", options=[""] + saved_companies)
with col_c2:
    default_company = picked_company if picked_company else st.session_state.get("company_name_input", "")
    company_name = st.text_input("公司名稱：", value=default_company, key="company_name_input")

if "cart" not in st.session_state:
    st.session_state.cart = []

if "status_msg" in st.session_state and st.session_state.status_msg:
    msg_type, msg_text = st.session_state.status_msg
    if msg_type == "success":
        st.success(msg_text)
    elif msg_type == "warning":
        st.warning(msg_text)
    st.session_state.status_msg = None

st.subheader("1. 勾選新增報價項目")

categories = sorted([str(x).strip() for x in df_database["類別"].dropna().unique() if str(x).strip()])
col_f1, col_f2 = st.columns([1, 2])
with col_f1:
    selected_category = st.selectbox("依品牌/類別篩選：", options=["全部類別"] + categories)
with col_f2:
    keyword = st.text_input("關鍵字快速搜尋品名或編號：", value="", placeholder="例如：士林、和泉、PLC、350")

filtered_db = df_database.copy()
if selected_category != "全部類別":
    filtered_db = filtered_db[filtered_db["類別"].astype(str).str.strip() == selected_category]

if keyword.strip():
    kw = keyword.strip().lower()
    mask = (
        filtered_db["品名"].astype(str).str.lower().str.contains(kw, na=False)
        | filtered_db["物品編號"].astype(str).str.lower().str.contains(kw, na=False)
        | filtered_db["類別"].astype(str).str.lower().str.contains(kw, na=False)
    )
    filtered_db = filtered_db[mask]

item_options = list(filtered_db.sort_values(by="品名", ascending=True)["品名"].unique())

st.multiselect(
    "請勾選或搜尋要新增的品名（可多選）：",
    options=item_options,
    key="selected_items_key",
)


def add_to_cart_callback():
    current_selection = st.session_state.get("selected_items_key", [])
    if not current_selection:
        st.session_state.status_msg = ("warning", "請先勾選至少一個品名！")
        return

    if company_name and company_name.strip():
        save_company_name(company_name.strip())

    existing_names = {cart_item["品名"] for cart_item in st.session_state.cart}
    added_count = 0
    skipped_count = 0

    for item in current_selection:
        if item in existing_names:
            skipped_count += 1
            continue
        db_match = df_database[df_database["品名"] == item].iloc[0]
        unit_price = int(db_match["單價"])
        new_item = {
            "品名": item,
            "物品編號": db_match["物品編號"],
            "品牌/類別": db_match["類別"],
            "單位": db_match["單位"],
            "數量": 1,
            "標準單價 (NT$)": unit_price,
            "小計金額 (NT$)": unit_price,
            "備註說明": "",
        }
        st.session_state.cart.append(new_item)
        existing_names.add(item)
        added_count += 1

    if st.session_state.cart:
        cart_tmp = pd.DataFrame(st.session_state.cart).sort_values(by="品名", ascending=True)
        st.session_state.cart = cart_tmp.to_dict("records")

    st.session_state.selected_items_key = []
    if skipped_count > 0:
        st.session_state.status_msg = (
            "success",
            f"新增 {added_count} 個新品項，已略過 {skipped_count} 個重複品項。",
        )
    else:
        st.session_state.status_msg = ("success", f"成功加入 {added_count} 個新品項並完成排序！")


st.button("+ 將勾選項目加入報價單", on_click=add_to_cart_callback)

st.subheader("2. 估價單明細")
if st.session_state.cart:
    with st.expander("批次調整標準單價"):
        col_b1, col_b2, col_b3 = st.columns([1.5, 1.5, 1])
        with col_b1:
            adj_mode = st.selectbox("調整方式", ["依百分比調整 (%)", "依固定金額加減 (NT$)"])
        with col_b2:
            if adj_mode == "依百分比調整 (%)":
                adj_val = st.number_input("調整幅度（例如加 10% 輸入 10，降 5% 輸入 -5）", value=0.0, step=1.0)
            else:
                adj_val = st.number_input("加減金額（例如每筆加 50 輸入 50）", value=0, step=10)
        with col_b3:
            st.write("")
            st.write("")
            if st.button("套用至明細"):
                updated_items = []
                for row in st.session_state.cart:
                    base_price = int(row.get("標準單價 (NT$)", 0))
                    qty = int(row.get("數量", 1))
                    if adj_mode == "依百分比調整 (%)":
                        new_price = int(round(base_price * (1.0 + float(adj_val) / 100.0)))
                    else:
                        new_price = int(round(base_price + float(adj_val)))
                    new_price = max(0, new_price)
                    new_row = dict(row)
                    new_row["標準單價 (NT$)"] = new_price
                    new_row["小計金額 (NT$)"] = qty * new_price
                    updated_items.append(new_row)
                st.session_state.cart = updated_items
                st.session_state.status_msg = ("success", "已批次更新明細單價與小計！")
                st.rerun()

    cart_df = pd.DataFrame(st.session_state.cart).sort_values(by="品名", ascending=True)

    edited_cart = st.data_editor(
        cart_df,
        column_config={
            "數量": st.column_config.NumberColumn("數量", min_value=1, step=1, required=True),
            "小計金額 (NT$)": st.column_config.NumberColumn("小計金額 (NT$)", disabled=True),
        },
        disabled=["品名", "物品編號", "品牌/類別", "單位", "標準單價 (NT$)"],
        num_rows="dynamic",
        key="cart_editor",
    )

    edited_cart["數量"] = pd.to_numeric(edited_cart["數量"], errors="coerce").fillna(1).astype(int)
    edited_cart["標準單價 (NT$)"] = pd.to_numeric(edited_cart["標準單價 (NT$)"], errors="coerce").fillna(0).astype(int)
    edited_cart["小計金額 (NT$)"] = edited_cart["數量"] * edited_cart["標準單價 (NT$)"]
    edited_cart = edited_cart.sort_values(by="品名", ascending=True)

    updated_cart_list = edited_cart.to_dict("records")
    if updated_cart_list != st.session_state.cart:
        st.session_state.cart = updated_cart_list
        st.rerun()

    total_amount = edited_cart["小計金額 (NT$)"].sum()
    item_count = len(edited_cart)

    col_a, col_b = st.columns(2)
    col_a.metric("填報品項筆數", f"{item_count} 筆")
    col_b.metric("報價總金額 (NT$)", f"${total_amount:,.0f}")

    col_dl1, col_dl2 = st.columns(2)
    if col_dl1.button("清空報價單"):
        st.session_state.cart = []
        st.session_state.selected_items_key = []
        st.rerun()

    if company_name and company_name.strip():
        save_company_name(company_name.strip())

    today_str = datetime.now().strftime("%Y%m%d")
    name_suffix = company_name.strip() if company_name and company_name.strip() else "估價單"
    export_filename = f"{today_str}-{name_suffix}_成本.xlsx"

    total_row = pd.DataFrame([{
        "品名": "總計",
        "物品編號": "",
        "品牌/類別": "",
        "單位": "",
        "數量": "",
        "標準單價 (NT$)": "",
        "小計金額 (NT$)": total_amount,
        "備註說明": "",
    }])
    export_df = pd.concat([edited_cart, total_row], ignore_index=True)

    excel_buffer = BytesIO()
    with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
        export_df.to_excel(writer, index=False, sheet_name="成本估價明細")

    col_dl2.download_button(
        label="下載報價單 (Excel)",
        data=excel_buffer.getvalue(),
        file_name=export_filename,
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
sorted_df = filtered_db.sort_values(by="品名", ascending=True).reset_index(drop=True)
option_map = {
    f"{idx + 1:02d}. {row['品名']}（{row['類別']}）": row["品名"]
    for idx, row in sorted_df.iterrows()
}

st.multiselect(
    "請勾選或搜尋要新增的品名（可多選）：",
    options=list(option_map.keys()),
    key="selected_items_key",
)
