
from yandex_ai_studio_sdk import AIStudio
from dotenv import load_dotenv
import os

load_dotenv()

sdk = AIStudio(
    folder_id=os.getenv("FOLDER_ID"),
    auth=os.getenv("API_KEY")  
)

model = sdk.models.completions("yandexgpt")
model = model.configure(temperature=0.5)

result = model.run("Что такое небо?")


print(result.alternatives[0].text)


