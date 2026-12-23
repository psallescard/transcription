import json
from importlib.resources import files
from pathlib import Path
from textwrap import shorten
from time import time

from transcription.enums import TranscriptionStatus

ICON_PATH = str(files("transcription").joinpath("assets", "icon.png"))


def send_notification(status: TranscriptionStatus, info: dict) -> None:
    """
    Send a Windows notification about the transcription status.

    Args:
        status (TranscriptionStatus): The current status of the transcription.
        info (dict): A dictionary containing transcription information.
    """
    from winotify import Notification

    try:
        title = f"Transcription {status.value}"
        msg = f"{shorten(info.get('audio_file', ''), width=45, placeholder='...')}\n"

        # fmt: off
        match status:
            case TranscriptionStatus.IN_PROGRESS:
                msg += " · ".join([
                    f"{info.get('model', '')}",
                    f"{info.get('device', '')}",
                    f"{info.get('n_threads', '?')} threads"
                ])
            case TranscriptionStatus.COMPLETED:
                msg += " · ".join([
                    f"{info.get('processing_time_min', 0):.2f} min",
                    f"{info.get('processing_rate', 0):.2f}x"
                ])
            case TranscriptionStatus.FAILED:
                msg += f"{shorten(str(info.get('error', 'unknown error')), width=60, placeholder='...')}"
            case _:
                return

        Notification(app_id="Transcription App", title=title, msg=msg, icon=ICON_PATH).show()

    except Exception:
        pass


def save_json(info: dict, output_dir: Path, audio_name: str) -> None:
    """
    Save the transcription information in JSON format.

    Args:
        info (dict): A dictionary containing transcription information.
        output_dir (Path): The directory where the JSON file will be saved.
        audio_name (str): The name of the audio file.
    """
    output_path = Path(output_dir) / f"{audio_name}_transcription.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(info, f, ensure_ascii=False, indent=4)


def save_txt(transcription: str, output_dir: Path, audio_name: str) -> None:
    """
    Save the transcription in a text file for easier reading.

    Args:
        transcription (str): The transcription text.
        output_dir (Path): The directory where the text file will be saved.
        audio_name (str): The name of the audio file.
    """
    output_path = Path(output_dir) / f"{audio_name}_transcription.txt"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(transcription)


def time_function(func, *args, **kwargs):
    """Wrapper to compute time taken for a function."""
    start_time = time()
    result = func(*args, **kwargs)
    end_time = time()
    return result, end_time - start_time


def print_initial_info(info: dict) -> None:
    """
    Print initial information about the transcription process.

    Args:
        info (dict): A dictionary containing transcription information.
    """
    print("\n" + " --" * 20)
    print(f"Audio file: {info['audio_file']}")
    print(f"Model: {info['model']}")
    print(f"Language: {info['language']}")
    print(f"Device: {info['device']}")
    print(f"Threads: {info['n_threads']}")


def print_results(audio: Path, info: dict, output_dir: Path):
    """
    Print the results of the transcription process.

    Args:
        audio (Path): The path to the audio file.
        info (dict): A dictionary containing transcription information.
        output_dir (Path): The directory where the transcription was saved.
    """
    print("\n" + " --" * 20)
    print(f"Audio file: {audio.name}")
    print(f"Length: {info['duration_min']:.2f} min")
    print(f"Transcribed in: {info['processing_time_min']:.2f} min")
    print(f"Processing vs Length rate: {info['processing_rate']:.2f}x.")
    print(f"Transcription saved to: {output_dir / f'{audio.stem}_transcription.txt'}")
