from functools import lru_cache

@lru_cache(maxsize=2)
def _model(name, device, compute):
    from faster_whisper import WhisperModel
    if device == "auto": device = "cuda" if _cuda() else "cpu"
    if compute == "auto": compute = "float16" if device == "cuda" else "int8"
    return WhisperModel(name, device=device, compute_type=compute)

def _cuda():
    try:
        import os, ctypes
        if os.name == "nt":
            # CTranslate2 的 CUDA 12 构建还要求 cuDNN 9；仅有显卡驱动并不足够。
            ctypes.WinDLL("cublas64_12.dll")
            ctypes.WinDLL("cudnn_ops64_9.dll")
        import ctranslate2
        return ctranslate2.get_cuda_device_count() > 0
    except Exception: return False

def transcribe(path, cfg):
    model=_model(cfg["whisper_model"],cfg["whisper_device"],cfg["whisper_compute_type"])
    segs, info=model.transcribe(str(path),language=cfg["language"],vad_filter=True,beam_size=5,
        condition_on_previous_text=True,word_timestamps=False)
    rows=[]
    for s in segs:
        text=s.text.strip()
        if text: rows.append({"start":round(s.start,2),"end":round(s.end,2),"text":text})
    return rows
