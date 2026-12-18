# 本丸3 WebAR の画面比較

左が変更前（3176432）、右が今回の試作。各画像から原寸を開けます。

| 変更前 | 変更後 |
| --- | --- |
| [![開始画面](before/home.png)](before/home.png) | [![開始画面](after/home.png)](after/home.png) |
| [![認識後](before/found.png)](before/found.png) | [![認識後](after/found.png)](after/found.png) |
| [![風見鶏](before/ar.png)](before/ar.png) | [![風見鶏](after/ar.png)](after/ar.png) |
| [![保存用JPEG](before/shot.jpg)](before/shot.jpg) | [![保存用JPEG](after/shot.jpg)](after/shot.jpg) |

Chromium、SwiftShader、同じフライヤーを写した模擬カメラを使用。開始画面は390×844の2倍、ライブ映像は600×800。最下段は撮影ボタンで得た1080×1440のJPEG。香盤表は初期オフに変更し、白枠のスイッチとともに撮影後に選択可能。揺れ・粒子・茎の向きは試行ごとに変わる。

実機のSafari、実カメラの色や追従、保存・共有シートは未検証。

## 描画計測

test_perf.js の200×300での計測。認識後0.5、1.5、2.2、2.6、3、3.5、5、8秒の順で、変更前後とも描画回数は9、9、19、28、39、42、42、42。認識後のプログラム数の増分はともに0。展開後の三角形数は49,440から53,730へ増加。ユニット選択中の負荷はこの計測に含まない。

test_pc.js の撮影は前後とも成功。変更前の test_perf.js の連続描画直後の撮影は NG。変更後はテスト側で計測用の描画完了を待ち、撮影は OK。撮影部分の条件が異なるため、撮影性能の改善を示す比較には使えない。
