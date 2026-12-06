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
- 向き: 文字の面はいつもカメラのほうへなめらかに向く（`face`）。左右のゆらぎはごく小さく
- コンビ切り替え: `spin()` で一回転し、裏を向いた瞬間に文字を差し替え
- 粒子: ミモザ（Points、ふわふわの球）、カラーの花びら（曲面、ひらひら落ちる）、光の粒（加算）
- 撮影画像だけ `addGlow()` で提灯のまわりに光のにじみを足す（ライブ映像では重いのでやらない）
- コンビ選択時は `lantern_blank.jpg` に Yuji Syuku で縦書き
- 撮影: `XR8.CanvasScreenshot` → `compose()` で3:4（1080x1440。Xのタイムラインで切れない縦長の上限）のインスタントフィルム風の画像を作る
  - オフホワイトの余白、写真はフィルム風の色（`filmGrade`：ゆるいS字・黒を少し持ち上げ・明部暖色/暗部青緑）、粒子、ピンク〜橙の光漏れ、周辺減光
  - 余白にタイトル・日付・会場（投稿文は公演日前なら「行きます」、当日以降は「行ってきました」。`#devtest&pre` / `#devtest&day` で確認）
  - 撮影後の画面のスイッチで香盤表（出演者一覧）を入れる／入れないを切り替え
  - 保存：Androidはダウンロードでそのまま保存。iPhoneはWebページから写真アプリへ直接保存できないため、画像だけを共有シートに渡して「画像を保存」を押してもらう
  - 投稿：本文（来場なら「本丸3に行ってきました！／提灯の組／#本丸3」）をクリップボードにもコピーしてから共有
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

## 立体の草花（flora）
- `FLORA` 配列（index.html）に、フライヤー座標（+zが紙の外）で植物ごとの茎の通り道を書いている。種類は `leafy`（葉つきの茎）、`mimosa`（ミモザの房）、`calla`（カラー／アンスリウム）。
- t≈0.9 + 植物ごとの遅れ `d` から0.75秒かけて成長する。茎は TubeGeometry の drawRange で伸び、葉は根元から順に easeBack で開く。花とミモザの玉は最後にポンと開く。そのあとは根元を軸にゆっくり揺れる。
- ミモザの玉は `pointsSys` を流用（植物グループの子で、ライティングはなし）。
- 飛び出しの大きさは、各点の z（紙からの高さ）、`ls`（葉の大きさ）、`h`（花の高さ）で調整する。
- 花びらとミモザのバースト量も増やした（mimosa 170、petals 40）。
