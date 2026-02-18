from yandex_ai_studio_sdk import AIStudio
from dotenv import load_dotenv
import os
import pathlib

load_dotenv()

# Инициализация SDK
sdk = AIStudio(
    folder_id=os.getenv("FOLDER_ID"),
    auth=os.getenv("API_KEY")
)

# Генерация текста
text_model = sdk.models.completions("yandexgpt").configure(temperature=0.5)
text_result = text_model.run("Что такое небо?")
generated_text = text_result.alternatives[0].text
print("Сгенерированный текст:", generated_text)

# Настройка модели генерации изображений 
image_model = (
    sdk.models.image_generation("yandex-art")
    .configure(width_ratio=1, height_ratio=1, seed=42)
)

# Промпт для изображения
image_prompt = (
    f"Художественная иллюстрация на тему: '{generated_text}'. "
    "Стиль: цифровая живопись, яркие цвета, детализированный фон, высокое качество"
)
print("Генерация изображения через Yandex ART...")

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
