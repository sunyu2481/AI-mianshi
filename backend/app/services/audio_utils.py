"""音频转码工具：将浏览器录制的 webm/opus 转为豆包极速版接受的 WAV。

豆包极速版只接受 WAV / MP3 / OGG-OPUS，不接受 webm 容器，
因此服务端需用 ffmpeg 把前端 MediaRecorder 产出的 webm 转成 16k 单声道 WAV。
"""
import asyncio
import shutil
from fastapi import HTTPException


async def webm_to_wav(audio_content: bytes) -> bytes:
    """把任意 ffmpeg 可解码的音频字节转为 16kHz 单声道 16bit WAV 字节。

    通过 stdin/stdout 管道调用 ffmpeg，避免落临时文件。
    ffmpeg 不存在或转码失败时抛出清晰的 HTTPException。
    """
    if shutil.which("ffmpeg") is None:
        raise HTTPException(
            status_code=500,
            detail="服务器未安装 ffmpeg，无法为豆包语音转码音频。请在部署环境中安装 ffmpeg。"
        )

    # -i pipe:0 从 stdin 读输入；-f wav pipe:1 向 stdout 写输出
    # -ar 16000 采样率 16k，-ac 1 单声道，-acodec pcm_s16le 16bit PCM
    proc = await asyncio.create_subprocess_exec(
        "ffmpeg",
        "-hide_banner", "-loglevel", "error",
        "-i", "pipe:0",
        "-ar", "16000",
        "-ac", "1",
        "-acodec", "pcm_s16le",
        "-f", "wav",
        "pipe:1",
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )

    stdout, stderr = await proc.communicate(input=audio_content)

    if proc.returncode != 0 or not stdout:
        err_msg = stderr.decode("utf-8", errors="ignore").strip() or "未知错误"
        raise HTTPException(status_code=500, detail=f"音频转码失败: {err_msg}")

    return stdout
