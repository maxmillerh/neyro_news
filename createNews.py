from yandex_ai_studio_sdk import AIStudio
from dotenv import load_dotenv
import os
import pathlib
import requests

load_dotenv()

# Инициализация SDK
sdk = AIStudio(
    folder_id=os.getenv("FOLDER_ID"),
    auth=os.getenv("API_KEY")
)

# Генерация текста
text_model = sdk.models.completions("yandexgpt").configure(temperature=0.5)
text_result = text_model.run("Напиши текст одной актуальной новости без лишних комментариев")
generated_text = text_result.alternatives[0].text
print("Сгенерированный текст:", generated_text)

# Настройка генерации изображений 
image_model = (
    sdk.models.image_generation("yandex-art")
    .configure(width_ratio=1, height_ratio=1, seed=42)
)

# Промпт для изображения
image_prompt = (
    f"нарисуй: '{generated_text}'. "
    "Стиль: реализм"
)
print("Генерация изображения...")

try:
    # Асинхронная генерация изображения
    operation = image_model.run_deferred(image_prompt)
    print("Ожидание завершения генерации...")
    result = operation.wait()

    # Сохранение результата
    if result and result.image_bytes:
        output_path = pathlib.Path("generated_image.png")
        with open(output_path, "wb") as f:
            f.write(result.image_bytes)
        print(f"Изображение успешно сгенерировано и сохранено как '{output_path}'")
    else:
        print("Не удалось сгенерировать изображение: пустой результат")

except Exception as e:
    print(f"Ошибка при генерации изображения: {e}")


# Отправка в тг
def send_to_telegram(text, image_path, bot_token, chat_id):
    url = f"https://api.telegram.org/bot{bot_token}/sendPhoto"
    try:
        with open(image_path, "rb") as photo:
            files = {"photo": photo}
            data = {"chat_id": chat_id, "caption": text}
            response = requests.post(url, files=files, data=data)
        if response.status_code == 200:
            print("Пост успешно отправлен")
            return True
        else:
            print(f"Ошибка отправки в Telegram: {response.status_code}")
            print("Ответ сервера:", response.text)
            return False
    except Exception as e:
        print(f"Исключение при отправке в Telegram: {e}")
        return False

# отправка
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHANNEL_ID = os.getenv("TELEGRAM_CHANNEL_ID")


if TELEGRAM_BOT_TOKEN and TELEGRAM_CHANNEL_ID:
    send_success = send_to_telegram(
        generated_text,
        "generated_image.png",
        TELEGRAM_BOT_TOKEN,
        TELEGRAM_CHANNEL_ID
    )
    if send_success:
        print("Пост опубликован")
    else:
        print("Не удалось опубликовать")
else:
    print("Не заданы TELEGRAM_BOT_TOKEN или TELEGRAM_CHANNEL_ID в .env")