# 本丸3 AR — 開発メモ

公開URL: https://pani1208.github.io/honmaru3/ （スマホ専用。PCではQRを表示）

## 仕組み
- 8th Wall Engine（配布版バイナリ `@8thwall/engine-binary@1.0.0`、jsDelivrから読み込み）で画像認識＋SLAM
- three.js r147（グローバル `THREE`。8th Wallが `window.THREE` を使うため）
- 画像ターゲット: `image-targets/honmaru3_luminance.jpg`（フライヤーから生成）。JSONは index.html の `TARGET` に埋め込み
- 座標系: フライヤー（中央3:4にクロップ）の高さ=1、幅=0.75、中心が原点、+Zが紙から手前。`FLY` に提灯・ミモザの位置
- 演出: `hole.webp` で紙の提灯を消し、`lantern_title.jpg`（フライヤーの絵を円筒に貼る用に変形）を貼った立体提灯が浮き出る
- コンビ選択時は `lantern_blank.jpg` に Yuji Syuku で縦書き
- 撮影: `XR8.CanvasScreenshot` → 4:5に切り抜き＋枠・来場ハンコ → Web Share でX投稿
- 設定（出演者・アカウント・ハッシュタグ・次回公演）は index.html 冒頭の `CONFIG`

## 素材の作り直し
```
pip install opencv-python pillow numpy
python3 _dev/hole.py          # hole.webp
python3 _dev/lantern_tex.py   # lantern_title.jpg / lantern_blank.jpg
npx @8thwall/image-target-cli@latest   # flyer.jpg → flat → default crop
```

## PCでのテスト
`index.html#devtest` で開くとPCでも起動（前面カメラ・SLAMなし）。
`_dev/test_xr.py` はPlaywright＋フライヤーを写した偽カメラ映像（y4m、1280x720）で認識〜撮影まで確認するスクリプト（パスは作成環境のもの）。

## ライセンス
8th Wall Engine は XR Engine License Agreement に基づき使用。クレジット表記はスタート画面下部（消さないこと）。有料サービスでの利用は制限あり。
