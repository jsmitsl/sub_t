import os
import whisper
from whisper.utils import get_writer


audio_file_path = "mn.m4a"  # Replace with the path to your audio file
output_dir = "./"
# model_sizes = ["tiny", "base", "small", "medium", "large"]

def transcribe_audio(audio_path, model_size="base")-> dict[str, str]:
    try:
        # Verificar si el archivo de audio existe
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Audio file not found: {audio_path}")

        # Cargar el modelo de Whisper
        model = whisper.load_model(model_size)

         # Transcribir el audio sin GPU (fp16=False) para evitar problemas de compatibilidad
        result = model.transcribe(audio_path, fp16=False)

        text = result['text']
        language = result['language']

        return {"text": text, "language": language}
    except Exception as e:
        print(f"Error al transcribir el audio {audio_path}: {e}")
        return None

def transcribe_to_srt(audio_path, output_path, model_size="base"):
    """
    Transcribe audio and save as SRT subtitle file.
    
    Args:
        audio_path (str): Path to audio file
        output_path (str): Path to save SRT file
        model_size (str): Whisper model size
    """
    model = whisper.load_model(model_size)
    result = model.transcribe(audio_path)
    
    # Generate SRT content
    srt_content = ""
    for i, segment in enumerate(result["segments"], start=1):
        start_time = format_timestamp(segment["start"])
        end_time = format_timestamp(segment["end"])
        text = segment["text"].strip()
        
        srt_content += f"{i}\n"
        srt_content += f"{start_time} --> {end_time}\n"
        srt_content += f"{text}\n\n"
    
    # Save SRT file
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(srt_content)
    
    print(f"SRT file saved: {output_path}")

def format_timestamp(seconds):
    """Convert seconds to SRT timestamp format (HH:MM:SS,mmm)."""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds % 1) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

if __name__ == "__main__":

    # Transcribe the audio file 
    transcribed_text = transcribe_audio(audio_file_path)

    # Guardar la transcripción en un archivo de texto
    if transcribed_text:
        # Crear un nombre de archivo para la transcripción basado en el nombre del archivo de audio
        text_file_path = os.path.splitext(audio_file_path)[0] + '_transcription.txt'

        # Guardar la transcripción en un archivo de texto
        with open(text_file_path, "w", encoding="utf-8") as f:
            f.write(transcribed_text["text"])

        print(f"Transcripción guardada en: {text_file_path}")
    else:
        print("No se pudo transcribir el audio.")