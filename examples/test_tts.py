"""Simple Supertonic TTS test — male English voice."""

from pathlib import Path

from supertonic import TTS

OUTPUT_DIR = Path("outputs")
DIALOGUES = [
    "Identify pump types and their operating principles",
    "Explain flow vs pressure characteristics",
    "Recognize cavitation and inlet line issues",
]


def main() -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)

    print("Loading Supertonic TTS (first run downloads models from Hugging Face)...")
    tts = TTS(auto_download=True)

    # M1 = default male preset voice (M3, M4, M5 also available)
    style = tts.get_voice_style(voice_name="M1")

    print(f"\nSynthesizing {len(DIALOGUES)} lines with male voice M1 (English)...\n")

    for i, text in enumerate(DIALOGUES, start=1):
        print(f"[{i}/{len(DIALOGUES)}] {text}")

        wav, duration = tts.synthesize(
            text=text,
            lang="en",
            voice_style=style,
            total_steps=8,
            speed=1.05,
        )

        out_path = OUTPUT_DIR / f"dialogue_{i:02d}.wav"
        tts.save_audio(wav, str(out_path))
        print(f"    -> Saved {out_path} ({duration[0]:.2f}s)\n")

    print("Done! WAV files are in the outputs/ folder.")


if __name__ == "__main__":
    main()
