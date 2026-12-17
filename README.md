# ツリーの消灯時間 🎄

クリスマスツリーの飾りたちが、夜の間にこっそり遊び始めます。
Blockbenchで作った3DモデルをPyxel Cubeで動かす、約20秒のショートストーリーです。

**[スマホ・パソコンで作品を開く](https://programma-py.github.io/midnight-tree/)**

最初の起動画面をタップし、ツリーが現れたらツリーか「▶ 再生」をタップしてください。
音が出ます。初回はPyxelとPyodideを読み込むため、インターネット接続が必要です。

## 操作方法

| 操作 | スマホ | パソコン |
|---|---|---|
| 再生 | ツリーまたは再生ボタン | クリックまたはスペースキー |
| 視点の変更 | 上下左右にスワイプ | ドラッグまたは矢印キー |
| 拡大・縮小 | ＋・− | W・S |
| 視点を戻す | 元の視点 | R |

再生中はカメラが自動で動きます。物語が終わると最初の画面に戻ります。

## ファイルの見どころ

- [mobile/christmas.py](mobile/christmas.py) に、舞台の描画、飾りの動き、カメラ、音楽をまとめています。
- [mobile/assets](mobile/assets) に、実行時に使う6点のGLBがあります。
- [bbmodel](bbmodel) に、Blockbenchで編集できる8点のモデルがあります。床とツリーは参考用で、実行時にはPythonの Stage クラスが描きます。
- [tools/template.htm](tools/template.htm) はタッチ操作と画面表示のひな型です。
- [build_web.py](build_web.py) は作品を [docs/index.html](docs/index.html) にまとめます。

## Windowsで動かす

GitHubの「Code」から「Download ZIP」を選び、すべて展開します。
PythonとPyxel 3.0.8を用意し、build_web.py があるフォルダーで実行します。

```
py -m pip install pyxel==3.0.8
py mobile/christmas.py
```

## Web版を作り直す

Python、GLB、画面のひな型を変更したら次を実行します。

```
py build_web.py
```

生成した docs/index.html と変更したソースをGitHubに反映してください。
GitHub Pagesの公開元は main ブランチの /docs です。
