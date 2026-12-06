# 引き継ぎメモ（本丸3 WebAR）

新しいチャットでは、最初にこう伝えてください：

> GitHubのリポジトリ Pani1208/honmaru3 を add_repo で追加してクローンして、_dev/HANDOFF.md と _dev/README.md を読んで。続きをやります。

## 約束ごと
- 公演：本丸3（2027/1/14 早稲田クローバースタジオ）のWebAR。公開URL https://pani1208.github.io/honmaru3/
- 作業もpushも **Pani1208/honmaru3 の main だけ**。他のリポジトリ（flyer-cho など）には絶対に置かない
- pushは毎回確認なしでOK
- 依頼者が実機で試したスクショや感想を送るので、それをもとに直す
- index.html のスクリプトの先頭が `CONFIG`（出演者・日付・会場・ハッシュタグ・次回公演）
- 開始画面の 8th Wall のクレジット（`<p class="legal">`）は消さない
- 依頼者が特に気にしているのは「写真になったときの見栄え」

## これまでにやったこと（新しい順）
- スタート画面をスクロールなしで1画面に収めた（`#fit` と `fitStart()` の zoom、題字と撮影例は画面の高さで大きさが変わる）
- 提灯をフライヤーの左右の真ん中に（まっすぐになる間に x=0 へ寄せる `cx`。タップ時のユニット名も真ん中に）
- 斜めから見ても提灯がフライヤーの真ん中から飛び出して見えるように（カメラとフライヤーの提灯の場所を結ぶ線の上に提灯を置く `los`）
- ユニット表示中は提灯の上に「本丸3」を大きく浮かべる（`crown`）。提灯の胴の中心・同じ奥行きに合わせ、写真の切り抜きにも本丸3が入る
- 写真右下の日付は「いらない」と言われたので削除済み（入れないこと）
- 軽量化：提灯テクスチャをWebP化（940KB→71KB、粒子はシェーダで足す）、Google Fontsをページ内の文字だけ取得（1.2MB→0.2MB）。8th Wall＋three.jsの約7MBは画像認識に必要なので残している。起動後の動き（カクつき）の対策はまだしていない
- スタート画面：揺れる提灯飾り、ミモザが舞う、チケット風日付（CONFIGから）、撮影例 `sample.webp`、3ステップ説明、光るボタン
- 撮影画像の香盤表：『本丸3』・日付と会場・2列の表（赤丸と「楽しみなユニットに〜」の行は不要と言われた）
- 提灯のユニット名の文字をフライヤーと同じ濃い紅色（#dd034c）＋濃い縁でくっきり
- ユニット選択中に提灯をタップすると、提灯の下に選択時と同じ筆の演出でユニット名が出る（`tapTitle`、大きさ `TAP_S`）

## まだ実機で確認できていないこと
提灯を真ん中に寄せた変更・スタート画面を1画面に収めた変更は、依頼者の実機での確認待ち。

## PCでの動作確認のしかた（クラウド環境）
jsDelivr はネットワークで止められているので、npm から取ってくる。

```
S=<作業フォルダ>; mkdir -p $S/vendor && cd $S/vendor
npm pack @8thwall/engine-binary@1.0.0 three@0.147.0
for f in *.tgz; do d=${f%.tgz}; mkdir -p $d && tar xzf $f -C $d; done
# フライヤーを写した偽カメラ映像（暗い背景にフライヤー）
cd $S && ffmpeg -loglevel error -y -f lavfi -i "color=c=0x3a2a26:s=1280x720:d=30:r=15" -loop 1 -i <repo>/_dev/flyer.jpg \
  -filter_complex "[1]scale=-2:400[f];[0][f]overlay=(W-w)/2:(H-h)/2+90:shortest=1,format=yuv420p" -t 30 -r 15 flyer.y4m
node <repo>/_dev/test_pc.js $S all 4   # スタート画面 home.png、ライブ画面 ar.png、撮影画像 shot.jpg を $S に保存（4 = 選ぶユニットの番号）
node <repo>/_dev/test_pc.js $S home    # スタート画面だけ
```
- `#devtest` で開くとPCでも動く。`window.__t`（タイトル込みの時間）、`window.__ut`（ユニットのタイトル）、`window.__tp`（タップの名前）で演出を止められる
- 斜めからの見え方は、ffmpeg の `perspective` フィルタで偽カメラ映像を斜めにして確認した
