
import whisper
import os
import json
from pathlib import Path


def transcribe_file(
    audio_path,
    model_size="base",
    language=None,
    output_format="txt",
    output_dir=None
):
    """
    Transcribe un archivo de audio y guarda el resultado.
    Retorna información del archivo generado.
    """

    audio_path = Path(audio_path)

    # Validar archivo
    if not audio_path.is_file():
        raise FileNotFoundError(
            f"Archivo no encontrado: {audio_path}"
        )

    # Directorio de salida
    if output_dir:
        output_dir = Path(output_dir)
    else:
        output_dir = audio_path.resolve().parent

    output_dir.mkdir(parents=True, exist_ok=True)

    # Validar formato
    formatos = ["txt", "json", "srt", "vtt"]

    if output_format not in formatos:
        raise ValueError("Formato de salida no válido")

    # Cargar modelo
    model = whisper.load_model(model_size)

    # Configurar transcripción
    transcribe_kwargs = {}

    if language:
        transcribe_kwargs["language"] = language

    result = model.transcribe(
        str(audio_path),
        **transcribe_kwargs
    )

    # Nombre del archivo de salida
    output_path = output_dir / audio_path.stem

    # Guardar resultado
    if output_format == "txt":

        with open(
            f"{output_path}.txt",
            "w",
            encoding="utf-8"
        ) as file:
            file.write(result["text"])

    elif output_format == "json":

        with open(
            f"{output_path}.json",
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(
                result,
                file,
                indent=2,
                ensure_ascii=False
            )

    elif output_format == "srt":

        content = generate_srt(result["segments"])

        with open(
            f"{output_path}.srt",
            "w",
            encoding="utf-8"
        ) as file:
            file.write(content)

    elif output_format == "vtt":

        content = generate_vtt(result["segments"])

        with open(
            f"{output_path}.vtt",
            "w",
            encoding="utf-8"
        ) as file:
            file.write(content)

    # Información del resultado
    segments = result["segments"]

    duration = (
        segments[-1]["end"] if segments else 0
    )

    return {
        "text": result["text"],
        "language": result["language"],
        "duration": duration,
        "output_path": f"{output_path}.{output_format}"
    }


def generate_srt(segments):

    srt = ""

    for i, segment in enumerate(segments, start=1):

        start = format_timestamp(segment["start"])
        end = format_timestamp(segment["end"])

        text = segment["text"].strip()

        srt += f"{i}\n{start} --> {end}\n{text}\n\n"

    return srt


def generate_vtt(segments):

    vtt = "WEBVTT\n\n"

    for segment in segments:

        start = format_vtt_timestamp(segment["start"])
        end = format_vtt_timestamp(segment["end"])

        text = segment["text"].strip()

        vtt += f"{start} --> {end}\n{text}\n\n"

    return vtt


def format_timestamp(seconds):

    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds % 1) * 1000)

    return (
        f"{hours:02d}:{minutes:02d}:"
        f"{secs:02d},{millis:03d}"
    )


def format_vtt_timestamp(seconds):

    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds % 1) * 1000)

    return (
        f"{hours:02d}:{minutes:02d}:"
        f"{secs:02d}.{millis:03d}"
    )
