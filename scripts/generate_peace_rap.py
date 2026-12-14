"""Generate one 30-second peace rap with ACE-Step turbo and no language model."""
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = ROOT / "engines" / "acestep" / "upstream"
CHECKPOINTS = ROOT / "data" / "acestep" / "checkpoints"
OUTPUT = ROOT / "data" / "generations" / "peace-rap"

os.environ.setdefault("ACESTEP_CHECKPOINTS_DIR", str(CHECKPOINTS))
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
sys.path.insert(0, str(UPSTREAM))

LYRICS = """[Verse]
Na calma da rua o verso chega leve
Sem pressa, sem briga, o peito se escreve
A paz não é fuga, é ponte que se ergue
Um passo de cada vez, e o medo se derrete

[Chorus]
Rap da paz, deixa o som te envolver
Mão aberta, olhar firme, dá pra conviver
Sem gritar mais alto, dá pra se entender
O beat caminha e a gente vai viver
"""


def main():
    from acestep.handler import AceStepHandler
    from acestep.inference import GenerationConfig, GenerationParams, generate_music

    OUTPUT.mkdir(parents=True, exist_ok=True)
    handler = AceStepHandler()
    started = time.perf_counter()
    message, ok = handler.initialize_service(
        project_root=str(UPSTREAM),
        config_path="acestep-v15-turbo",
        device="mps",
        use_flash_attention=False,
        compile_model=False,
        offload_to_cpu=False,
        quantization=None,
        use_mlx_dit=True,
    )
    loaded = time.perf_counter()
    print(message)
    if not ok:
        return 1

    params = GenerationParams(
        caption="Brazilian Portuguese boom bap rap about peace, warm vocal, soft drums, mellow bass, hopeful, no aggression",
        lyrics=LYRICS,
        vocal_language="pt",
        bpm=90,
        duration=30,
        inference_steps=8,
        seed=13,
        thinking=False,
        use_cot_metas=False,
        use_cot_caption=False,
        use_cot_language=False,
        use_cot_lyrics=False,
    )
    config = GenerationConfig(
        batch_size=1,
        use_random_seed=False,
        seeds=[13],
        audio_format="wav",
    )
    result = generate_music(handler, None, params, config, save_dir=str(OUTPUT))
    finished = time.perf_counter()
    if not result.success or not result.audios:
        print(result.error or result.status_message or "generation failed")
        return 1

    path = Path(result.audios[0]["path"])
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-show_streams", "-select_streams", "a", "-of", "json", str(path)],
        capture_output=True, text=True, check=True, timeout=60,
    )
    print(probe.stdout)
    print(f"audio={path}")
    print(f"load_seconds={loaded - started:.1f}")
    print(f"generate_seconds={finished - loaded:.1f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
