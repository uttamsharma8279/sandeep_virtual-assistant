import speech_recognition as sr
import webbrowser
import pyttsx3
# import musiclibrary
from dotenv import load_dotenv
import os
from groq import Groq
import yt_dlp

# Load environment variables
load_dotenv()

# Initialize once
recognizer = sr.Recognizer()
client = Groq(api_key=os.getenv('GROQ_API_KEY'))


def speak(text):
    """Convert text to speech"""
    engine = pyttsx3.init()
    engine.say(text)
    engine.runAndWait()
    engine.stop()


def ai_process(command):
    """Process command using Groq AI"""
    try:
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": "You are Sandeep, a helpful virtual assistant. Give brief, concise responses suitable for voice output. Keep answers under 50 words unless asked for details."
                },
                {
                    "role": "user",
                    "content": command
                }
            ],
            model="llama-3.3-70b-versatile",  # Updated model
            temperature=0.7,
            max_tokens=200
        )
        return chat_completion.choices[0].message.content
    except Exception as e:
        return f"Sorry, I encountered an error: {str(e)}"


def play_youtube_music(song_name):
    """Search and play music on YouTube"""
    try:
        speak(f"Searching for {song_name}")

        # Configure yt-dlp to search YouTube
        ydl_opts = {
            'format': 'best',
            'noplaylist': True,
            'extract_flat': True,
            'quiet': True,
            'no_warnings': True
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # Search for the song
            search_results = ydl.extract_info(f"ytsearch1:{song_name}", download=False)

            if search_results and 'entries' in search_results and search_results['entries']:
                video_url = f"https://www.youtube.com/watch?v={search_results['entries'][0]['id']}"
                speak(f"Playing {song_name}")
                webbrowser.open(video_url)
                return True
            else:
                speak("Sorry, couldn't find that song")
                return False

    except Exception as e:
        speak("Sorry, couldn't play the song")
        print(f"Error: {e}")
        return False

def process_command(command):
    """Process voice commands"""
    cmd = command.lower()

    if "open google" in cmd:
        speak("Opening Google")
        webbrowser.open("https://google.com")

    elif "open youtube" in cmd:
        speak("Opening YouTube")
        webbrowser.open("https://youtube.com")

    elif "open gfg" in cmd or "open geeks for geeks" in cmd:
        speak("Opening GeeksforGeeks")
        webbrowser.open("https://geeksforgeeks.org")

    elif cmd.startswith("play"):
        play_youtube_music(cmd.split(" ")[1])

    elif "stop" in cmd or "exit" in cmd or "quit" in cmd:
        speak("Goodbye!")
        return False

    else:
        # Let AI handle unknown commands
        print("Processing with AI...")
        response = ai_process(command)
        print(f"AI Response: {response}")
        speak(response)

    return True


if __name__ == "__main__":
    speak("Initializing Sandeep")
    print("Say 'Sandeep' to activate. Say 'exit' to quit.")

    running = True
    while running:
        try:
            with sr.Microphone() as source:
                print("Listening...")
                audio = recognizer.listen(source, timeout=10, phrase_time_limit=5)

            wake_word = recognizer.recognize_google(audio)
            print(f"You said: {wake_word}")

            if "sandeep" in wake_word.lower():
                speak("Yes")
                # Listen for actual command
                with sr.Microphone() as source:
                    print("Sandeep Active...!")
                    audio = recognizer.listen(source, timeout=10, phrase_time_limit=5)

                command = recognizer.recognize_google(audio)
                print(f"Command: {command}")
                running = process_command(command)

            elif "exit" in wake_word.lower() or "quit" in wake_word.lower():
                speak("Shutting down")
                running = False

        except sr.WaitTimeoutError:
            print("Listening timed out")
        except sr.UnknownValueError:
            print("Could not understand audio")
        except sr.RequestError as e:
            print(f"Could not request results; {e}")