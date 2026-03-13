import streamlit as st
import io
import csv
import json
import pandas as pd
from PIL import Image
from converter import TerrariaConverter

# ==========================================
# ページ設定 (サイトのタイトル・アイコン・メニュー等の設定)
# ==========================================
st.set_page_config(
    page_title="テラリア ドット絵メーカー | Terraria Pixel Art Maker",
    page_icon="⛏️",
    layout="centered",
    initial_sidebar_state="expanded",
    menu_items={
        "Get Help": "https://github.com/jam648/Terraria-PixelArt-Maker",
        "Report a bug": "https://github.com/jam648/Terraria-PixelArt-Maker/issues",
        "About": """
        ### ⛏️ Terraria Pixel Art Maker
        画像をアップロードするだけで、テラリアのブロックを使ったドット絵の設計図を自動生成するWebアプリです。

        * 開発者: jam648
        * バージョン: 1.0.1
        """,
    },
)

# --- 検索(SEO)用のメタタグ ---
st.markdown(
    """
    <style>
        /* UIの微調整用のCSS */
    </style>
""",
    unsafe_allow_html=True,
)

# --- 言語設定 ---
lang = st.sidebar.radio("🌐 Language / 言語", ["日本語", "English"])

# 翻訳辞書
t = {
    "日本語": {
        "title": "⛏️ テラリア ドット絵メーカー",
        "desc": "画像をアップロードすると、テラリアのブロックを使った設計図を自動生成します！",
        "settings": "⚙️ 変換設定",
        "width": "横幅 (ブロック数)",
        "max_colors": "最大色数",
        "dither": "ぼかし(ディザリング)を使用",
        "support": "開発を支援・参加する",
        "coffee": "ツールを気に入っていただけたら、コーヒー1杯のご支援をいただけると開発の励みになります！☕",
        "kofi_btn": "☕ Ko-fi で支援する",
        "github_desc": "新ブロックの追加やバグ報告はGitHubからお願いします！",
        "github_btn": "GitHub リポジトリを見る",
        "tab1": "🛠️ 変換ツール",
        "tab2": "🧱 登録ブロック一覧",
        "tab3": "📖 使い方・Q&A",
        "upload": "画像を選択してください (PNG/JPG)",
        "run_btn": "設計図を作成する",
        "running": "ブロックに変換中...",
        "success": "変換が完了しました！",
        "preview": "🎨 完成予想図",
        "blueprint": "📐 設計図 (グリッド＋番号) を見る",
        "blueprint_desc": "拡大して確認してください。画像として保存も可能です。",
        "blocklist": "📦 必要なブロック一覧 を見る",
        "download": "💾 データのダウンロード",
        "dl_preview": "🖼️ プレビュー画像 (.png)",
        "dl_blueprint": "📐 設計図画像 (.png)",
        "dl_csv": "🤖 建築用データ (.csv)",
        "dl_list": "📋 使用ブロック一覧 (.csv)",
    },
    "English": {
        "title": "⛏️ Terraria Pixel Art Maker",
        "desc": "Upload an image to automatically generate a Terraria block blueprint!",
        "settings": "⚙️ Settings",
        "width": "Width (Blocks)",
        "max_colors": "Max Colors",
        "dither": "Use Dithering",
        "support": "Support & Contribute",
        "coffee": "If you like this tool, buy me a coffee! It really helps the development. ☕",
        "kofi_btn": "☕ Support on Ko-fi",
        "github_desc": "Please report bugs or add new blocks via GitHub!",
        "github_btn": "View on GitHub",
        "tab1": "🛠️ Generator",
        "tab2": "🧱 Block Palette",
        "tab3": "📖 Help & FAQ",
        "upload": "Choose an image (PNG/JPG)",
        "run_btn": "Generate Blueprint",
        "running": "Converting...",
        "success": "Conversion Complete!",
        "preview": "🎨 Preview",
        "blueprint": "📐 View Blueprint (Grid + Numbers)",
        "blueprint_desc": "Zoom in to see the details. You can save this image.",
        "blocklist": "📦 View Required Blocks",
        "download": "💾 Download Data",
        "dl_preview": "🖼️ Preview (.png)",
        "dl_blueprint": "📐 Blueprint (.png)",
        "dl_csv": "🤖 Grid Data (.csv)",
        "dl_list": "📋 Block List (.csv)",
    },
}

_ = t[lang]

# --- サイドバー ---
st.sidebar.title(_["settings"])
target_width = st.sidebar.slider(
    _["width"], min_value=10, max_value=300, value=100, step=10
)
max_colors = st.sidebar.number_input(
    _["max_colors"], min_value=1, max_value=190, value=40
)
use_dithering = st.sidebar.checkbox(_["dither"], value=True)

st.sidebar.divider()

st.sidebar.subheader(_["support"])
st.sidebar.markdown(_["coffee"])
st.sidebar.link_button(
    _["kofi_btn"], "https://ko-fi.com/jam648", use_container_width=True
)

st.sidebar.markdown(_["github_desc"])
st.sidebar.link_button(
    _["github_btn"],
    "https://github.com/jam648/Terraria-PixelArt-Maker",
    use_container_width=True,
)

# --- メイン画面 ---
st.title(_["title"])
st.write(_["desc"])

tab_tool, tab_palette, tab_help = st.tabs([_["tab1"], _["tab2"], _["tab3"]])

# ==========================================
# セッションステートの初期化（データ消失防止策）
# ==========================================
if "conversion_result" not in st.session_state:
    st.session_state.conversion_result = None
if "last_uploaded_file" not in st.session_state:
    st.session_state.last_uploaded_file = None

# ==========================================
# タブ1: 変換ツール
# ==========================================
with tab_tool:
    uploaded_file = st.file_uploader(_["upload"], type=["png", "jpg", "jpeg"])

    # 新しいファイルがアップロードされたら過去の結果をリセットする
    if uploaded_file is not None:
        if st.session_state.last_uploaded_file != uploaded_file.name:
            st.session_state.conversion_result = None
            st.session_state.last_uploaded_file = uploaded_file.name

        if st.button(_["run_btn"], use_container_width=True):
            with st.spinner(_["running"]):
                converter = TerrariaConverter(palette_path="terraria_palette.json")
                result = converter.convert(
                    input_image_path_or_obj=uploaded_file,
                    target_width=target_width,
                    max_colors=max_colors,
                    use_dithering=use_dithering,
                )
                # 変換結果をセッションステート（メモリ）に保存！
                st.session_state.conversion_result = result

        # 変換結果が存在する場合のみ表示（ダウンロードボタンを押しても再表示される）
        if st.session_state.conversion_result is not None:
            result = st.session_state.conversion_result

            if "error" in result:
                st.error(f"Error: {result['error']}")
            else:
                st.success(_["success"])

                st.subheader(_["preview"])
                st.image(result["preview_image"], use_container_width=True)

                with st.expander(_["blueprint"]):
                    st.write(_["blueprint_desc"])
                    st.image(result["blueprint_image"], use_container_width=True)

                used_blocks = [b for b in result["block_list"] if b["count"] > 0]
                with st.expander(_["blocklist"]):
                    header_no = "No"
                    header_name = "ブロック名" if lang == "日本語" else "Block Name"
                    header_count = "必要個数" if lang == "日本語" else "Count"

                    table_md = f"| {header_no} | {header_name} | {header_count} |\n|---|---|---|\n"
                    for b in used_blocks:
                        b_name = (
                            b["name"]
                            if lang == "日本語"
                            else b.get("name_en", b["name"])
                        )
                        table_md += f"| {b['new_id']} | {b_name} | {b['count']} |\n"
                    st.markdown(table_md)

                st.divider()
                st.subheader(_["download"])

                col1, col2 = st.columns(2)
                col3, col4 = st.columns(2)

                def img_to_bytes(img):
                    buf = io.BytesIO()
                    img.save(buf, format="PNG")
                    return buf.getvalue()

                def csv_to_string(csv_data):
                    buf = io.StringIO()
                    writer = csv.writer(buf)
                    writer.writerows(csv_data)
                    return buf.getvalue().encode("utf-8-sig")

                def block_list_to_csv(blocks):
                    buf = io.StringIO()
                    writer = csv.writer(buf)
                    writer.writerow([header_no, header_name, header_count])
                    for b in blocks:
                        b_name = (
                            b["name"]
                            if lang == "日本語"
                            else b.get("name_en", b["name"])
                        )
                        writer.writerow([b["new_id"], b_name, b["count"]])
                    return buf.getvalue().encode("utf-8-sig")

                with col1:
                    st.download_button(
                        _["dl_preview"],
                        img_to_bytes(result["preview_image"]),
                        "preview.png",
                        "image/png",
                        use_container_width=True,
                    )
                with col2:
                    st.download_button(
                        _["dl_blueprint"],
                        img_to_bytes(result["blueprint_image"]),
                        "blueprint.png",
                        "image/png",
                        use_container_width=True,
                    )
                with col3:
                    st.download_button(
                        _["dl_csv"],
                        csv_to_string(result["csv_data"]),
                        "design.csv",
                        "text/csv",
                        use_container_width=True,
                    )
                with col4:
                    st.download_button(
                        _["dl_list"],
                        block_list_to_csv(used_blocks),
                        "block_list.csv",
                        "text/csv",
                        use_container_width=True,
                    )

# ==========================================
# タブ2: 登録ブロック一覧
# ==========================================
with tab_palette:
    st.header(_["tab2"])

    try:
        with open("terraria_palette.json", "r", encoding="utf-8") as f:
            palette_data = json.load(f)

        st.write(
            f"現在 **{len(palette_data)}** 種類のブロックが登録されています。"
            if lang == "日本語"
            else f"Currently **{len(palette_data)}** blocks are registered."
        )

        display_data = []
        for item in palette_data:
            b_name = (
                item["name"] if lang == "日本語" else item.get("name_en", item["name"])
            )
            r, g, b = item["rgb"]
            hex_color = f"#{r:02x}{g:02x}{b:02x}"
            display_data.append(
                {
                    "ID": item["id"],
                    "Name" if lang == "English" else "名前": b_name,
                    "RGB": f"{r}, {g}, {b}",
                    "Color" if lang == "English" else "色": hex_color,
                }
            )

        df = pd.DataFrame(display_data)
        st.dataframe(df, use_container_width=True)

    except FileNotFoundError:
        st.error(
            "terraria_palette.json が見つかりません。"
            if lang == "日本語"
            else "terraria_palette.json not found."
        )

# ==========================================
# タブ3: 使い方とQ&A
# ==========================================
with tab_help:
    if lang == "日本語":
        st.header("📖 使い方")
        st.markdown(
            """
        1. **画像の準備**: 変換したいドット絵などの画像（PNG/JPG）を用意します。背景を透過させたPNG画像を使うと、背景にブロックが置かれません。
        2. **設定の調整**: 左のサイドバーで「横幅」や「色数」を調整します。
        3. **変換**: 画像をアップロードし、「設計図を作成する」ボタンを押します。
        4. **ダウンロード**: 完成した設計図画像や、必要なブロックのリスト（CSV）をダウンロードして建築に役立ててください。
        """
        )

        st.header("⚙️ 設定項目の説明")
        st.markdown(
            """
        * **横幅 (ブロック数)**: 完成時の横幅を指定します。大きくするほど細かく変換されますが、必要なブロック数は跳ね上がります。
        * **最大色数**: 使用するブロックの種類の多さを制限します。集めるのが大変な場合は減らしてください。
        * **ぼかし (ディザリング)**: ONにすると、少ない色数でもグラデーションが滑らかに見えるようにドットが分散して配置されます。アニメ調のハッキリした絵の場合はOFFにするのがおすすめです。
        """
        )

        st.header("🛠️ 新しいブロックを追加したい場合")
        st.markdown(
            """
        現在のパレット（対応ブロック）にない新しいブロックやペンキの色を追加したい場合は、オープンソースとしてGitHubで管理しています。
        左のサイドバーにある「GitHub リポジトリを見る」から、`terraria_palette.json` へのブロック追加のPull Requestをお待ちしています！
        """
        )
    else:
        st.header("📖 How to Use")
        st.markdown(
            """
        1. **Prepare Image**: Use a PNG/JPG image. Transparent backgrounds in PNG files will be ignored (no blocks placed).
        2. **Adjust Settings**: Change width and max colors from the left sidebar.
        3. **Generate**: Upload your image and click the generate button.
        4. **Download**: Download the generated blueprint and block list (CSV) for your building.
        """
        )

        st.header("⚙️ Settings Explanation")
        st.markdown(
            """
        * **Width (Blocks)**: Specifies the width of the final pixel art. Larger widths provide more detail but require significantly more blocks.
        * **Max Colors**: Limits the variety of blocks used. Decrease this if it's too hard to gather many different materials.
        * **Use Dithering**: When ON, dots are scattered to make gradients look smoother even with fewer colors. Recommended to turn OFF for clear, anime-style flat shading.
        """
        )

        st.header("🛠️ Want to add new blocks?")
        st.markdown(
            """
        We welcome Pull Requests! If you want to add new blocks or paints, please edit `terraria_palette.json` directly.
        Check the GitHub link in the sidebar to contribute!
        """
        )
