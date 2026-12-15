from fastapi import FastAPI, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from openai import OpenAI
import base64
from dotenv import load_dotenv
from prompt import SYSTEM_PROMPT

#Load data from environment variables (OpenAI_API_KEY will be loaded automatically)
load_dotenv()

# Initialise a Fast API Client to recive user requests via APIs
app = FastAPI()

# Initialize an OpenAI client to communicate with OpenAI models via APIs.
client = OpenAI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

#The API that recives requests from the user interface. 
# Receives an audio file and session ID as input from the user interface.
@app.post("/assistant")
async def assistant(file: UploadFile, session_id: str = Form("default")):
    user_prompt_text = await transcribe_audio(audioFile=file)
    ai_response = await getAIResponse(user_prompt=user_prompt_text)
    response_audio = await convertTextToSpeech(text=ai_response)

    return JSONResponse({
        "transcript": user_prompt_text,
        "response": ai_response,
        "audio_base64": response_audio
    })

async def transcribe_audio(audioFile: UploadFile):
    # Send the uploaded bytes straight to Whisper (no temp file, so it also works on Windows)
    content = await audioFile.read()
    print("Transcribing audio...")
    transcript = client.audio.transcriptions.create(
        model="whisper-1",
        file=(audioFile.filename or "audio.webm", content),
    )
    return transcript.text

async def getAIResponse(user_prompt: str):
    # Get GPT response
    print("Fetching Response from AI...")
    completion = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ]
    )
    ai_response = completion.choices[0].message.content
    return ai_response

async def convertTextToSpeech(text):
    print("Converting AI Response to Speech...")
    speech = client.audio.speech.create(
        model="gpt-4o-mini-tts",
        input=text,
        voice="onyx",
        instructions="Speak in an adventurous tone with Indian English Accent"
    )
    audio_bytes = speech.read()
    audio_b64 = base64.b64encode(audio_bytes).decode("utf-8")
    return audio_b64
