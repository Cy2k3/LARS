from gui import launch_gui
from voice_engine import speak

def main():
    speak("Hello, I'm LARS. How can I help you today?")
    print("Hello, I'm LARS. How can I help you today?")
    launch_gui()

if __name__ == "__main__":
    main()