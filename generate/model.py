
import os
import cv2
import numpy as np
import tensorflow as tf
from sklearn.model_selection import train_test_split
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input, Conv2D, MaxPooling2D, Flatten, Dense, Dropout
from tensorflow.keras.utils import to_categorical
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.callbacks import EarlyStopping

# --- 設定項目 ---
IMAGE_DIR = ''
IMG_WIDTH = 120
IMG_HEIGHT = 40
NUM_DIGITS = 4
NUM_CLASSES = 10
EPOCHS = 200
BATCH_SIZE = 32
SAVED_MODEL_NAME = 'captcha_solver_model.h5'

# --- 1. データの読み込みと前処理 ---
images, labels = [], []
print(f"'{IMAGE_DIR}' から画像の読み込みを開始します...")
for filename in os.listdir(IMAGE_DIR):
    if filename.endswith('.png'):
        path = os.path.join(IMAGE_DIR, filename)
        label_str = filename.split('.')[0]
        if len(label_str) == NUM_DIGITS and label_str.isdigit():
            img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
            img = cv2.resize(img, (IMG_WIDTH, IMG_HEIGHT))
            img = img / 255.0
            images.append(img)
            labels.append([int(digit) for digit in label_str])

images = np.array(images).reshape(-1, IMG_HEIGHT, IMG_WIDTH, 1)
labels = np.array(labels)
labels_one_hot = np.array([to_categorical(label, num_classes=NUM_CLASSES) for label in labels])

X_train, X_test, y_train_one_hot, y_test_one_hot = train_test_split(
    images, labels_one_hot, test_size=0.2, random_state=42
)

y_test_split = [y_test_one_hot[:, i, :] for i in range(NUM_DIGITS)]

print(f"データ準備完了。学習データ: {len(X_train)}枚, テストデータ: {len(X_test)}枚")


# --- 2. モデルの設計 ---
input_layer = Input(shape=(IMG_HEIGHT, IMG_WIDTH, 1), name='input_layer')
x = Conv2D(32, (3, 3), activation='relu')(input_layer)
x = MaxPooling2D((2, 2))(x)
x = Conv2D(64, (3, 3), activation='relu')(x)
x = MaxPooling2D((2, 2))(x)
x = Flatten()(x)
x = Dense(128, activation='relu')(x)
x = Dropout(0.5)(x)
output_layers = [Dense(NUM_CLASSES, activation='softmax', name=f'digit_{i+1}')(x) for i in range(NUM_DIGITS)]
model = Model(inputs=input_layer, outputs=output_layers)
model.compile(optimizer='adam',
              loss='categorical_crossentropy',
              metrics=['accuracy', 'accuracy', 'accuracy', 'accuracy'])
model.summary()

# --- 3. データ拡張とデータセットの作成 ---
print("\nデータ拡張パイプラインを構築します...")

datagen = ImageDataGenerator(
    rotation_range=5,
    width_shift_range=0.05,
    height_shift_range=0,
    zoom_range=0.05,
    fill_mode='nearest'
)

# 複数出力モデル用にラベルを分割するラッパー関数
def multi_output_generator(generator):
    while True:
        X_batch, y_batch_combined = next(generator)
        y_batch_split = [y_batch_combined[:, i, :] for i in range(NUM_DIGITS)]
        yield X_batch, tuple(y_batch_split)
base_generator = datagen.flow(X_train, y_train_one_hot, batch_size=BATCH_SIZE, shuffle=True)
output_signature = (
    tf.TensorSpec(shape=(None, IMG_HEIGHT, IMG_WIDTH, 1), dtype=tf.float32),
    tuple(tf.TensorSpec(shape=(None, NUM_CLASSES), dtype=tf.float32) for _ in range(NUM_DIGITS))
)

train_dataset = tf.data.Dataset.from_generator(
    lambda: multi_output_generator(base_generator),
    output_signature=output_signature
)

# --- 4. コールバックの設定とモデルの学習 ---
early_stopping = EarlyStopping(
    monitor='val_loss',
    patience=10,
    verbose=1,
    mode='min',
    restore_best_weights=True
)

print("\nモデルの学習を開始します...")
steps_per_epoch = len(X_train) // BATCH_SIZE

history = model.fit(train_dataset,
                    steps_per_epoch=steps_per_epoch,
                    epochs=EPOCHS,
                    validation_data=(X_test, y_test_split),
                    callbacks=[early_stopping])
print("\n学習が完了しました。")

# --- 5. モデルの評価と保存 ---
print("\nモデルの性能を評価します...")
results = model.evaluate(X_test, y_test_split, verbose=0)
print("\n--- 各桁ごとの正解率 ---")
for i in range(NUM_DIGITS):
    accuracy_index = 1 + NUM_DIGITS + i
    print(f" {i+1}桁目の正解率: {results[accuracy_index] * 100:.2f}%")

predictions = model.predict(X_test)
predicted_labels = np.array([np.argmax(p, axis=1) for p in predictions]).T
true_labels = np.array([np.argmax(y, axis=1) for y in y_test_split]).T
correct_predictions = np.all(predicted_labels == true_labels, axis=1)
num_correct = np.sum(correct_predictions)
total_samples = len(X_test)
complete_match_accuracy = num_correct / total_samples

print("\n--- 完全一致正解率 ---")
print(f"4桁すべて正解した画像の割合: {complete_match_accuracy * 100:.2f}% ({num_correct} / {total_samples} 枚)")

model.save(SAVED_MODEL_NAME)
print(f"\nモデルを '{SAVED_MODEL_NAME}' として保存しました。")