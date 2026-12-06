# 本丸3 AR — 開発メモ

公開URL: https://pani1208.github.io/honmaru3/ （スマホ専用。PCではQRを表示）

## 仕組み
- 8th Wall Engine（配布版バイナリ `@8thwall/engine-binary@1.0.0`、jsDelivrから読み込み）で画像認識＋SLAM
- three.js r147（グローバル `THREE`。8th Wallが `window.THREE` を使うため）
- 画像ターゲット: `image-targets/honmaru3_luminance.jpg`（フライヤーから生成）。JSONは index.html の `TARGET` に埋め込み
- 座標系: フライヤー（中央3:4にクロップ）の高さ=1、幅=0.75、中心が原点、+Zが紙から手前。`FLY` に提灯・ミモザの位置
- 演出の流れ（`animate()` の t=秒）: 0.1〜0.45 印刷の提灯が `hole.webp` で消え、縁が光る穴が開く → 0.42〜1.05 たたんだ提灯が穴から浮上 → 0.8〜1.55 蛇腹が伸びる（少し行き過ぎて戻る）→ 0.9〜1.5 灯がともる → 1.15〜1.55 穴が閉じる → 以降は振り子の揺れ
- 紙の穴: `hider`（色を描かず奥行きだけ書く面。提灯形の穴あき）で紙より奥を隠し、穴の中だけ `cavity`（光る穴の奥）が見える。穴の形は `SIL`（hole.py の楕円と同じ寸法）
- 提灯の胴: `BODY_FS` の自作シェーダー。中の灯からの光（中心が明るく端は暗く青紫）、竹ひごの影、和紙の繊維（`fiberTex`）、カメラ映像になじませる粒子ノイズ。`lantern_title.jpg`（フライヤーの絵を円筒用に変形）を貼る
- 蛇腹: `foldBody(f)` で頂点を動かして畳む／伸ばす（f=0 畳み、1 全開、1超で縦に伸びる）
- 揺れ: `stepSwing()` の減衰振り子＋房は遅れてついてくる。提灯タップで押した方向に揺れる
- コンビ切り替え: `spin()` で一回転し、裏を向いた瞬間に文字を差し替え
- 粒子: ミモザ（Points、ふわふわの球）、カラーの花びら（曲面、ひらひら落ちる）、光の粒（加算）
- 撮影画像だけ `addGlow()` で提灯のまわりに光のにじみを足す（ライブ映像では重いのでやらない）
- コンビ選択時は `lantern_blank.jpg` に Yuji Syuku で縦書き
- 撮影: `XR8.CanvasScreenshot` → `compose()` で3:4（1080x1440。Xのタイムラインで切れない縦長の上限）の画像を作る → Web Share でX投稿
  - お客さんがXに上げているアンケート用紙の写真にならって、下に「アンケート用紙」風の紙（タイトル・日付・会場・出演者一覧）を重ねる
  - 撮影後の画面で「よかったユニット」を選ぶと、紙の上の名前に赤ペンの丸がつく（いくつでも）。ひとこと感想も紙に赤ペンで入る
  - ハンコは公演日より前は「行きます」、当日は「来場」＋撮った時刻、翌日以降は「来場」。`#devtest&pre` / `#devtest&day` で切り替えて確認できる
  - 投稿文：来場なら「本丸3に行ってきました！／よかった→〇〇(@アカウント)・…／「感想」／#本丸3」。Xが画像共有時に本文を落とすことがあるので、投稿ボタンで本文をクリップボードにもコピーする
  - 撮影後の画面に「#本丸3 のみんなの投稿を見る」リンク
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
devtest のときだけ `window.__t=秒` で演出の時間を止められる（コマ送り確認用）。`window.__dbg` に主要オブジェクト。
`_dev/test_xr.py` はPlaywright＋フライヤーを写した偽カメラ映像（y4m、1280x720）で認識〜撮影まで確認するスクリプト（パスは作成環境のもの）。

## ライセンス
8th Wall Engine は XR Engine License Agreement に基づき使用。クレジット表記はスタート画面下部（消さないこと）。有料サービスでの利用は制限あり。
