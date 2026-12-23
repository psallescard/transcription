from faster_whisper import WhisperModel

from transcription.enums import DeviceType, ModelSize, get_enum_values


def transcribe_audio(
    audio_path: str,
    model_size: str = "large-v3-turbo",
    device: str = "cpu",
    n_threads: int = 8,
    initial_prompt: str | None = None,
    language: str = "pt",
    hotwords: str | None = None,
    log_progress: bool = False,
) -> dict:
    """
    Transcribe an audio file using the faster-whisper library.

    Args:
        audio_path (str): Path to the audio file to be transcribed.
        model_size (str): Size of the Whisper model to use. Default is "large-v3-turbo".
        device (str): Device to run the model on. Default is "cpu".
        n_threads (int): Number of threads to use for inference. Default is 8.
        initial_prompt (str | None): Optional initial prompt for transcription.
        language (str): Language of the audio file. Default is "pt".
        hotwords (str | None): Optional hotwords to bias the transcription.
        log_progress (bool): Whether to log progress during transcription. Default is True.

    Returns:
        dict: A dictionary containing the transcribed text and additional information.
    """
    if device not in get_enum_values(DeviceType):
        raise ValueError("Invalid device. Choose 'cpu' or 'cuda'.")

    sizes = get_enum_values(ModelSize)
    if model_size not in sizes:
        raise ValueError(
            "Invalid model size. Choose from 'tiny', 'base', 'small', 'medium', 'large-v3', or 'large-v3-turbo'."
        )

    compute_type = "int8" if device == "cpu" else "int8_float16"

    model = WhisperModel(
        model_size,
        device=device,
        compute_type=compute_type,
        cpu_threads=n_threads,
    )

    segments, info = model.transcribe(
        audio_path,
        language=language,
        beam_size=5,
        task="transcribe",
        condition_on_previous_text=False,
        vad_filter=True,
        log_progress=log_progress,
        initial_prompt=initial_prompt,
        hotwords=hotwords,
    )

    # Convert segments to a list to ensure they can be iterated multiple times
    segments = list(segments)

    return {
        "transcription": " ".join(s.text.strip() for s in segments),
        "language": info.language,
        "duration": info.duration,
        "segments": [
            {"start": s.start, "end": s.end, "text": s.text.strip()} for s in segments
        ],
    }
