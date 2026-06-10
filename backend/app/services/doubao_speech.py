"""豆包大模型录音文件识别极速版客户端。

同步 HTTP 接口：单次 POST 直接返回结果，无需轮询。
新版控制台鉴权：单个 X-Api-Key 头。
音频以 base64 内联走 audio.data，省去对象存储依赖。
"""
import base64
import uuid
import httpx
from fastapi import HTTPException

# 极速版固定接口与资源 ID
DOUBAO_FLASH_URL = "https://openspeech.bytedance.com/api/v3/auc/bigmodel/recognize/flash"
DOUBAO_RESOURCE_ID = "volc.bigasr.auc_turbo"
# 成功状态码（在响应头 X-Api-Status-Code 中返回）
DOUBAO_SUCCESS_CODE = "20000000"


async def transcribe(wav_bytes: bytes, api_key: str) -> str:
    """调用豆包极速版识别 WAV 音频，返回识别文本。

    wav_bytes: 16k 单声道 WAV 字节（已由 audio_utils 转码）
    api_key: 新版控制台单个 X-Api-Key
    """
    audio_b64 = base64.b64encode(wav_bytes).decode("ascii")

    headers = {
        "Content-Type": "application/json",
        "X-Api-Key": api_key,
        "X-Api-Resource-Id": DOUBAO_RESOURCE_ID,
        "X-Api-Request-Id": str(uuid.uuid4()),
        "X-Api-Sequence": "-1",
    }
    payload = {
        "user": {"uid": "ai-mianshi"},
        "audio": {
            "data": audio_b64,
            "format": "wav",
        },
        "request": {
            "model_name": "bigmodel",
            "enable_itn": True,   # 数字、时间等规范化
            "enable_punc": True,  # 自动加标点
        },
    }

    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(DOUBAO_FLASH_URL, headers=headers, json=payload)
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="豆包语音 API 超时")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"豆包语音请求失败: {str(e)}")

    # 极速版状态码在响应头，不在 body
    status_code = response.headers.get("X-Api-Status-Code", "")
    if status_code != DOUBAO_SUCCESS_CODE:
        message = response.headers.get("X-Api-Message", "") or response.text
        log_id = response.headers.get("X-Tt-Logid", "")
        raise HTTPException(
            status_code=500,
            detail=f"豆包语音识别失败 (code={status_code}, logid={log_id}): {message}"
        )

    try:
        result_data = response.json()
    except Exception:
        raise HTTPException(status_code=500, detail="豆包语音返回非 JSON 响应")

    return result_data.get("result", {}).get("text", "")
