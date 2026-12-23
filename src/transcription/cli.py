import argparse
from pathlib import Path

from transcription.core import transcribe_audio
from transcription.enums import (
    DeviceType,
    ModelSize,
    TranscriptionStatus,
    get_enum_values,
)
from transcription.utils import (
    print_initial_info,
    print_results,
    save_json,
    save_txt,
    send_notification,
    time_function,
)


def parse_args():
    parser = argparse.ArgumentParser(
        prog="transcribe",
        description="Transcribe audio files using OpenAI's Whisper model.",
    )
    parser.add_argument(
        "audio_file", type=str, help="Path to the audio file to transcribe."
    )
    parser.add_argument(
        "--model",
        type=str,
        default="large-v3-turbo",
        choices=get_enum_values(ModelSize),
        help="Size of the Whisper model to use. Default is 'large-v3-turbo'.",
    )
    parser.add_argument(
        "--language",
        type=str,
        default="pt",
        help="Language of the audio file. Default is 'pt'.",
    )
    parser.add_argument(
        "--initial-prompt",
        type=str,
        default=None,
        help="Optional initial prompt for transcription.",
    )
    parser.add_argument(
        "--hotwords",
        type=str,
        default=None,
        help="Optional hotwords to bias the transcription.",
    )
    parser.add_argument(
        "--device",
        type=str,
        default="cpu",
        choices=get_enum_values(DeviceType),
        help="Device to run the model on. Default is 'cpu'.",
    )
    parser.add_argument(
        "--n-threads",
        type=int,
        default=8,
        help="Number of threads to use for inference. Default is 8.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output the transcription in JSON format. Default is False.",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default=None,
        help="Path to the output directory. If not provided, the input file directory will be used.",
    )
    parser.add_argument(
        "--log-progress",
        action="store_true",
        help="Whether to log progress during transcription. Default is False.",
    )
    parser.add_argument(
        "--print",
        action="store_true",
        help="Whether to print the transcription to the console. Default is False.",
    )
    parser.add_argument(
        "--notify",
        action="store_true",
        help="Whether to send a system notification when the transcription is complete. Default is False.",
    )

    return parser.parse_args()


def main():
    args = parse_args()
    audio = Path(args.audio_file)
    output_dir = Path(args.output_dir) if args.output_dir else audio.parent
    status = TranscriptionStatus.IN_PROGRESS

    # Useful information for notifications and logging
    info = {
        "audio_file": audio.name,
        "model": args.model,
        "language": args.language,
        "device": args.device,
        "n_threads": args.n_threads,
    }

    try:
        if not audio.exists():
            raise FileNotFoundError(f"'{args.audio_file}' does not exist.")

        if not audio.is_file():
            raise ValueError(f"'{args.audio_file}' is not a valid file.")

        print_initial_info(info)
        if args.notify:
            send_notification(status, info)

        result, time_taken = time_function(
            transcribe_audio,
            audio_path=args.audio_file,
            model_size=args.model,
            language=args.language,
            hotwords=args.hotwords,
            device=args.device,
            n_threads=args.n_threads,
            initial_prompt=args.initial_prompt,
            log_progress=args.log_progress,
        )

        lines = [
            # format: [mm:ss]: transcribed text
            f"[{int(s['start']) // 60:02d}:{int(s['start']) % 60:02d}] {s['text']}"
            for s in result["segments"]
        ]
        transcription = "\n".join(lines)

        # Save the transcription and JSON info to the specified output directory
        output_dir.mkdir(parents=True, exist_ok=True)
        save_txt(transcription, output_dir, audio.stem)
        if args.json:
            save_json(result, output_dir, audio.stem)

        # Calculate metrics in minutes
        info["duration_min"] = result["duration"] / 60
        info["processing_time_min"] = time_taken / 60
        info["processing_rate"] = (
            info["duration_min"] / info["processing_time_min"]
            if info["processing_time_min"] > 0
            else float("inf")
        )

        status = TranscriptionStatus.COMPLETED
        if args.print:
            print(transcription)
        print_results(audio, info, output_dir)

    except Exception as e:
        print(f"Error during transcription: {e}")
        status = TranscriptionStatus.FAILED
        info["error"] = str(e)

    finally:
        if args.notify:
            send_notification(status, info)

    return 0 if status == TranscriptionStatus.COMPLETED else 1


if __name__ == "__main__":
    raise SystemExit(main())
