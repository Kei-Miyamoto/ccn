import os
import random
import argparse
import platform
from PIL import Image, ImageDraw, ImageFont
import matplotlib.font_manager as fm

# --- 設定項目 ---
NUM_IMAGES_TO_GENERATE = 500
IMAGE_WIDTH = 240
IMAGE_HEIGHT = 80
NUM_DIGITS = 4
OUTPUT_DIR = 'generated_images/'
FONT_SIZE = 50

def create_captcha(font_path):
    captcha_text = f"{random.randint(0, 9999):04d}"
    bg_color = (random.randint(0, 80), random.randint(0, 80), random.randint(0, 80))
    image = Image.new('RGB', (IMAGE_WIDTH, IMAGE_HEIGHT), color=bg_color)
    draw = ImageDraw.Draw(image)

    try:
        font = ImageFont.truetype(font_path, FONT_SIZE, index=0)
    except IOError:
        try:
            font = ImageFont.truetype(font_path, FONT_SIZE)
        except IOError:
            print(f"エラー: フォントファイルが読み込めませんでした: {font_path}")
            return None

    # --- ノイズを描画 ---
    for _ in range(15):
        start_point = (random.randint(0, IMAGE_WIDTH), random.randint(0, IMAGE_HEIGHT))
        end_point = (random.randint(0, IMAGE_WIDTH), random.randint(0, IMAGE_HEIGHT))
        line_color = (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))
        draw.line([start_point, end_point], fill=line_color, width=random.randint(1, 2))

    # --- 数字を描画 ---
    text_color = (random.randint(150, 255), random.randint(150, 255), random.randint(150, 255))
    x_pos = 20
    for char in captcha_text:
        char_image = Image.new('RGBA', (FONT_SIZE, FONT_SIZE), (0, 0, 0, 0))
        char_draw = ImageDraw.Draw(char_image)
        char_draw.text((0, 0), char, font=font, fill=text_color)

        rotated_char = char_image.rotate(random.randint(-25, 25), expand=1)

        y_pos = random.randint(5, 20)
        image.paste(rotated_char, (x_pos, y_pos), rotated_char)
        x_pos += FONT_SIZE - random.randint(5, 10)

    # --- ノイズを描画 ---
    for _ in range(5):
        start_point = (random.randint(0, IMAGE_WIDTH), random.randint(0, IMAGE_HEIGHT))
        end_point = (random.randint(0, IMAGE_WIDTH), random.randint(0, IMAGE_HEIGHT))
        line_color = (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))
        draw.line([start_point, end_point], fill=line_color, width=random.randint(1, 2))

    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

    file_path = os.path.join(OUTPUT_DIR, f"{captcha_text}.png")
    image.save(file_path)
    return file_path

# --- メイン処理 ---
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='ノイズ入り数字画像を生成します。')
    parser.add_argument('--font', type=str, default='gothic', choices=['gothic', 'mincho'],
                        help='使用するフォントの書体を指定します (gothicまたはmincho)。')
    args = parser.parse_args()

    font_name_map = {
        "gothic": "Hiragino Kaku Gothic ProN",
        "mincho": "Hiragino Mincho ProN"
    }

    try:
        selected_font_path = fm.findfont(fm.FontProperties(family=font_name_map[args.font]))
    except ValueError:
        print(f"エラー: 指定されたフォント '{font_name_map[args.font]}' がシステムに見つかりません。")
        print("Font Bookアプリでフォント名を確認し、スクリプト内のfont_name_mapを修正してください。")
        selected_font_path = None

    if selected_font_path:
        print(f"書体: {args.font} (自動検出されたパス: {selected_font_path})")
        print(f"{NUM_IMAGES_TO_GENERATE}枚のCAPTCHA画像を生成します...")
        for i in range(NUM_IMAGES_TO_GENERATE):
            created_file = create_captcha(selected_font_path)
            if created_file:
                print(f"[{i+1}/{NUM_IMAGES_TO_GENERATE}] {created_file} を作成しました。")
        print("生成が完了しました。")