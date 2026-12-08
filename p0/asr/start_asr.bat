@echo off
cd /d "%~dp0"
rem GPU (RTX 3050) + small model: ~0.9s for 4s audio, much better Chinese than Vosk.
rem No NVIDIA GPU? delete the DEVICE/COMPUTE lines to fall back to CPU int8.
rem small 已够日常；方言/口音重时改成 medium（更准，但首次会下载约 1.5GB）。
set P0_ASR_MODEL=small
set P0_ASR_DEVICE=cuda
set P0_ASR_COMPUTE=float16
"D:\GPT-SoVITS-v2pro-20250604\GPT-SoVITS-v2pro-20250604\runtime\python.exe" asr_server.py --host 127.0.0.1 --port 9881
pause
