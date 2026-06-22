from gtts import gTTS
from playsound import playsound
import os
import tempfile

def speak_ml(text):
    # Create a temporary mp3 file
    with tempfile.NamedTemporaryFile(delete=True, suffix=".mp3") as fp:
        tts = gTTS(text=text, lang='ml')
        tts.save(fp.name)
        playsound(fp.name)  # This blocks until done

# Example usage
speak_ml("സ്മാർട്ട് സാക്ക് മോണിറ്ററിംഗ് സിസ്റ്റത്തിലേക്ക് സ്വാഗതം")
