import pyttsx3
import threading
import speech_recognition as sr
import queue
import time

# Initialize text-to-speech engine in a dedicated thread
speech_queue = queue.Queue()
speech_lock = threading.Lock()
skip_flag = threading.Event()
engine = None
engine_thread = None

def init_engine():
    global engine
    engine = pyttsx3.init()
    engine.setProperty('rate', 175)

def speech_worker():
    """Dedicated thread to handle speech synthesis."""
    init_engine()
    while True:
        try:
            text = speech_queue.get(timeout=1.0)
            with speech_lock:
                if not skip_flag.is_set():
                    engine.say(text)
                    engine.runAndWait()
                skip_flag.clear()
            speech_queue.task_done()
        except queue.Empty:
            continue
        except Exception as e:
            print(f"Speech error: {e}")
            time.sleep(0.1)  # Prevent tight loop on errors

def start_engine():
    global engine_thread
    if engine_thread is None:
        engine_thread = threading.Thread(target=speech_worker, daemon=True)
        engine_thread.start()

def set_skip_flag(state: bool):
    """Set or clear the speech skip flag."""
    if state:
        skip_flag.set()
    else:
        skip_flag.clear()

def speak(text):
    """Queue the given text for speech synthesis."""
    start_engine()
    speech_queue.put(text)

def skip_speech():
    """Interrupt the current speech immediately."""
    set_skip_flag(True)
    with speech_lock:
        try:
            if engine:
                engine.stop()
                # Clear the speech queue
                while not speech_queue.empty():
                    try:
                        speech_queue.get_nowait()
                        speech_queue.task_done()
                    except queue.Empty:
                        break
        except Exception as e:
            print(f"Skip speech error: {e}")

def listen():
    """Capture voice input from microphone and transcribe to text."""
    recognizer = sr.Recognizer()
    mic = sr.Microphone()

    with mic as source:
        print("Listening...")
        recognizer.adjust_for_ambient_noise(source)
        try:
            audio = recognizer.listen(source, timeout=5)
        except sr.WaitTimeoutError:
            return "No input detected."

    try:
        return recognizer.recognize_google(audio)
    except sr.UnknownValueError:
        return "Sorry, I didn't catch that."
    except sr.RequestError:
        return "Network error. Please try again."