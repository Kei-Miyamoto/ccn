# 4桁数字CAPTCHAソルバー (4-Digit CAPTCHA Solver)

## 概要

これは、4桁の数字で構成されるCAPTCHA（キャプチャ）画像を自動で生成し、その画像を深層学習モデル（CNN）に学習させ、未知のCAPTCHA画像を解読するAIソルバーのプロジェクトです。

このプロジェクトは、以下の3つの主要なスクリプトで構成されています。

1.  **`generate_img.py`**: 学習とテストに使用するCAPTCHA画像を生成します。
2.  **`model.py`**: 生成された画像データセットを使い、畳み込みニューラルネットワーク（CNN）モデルを学習・評価し、学習済みモデル（`.h5`ファイル）として保存します。
3.  **`test.py`**: 保存された学習済みモデルを読み込み、新しい単一のCAPTCHA画像を解読して結果を表示します。



---

## 🛠️ 使用技術

* **言語**: Python 3
* **フレームワーク**: TensorFlow / Keras
* **主要ライブラリ**:
    * `Pillow (PIL)`: CAPTCHA画像の動的な生成
    * `OpenCV (cv2)`: 画像の読み込みと前処理
    * `NumPy`: データ操作
    * `Scikit-learn`: データセットの分割
    * `Matplotlib`: フォントの検索

---

## ⚙️ プロジェクトの構成

```
.
├── generated_images/   # (generate_img.pyによって自動生成)
├── test_images/        # (テスト用の画像を配置するフォルダ)
├── generate_img.py     # 画像生成スクリプト
├── model.py            # モデル学習スクリプト
├── test.py             # モデルテストスクリプト
├── captcha_solver_model.h5 # (model.pyによって自動生成)
└── requirements.txt    # 必要なライブラリ
```

---

## 🚀 実行手順

### 1. 環境設定

まず、プロジェクトのクローンを作成し、仮想環境をセットアップします。

```bash
# プロジェクトフォルダに移動
cd <your-project-directory>

# 仮想環境を作成
python3 -m venv venv

# 仮想環境を有効化
source venv/bin/activate
```

次に、必要なライブラリをインストールします。以下の内容で`requirements.txt`ファイルを作成してください。

**`requirements.txt`**:
```txt
tensorflow
opencv-python
numpy
scikit-learn
matplotlib
Pillow
```

そして、以下のコマンドでインストールします。

```bash
pip install -r requirements.txt
```

### 2. CAPTCHA画像の生成

`generate_img.py`を実行して、モデルの学習に必要な画像を生成します。デフォルトでは`generated_images/`フォルダに500枚の画像が作成されます。

```bash
# ゴシック体で生成 (デフォルト)
python3 generate_img.py

# 明朝体で生成したい場合
python3 generate_img.py --font mincho
```
**注意**: このスクリプトはmacOSのヒラギノフォントをデフォルトで使用します。WindowsやLinuxで実行する場合は、`generate_img.py`内の`font_name_map`をお使いのシステムにインストールされている日本語フォント名に書き換える必要があります。

### 3. モデルの学習

`model.py`を実行して、生成された画像からAIモデルを学習させます。学習が完了すると、`captcha_solver_model.h5`という名前でモデルファイルが保存されます。

```bash
python3 model.py
```
**注意**: `model.py`内の`IMAGE_DIR`のパスが、ステップ2で生成した画像フォルダの正しい場所を指していることを確認してください。

### 4. モデルのテスト

`test.py`を実行して、学習済みモデルが新しいCAPTCHA画像を正しく解読できるかテストします。

```bash
python3 test.py
```
**注意**: `test.py`内の`MODEL_PATH`と`IMAGE_PATH`が、それぞれ学習済みモデルとテストしたい画像の正しいパスを指していることを確認してください。

実行すると、ターミナルに予測結果が表示され、予測が描画された画像ウィンドウがポップアップします。