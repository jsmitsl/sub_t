import whisper
import argparse
import os
import json
from pathlib import Path
from datetime import datetime

def transcribe_file(
    audio_path,
    model_size="base",
    language=None,
    output_format="txt",
    output_dir=None
):
    """
    Transcribe un archivo de audio con opciones de salida integrales.
    
    Args:
        audio_path: Ruta al archivo de audio
        model_size: Tamaño del modelo Whisper
        language: Código de idioma (opcional; se detecta automáticamente si es None)
        output_format: Formato de salida (txt, json, srt, vtt)
        output_dir: Directorio de salida (predeterminado: el mismo que el del archivo de audio)
    """
    # Validando archivo de entrada
    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"Archivo no encontrado: {audio_path}")
    
    # Crear directorio de salida si no existe
    if output_dir is None:
        output_dir = os.path.dirname(os.path.abspath(audio_path))
    os.makedirs(output_dir, exist_ok=True)
    
    # Cargar modelo
    print(f"Loading Whisper model: {model_size}")
    model = whisper.load_model(model_size)
    
    # Transcribir
    print(f"Transcribing: {audio_path}")
    transcribe_kwargs = {}
    if language:
        transcribe_kwargs["language"] = language
    
    result = model.transcribe(audio_path, **transcribe_kwargs)
    
    # Generar nombre de archivo de salida
    base_name = Path(audio_path).stem
    output_path = os.path.join(output_dir, base_name)
    
    # Guardar según formato
    if output_format == "txt":
        with open(f"{output_path}.txt", "w", encoding="utf-8") as f:
            f.write(result["text"])
    
    elif output_format == "json":
        with open(f"{output_path}.json", "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
    
    elif output_format == "srt":
        srt_content = generate_srt(result["segments"])
        with open(f"{output_path}.srt", "w", encoding="utf-8") as f:
            f.write(srt_content)
    
    elif output_format == "vtt":
        vtt_content = generate_vtt(result["segments"])
        with open(f"{output_path}.vtt", "w", encoding="utf-8") as f:
            f.write(vtt_content)
    
    print(f"✓ Transcripcion guardada: {output_path}.{output_format}")
    print(f"  Lenguaje: {result['language']}")
    if result["segments"]:
        print(f"  Duracion: {result['segments'][-1]['end']:.2f}s")
    else:
        print("  No se detectaron segmentos de audio.")
    
    return result

def generate_srt(segments):
    """Generar contenido de subtítulos SRT."""
    srt = ""
    for i, segment in enumerate(segments, start=1):
        start = format_timestamp(segment["start"])
        end = format_timestamp(segment["end"])
        text = segment["text"].strip()
        srt += f"{i}\n{start} --> {end}\n{text}\n\n"
    return srt

def generate_vtt(segments):
    """Generar contenido de subtítulos VTT."""
    vtt = "WEBVTT\n\n"
    for segment in segments:
        start = format_vtt_timestamp(segment["start"])
        end = format_vtt_timestamp(segment["end"])
        text = segment["text"].strip()
        vtt += f"{start} --> {end}\n{text}\n\n"
    return vtt

def format_timestamp(seconds):
    """Formato timestamp para SRT."""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds % 1) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

def format_vtt_timestamp(seconds):
    """Formato timestamp para VTT."""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds % 1) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millis:03d}"

def main():
    parser = argparse.ArgumentParser(
        description="Transcribir archivos de audio usando OpenAI Whisper"
    )
    parser.add_argument("audio", help="Ruta al archivo de audio")
    parser.add_argument(
        "--model",
        default="base",
        choices=["tiny", "base", "small", "medium", "large"],
        help="Whisper model size"
    )
    parser.add_argument(
        "--language",
        default=None,
        help="Language code (e.g., 'en', 'zh', 'es')"
    )
    parser.add_argument(
        "--output-format",
        default="txt",
        choices=["txt", "json", "srt", "vtt"],
        help="Output format"
    )
    parser.add_argument(
        "--output-dir",
        default=None,
        help="Output directory"
    )
    
    args = parser.parse_args()
    
    transcribe_file(
        args.audio,
        model_size=args.model,
        language=args.language,
        output_format=args.output_format,
        output_dir=args.output_dir
    )

if __name__ == "__main__":
    main()