

import os
import asyncio

import speech_recognition  as sr
from openai import OpenAI, AsyncOpenAI
from openai.helpers import LocalAudioPlayer

from dotenv import load_dotenv

load_dotenv()


# for index, name in enumerate(sr.Microphone.list_microphone_names()):
#     print("Microphone with name \"{1}\" found for `Microphone(device_index={0})`".format(index, name))

client = OpenAI(api_key=os.getenv('OPENROUTER_API_KEY'), base_url='https://openrouter.ai/api/v1')

openai = AsyncOpenAI(api_key=os.getenv('OPENROUTER_API_KEY'))

def call_llm(speech:str):
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": speech}],
    )
    return response.choices[0].message.content


async def text_to_speech(speech:str) -> None:
    async with openai.audio.speech.with_streaming_response.create(
        model="gpt-4o-mini-tts",
        voice="coral",
        input= speech,
        instructions="Speak in a cheerful and positive tone.",
        response_format="pcm",
    ) as response:
        await LocalAudioPlayer().play(response)

# obtain audio from the microphone
r = sr.Recognizer()
with sr.Microphone() as source: ## default microphone
# with sr.Microphone(device_index=25) as source: ## specific device by getting above script
    # Noise cancellation
    r.adjust_for_ambient_noise(source)
    r.pause_threshold = 2 # pause for 2 seconds to speak user

    print("Say Something:")
    audio = r.listen(source)

print("processing audio...")

# recognize speech 
try:
    speech = r.recognize_google(audio)
    print("You said: " + speech)
    print("processing...")
    response = call_llm(speech=speech)
    
    asyncio.run(text_to_speech(speech=response))

except sr.UnknownValueError:
    print("Google Speech Recognition could not understand audio")
except sr.RequestError as e:
    print("Could not request results from Google Speech Recognition service; {0}".format(e))



