# -*- coding: utf-8 -*-
"""Chequeos basicos antes de la demo (sin abrir la ventana)."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
ok = True

def check(cond, msg):
    global ok
    if cond:
        print("  OK ", msg)
    else:
        print("  FAIL", msg)
        ok = False

print("== Smoke check Backrooms G7 ==")

# Fuentes
for rel in [
    "src/main.cpp",
    "src/audio_bgm.cpp",
    "src/audio_bgm.h",
    "src/game_lights.cpp",
    "src/game_lights.h",
    "src/game_ui.cpp",
    "src/game_ui.h",
]:
    check((ROOT / rel).is_file(), rel)

# Assets criticos
for rel in [
    "shaders/backrooms.fs",
    "shaders/backrooms.vs",
    "shaders/basico.fs",
    "textures/menu_pause.png",
    "textures/menu_pause_lights_off.png",
    "textures/menu_start.png",
    "sounds/S1.mp3",
    "sounds/buzz_harmonic.mp3",
    "sounds/admiracion_alarm.wav",
    "sounds/footstep.wav",
    "sounds/flashlight.mp3",
]:
    check((ROOT / rel).is_file(), rel)

# Symbols basicos en fuentes
main = (ROOT / "src/main.cpp").read_text(encoding="utf-8", errors="ignore")
ui = (ROOT / "src/game_ui.cpp").read_text(encoding="utf-8", errors="ignore")
lights = (ROOT / "src/game_lights.cpp").read_text(encoding="utf-8", errors="ignore")
audio = (ROOT / "src/audio_bgm.cpp").read_text(encoding="utf-8", errors="ignore")

check("findCeilingLights" in lights, "findCeilingLights en game_lights")
check("restartApplicationFast" in ui, "restartApplicationFast en game_ui")
check("AudioBgm_AmbientBuzzSetActive" in audio, "buzz ambient en audio")
check("AudioBgm_AdmiracionAlarmSetActive" in audio, "alarma admiracion en audio")
check("LightPresentation" in main, "LightPresentation en main")
check("getPauseSliderLayout" in main, "sliders usan game_ui layout")
check("game_ui.h" in main and "game_lights.h" in main, "includes de modulos en main")

# vcxproj
vcx = (ROOT / "2026A_GR1SW_GR7.vcxproj").read_text(encoding="utf-8", errors="ignore")
for f in ["main.cpp", "audio_bgm.cpp", "game_lights.cpp", "game_ui.cpp"]:
    check(f"src\\{f}" in vcx or f"src/{f}" in vcx, f"{f} en vcxproj")

exe = ROOT / "x64" / "Debug" / "2026A_GR1SW_GR7.exe"
check(exe.is_file(), f"exe Debug existe ({exe.name})")

print()
if ok:
    print("RESULTADO: PASS (revisar tambien en juego: menu, pausa, L/M, F, sprint)")
    sys.exit(0)
else:
    print("RESULTADO: FAIL")
    sys.exit(1)
