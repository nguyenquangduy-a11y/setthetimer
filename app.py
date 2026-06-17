import time
import threading
import requests
import speech_recognition as sr
import pyttsx3
import os
import vosk

# Set Vosk log level to -1 to turn off all diagnostic messages
vosk.SetLogLevel(-1)

def say(text):
    """Speaks the text locally by initializing a fresh engine on the calling thread."""
    print(f"Bot: {text}")
    try:
        # Create a fresh engine instance bound explicitly to the current thread
        local_engine = pyttsx3.init()
        local_engine.setProperty('rate', 175)    # Speed of speech
        local_engine.setProperty('volume', 1.0)  # Volume (0.0 to 1.0)
        
        local_engine.say(text)
        local_engine.runAndWait()
        
        # Clean up the local reference immediately
        del local_engine
    except Exception as e:
        print(f"[TTS Error] Could not vocalize: {e}")

# --- 2. Timer Announcement Logic ---
def announce_timer(minutes, seconds):
    announcement = 'Times up on your '
    if minutes > 0:
        announcement += f'{minutes} minute '
    if seconds > 0:
        announcement += f'{seconds} second '
    announcement += 'timer.'
    say(announcement)

def create_timer(total_seconds):
    minutes, seconds = divmod(total_seconds, 60)
    threading.Timer(total_seconds, announce_timer, args=[minutes, seconds]).start()
    announcement = ''
    if minutes > 0:
        announcement += f'{minutes} minute '
    if seconds > 0:
        announcement += f'{seconds} second '    
    announcement += 'timer started.'
    say(announcement)

def get_timer_time(text):
    url = 'http://127.0.0.1:5000/get_time'
    body = {'text': text}
    try:
        response = requests.post(url, json=body)
        if response.status_code == 200:
            return response.json().get('seconds', 0)
    except Exception:
        pass
    return 0

def process_text(text):
    print(f"You said: {text}")
    seconds = get_timer_time(text)
    if seconds > 0:
        create_timer(seconds)

# --- 3. Continuous Local Microphone Listening ---
def callback(recognizer, audio):
    """This function is called automatically in the background whenever speech is detected."""
    try:
        text = recognizer.recognize_vosk(audio)
        
        if text:
            text = text.strip()
            if text:
                process_text(text)
                
    except sr.UnknownValueError:
        pass 
    except sr.RequestError as e:
        print(f"Error; {e}")

# Setup Speech Recognition background listener
r = sr.Recognizer()
m = sr.Microphone()

print("Adjusting for ambient noise... please wait.")
with m as source:
    r.adjust_for_ambient_noise(source)

print("Listening... speak your timer request!")
stop_listening = r.listen_in_background(m, callback)

# Keep main program running
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    stop_listening(wait_for_stop=False)