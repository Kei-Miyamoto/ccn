import cv2
import numpy as np
from tensorflow import keras

# --- 設定項目 ---
MODEL_PATH = ''
IMAGE_PATH = ''

IMAGE_WIDTH = 120
IMAGE_HEIGHT = 40

def preprocess_image(image_path):
    # 画像をグレースケールで読み込み
    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise FileNotFoundError(f"画像ファイルが見つかりません: {image_path}")

    # 画像のリサイズ
    img = cv2.resize(img, (IMAGE_WIDTH, IMAGE_HEIGHT))

    # ピクセル値を0-1の範囲に正規化し、次元を追加
    img = img / 255.0
    img = np.expand_dims(img, axis=-1)
    img = np.expand_dims(img, axis=0)

    return img

def main():
    print(f"モデル '{MODEL_PATH}' を読み込んでいます...")
    try:
        model = keras.models.load_model(MODEL_PATH)
    except Exception as e:
        print(f"モデルの読み込みに失敗しました: {e}")
        return

    print(f"画像 '{IMAGE_PATH}' を前処理しています...")
    try:
        processed_image = preprocess_image(IMAGE_PATH)
    except FileNotFoundError as e:
        print(e)
        return

    print("モデルによる予測を実行します...")
    prediction = model.predict(processed_image)

    predicted_digits = [np.argmax(p) for p in prediction]
    predicted_text = "".join(map(str, predicted_digits))

    print("-" * 30)
    print(f"AIの予測結果: {predicted_text}")
    print("-" * 30)

    # 結果を画像と共に表示
    original_image = cv2.imread(IMAGE_PATH)
    cv2.putText(original_image,
                f"Prediction: {predicted_text}",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2)

    cv2.imshow("CAPTCHA Image with Prediction", original_image)
    print("画像ウィンドウを閉じるには、何かキーを押してください。")
    cv2.waitKey(0)
    cv2.destroyAllWindows()

if __name__ == '__main__':
    main()