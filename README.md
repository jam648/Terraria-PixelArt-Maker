# Terraria Pixel Art Maker

A web application that automatically generates Terraria blueprints and block lists from your images!
画像をアップロードするだけで、テラリアのブロックを使ったドット絵の設計図を自動生成するWebアプリです。

## Features / 特徴

* **Easy Conversion**: Just upload a PNG/JPG. (Transparent backgrounds are supported!) / 画像をアップロードするだけの簡単操作（透過PNG対応）

* **Blueprint Generation**: Generates an easy-to-read grid image with block ID numbers. / ブロックのID番号が振られた分かりやすい設計図画像を出力

* **Block List CSV**: Calculates the exact number of blocks needed. / 建築に必要なブロックのリストと個数をCSVで出力

* **Bilingual UI**: Supports English and Japanese. / 英語・日本語のUI切り替えに対応

## 使い方 / How to Use

1. **画像の準備 / Prepare Image**:
   変換したいドット絵などの画像（PNG/JPG）を用意します。背景を透過させたPNG画像を使うと、背景にブロックが置かれません。 / Use a PNG/JPG image. Transparent backgrounds in PNG files will be ignored (no blocks placed).

2. **設定の調整 / Adjust Settings**:
   左のサイドバーで「横幅」や「色数」を調整します。 / Change width and max colors from the left sidebar.

3. **変換 / Generate**:
   画像をアップロードし、「設計図を作成する」ボタンを押します。 / Upload your image and click the generate button.

4. **ダウンロード / Download**:
   完成した設計図画像や、必要なブロックのリスト（CSV）をダウンロードして建築に役立ててください。 / Download the generated blueprint and block list (CSV) for your building.

## 設定項目の説明 / Settings Explanation

* **横幅 (ブロック数) / Width (Blocks)**:
  完成時の横幅を指定します。大きくするほど細かく変換されますが、必要なブロック数は跳ね上がります。 / Specifies the width of the final pixel art. Larger widths provide more detail but require significantly more blocks.

* **最大色数 / Max Colors**:
  使用するブロックの種類の多さを制限します。集めるのが大変な場合は減らしてください。 / Limits the variety of blocks used. Decrease this if it's too hard to gather many different materials.

* **ぼかし (ディザリング) / Use Dithering**:
  ONにすると、少ない色数でもグラデーションが滑らかに見えるようにドットが分散して配置されます。アニメ調のハッキリした絵の場合はOFFにするのがおすすめです。 / When ON, dots are scattered to make gradients look smoother even with fewer colors. Recommended to turn OFF for clear, anime-style flat shading.

## How to Run locally / ローカルでの動かし方

This app is built with Python and [Streamlit](https://streamlit.io/).
Streamlitを使用して構築されています。`uv` などのパッケージマネージャーを使用すると便利です。

```bash
# 1. Install dependencies
uv add streamlit pillow numpy opencv-python pandas

# 2. Run the app
uv run streamlit run app.py
```

## 新しいブロックを追加したい場合 / Contributing

現在のパレット（対応ブロック）にない新しいブロックやペンキの色を追加したい場合は、オープンソースとしてGitHubで管理しています。
`terraria_palette.json` へのブロック追加のPull Requestをお待ちしています！
We welcome Pull Requests! If you want to add new blocks or paints, please edit `terraria_palette.json` directly.

### 追加方法 / How to add a block:

`terraria_palette.json` のリストの最後に、以下のフォーマットでデータを直接追記してください。
Add a new object to the end of the `terraria_palette.json` list.

```json
{
    "id": 191,
    "name": "日本語のブロック名",
    "name_en": "English Block Name",
    "rgb": [255, 255, 255],
    "warning_level": 0
}
```

* **id**: 既存のIDと被らない連番 / Must be unique (sequential).

* **rgb**: マップ上でのブロックの平均色（画像編集ツール等でRGBを抽出してください） / The average color of the block on the map.

* **warning_level**: 設置制限レベル / Placement restriction level.
  * `0`: 通常のブロック / Normal block.
  * `1`: 設置に壁紙などの背景が必要なブロック / Needs background wall to place.
    * 例: 「うごく炎ブロック (Living Fire Block)」「蜂蜜ブロック (Honey Block)」など。
    * これらのブロックを起点として隣に新しいブロックを設置することもできません。 / These blocks cannot place other blocks attached to them.
  * `2`: 砂など、落下するブロック / Falling blocks like sand.
