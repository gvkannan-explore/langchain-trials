import os
from base64 import b64encode

from dotenv import find_dotenv, load_dotenv
from langchain.chat_models import init_chat_model
from rich import print as rprint

rprint(os.getcwd())

load_dotenv(find_dotenv())

model = init_chat_model(
    model="gpt-6-luna",
)

message = {
    "role": "user",
    "content": [
        {"type": "text", "text": "Describe the contents of the image"},
        {
            "type": "image",
            "url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/c/c1/Starburst_in_NGC_4449_%28captured_by_the_Hubble_Space_Telescope%29.jpg/500px-Starburst_in_NGC_4449_%28captured_by_the_Hubble_Space_Telescope%29.jpg?utm_source=commons.wikimedia.org&utm_campaign=imageinfo&utm_content=thumbnail",
        },
    ],
}

response = model.invoke([message])
rprint("Response: ", response.content)


message = {
    "role": "user",
    "content": [
        {"type": "text", "text": "Describe the content within the image"},
        {
            "type": "image",
            "base64": b64encode(
                open("src/langchain_tutorial/500px-Rotmilan_IMG_7373.jpg", "rb").read()
            ).decode(),
            "mime_type": "image/jpg",
        },
    ],
}


response = model.invoke([message])
rprint("Base64 Response: ", response.content)
