import base64
import numpy as np
import cv2

# InsightFace pieces
import insightface
from insightface.app import FaceAnalysis

# ---- IMPORTANT ----
# You must supply the InSwapper model file yourself (commonly named inswapper_128.onnx).
# Put it somewhere like: backend/models/inswapper_128.onnx
MODEL_PATH = "backend/models/inswapper_128.onnx"

_face_app = None
_swapper = None

def _lazy_init():
    global _face_app, _swapper
    if _face_app is None:
        _face_app = FaceAnalysis(name="buffalo_l")  # good general face detector/landmarks
        _face_app.prepare(ctx_id=0, det_size=(640, 640))  # ctx_id=0 uses GPU if available; -1 for CPU
    if _swapper is None:
        _swapper = insightface.model_zoo.get_model(MODEL_PATH, download=False)

def _b64_to_bgr_img(b64: str) -> np.ndarray:
    raw = base64.b64decode(b64)
    arr = np.frombuffer(raw, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("Could not decode image.")
    return img

def _bgr_to_b64_png(img: np.ndarray) -> str:
    ok, buf = cv2.imencode(".png", img)
    if not ok:
        raise ValueError("Could not encode PNG.")
    return base64.b64encode(buf.tobytes()).decode("utf-8")

def swap_faces_base64(source_b64: str, target_b64: str) -> str:
    _lazy_init()

    src = _b64_to_bgr_img(source_b64)
    tgt = _b64_to_bgr_img(target_b64)

    src_faces = _face_app.get(src)
    tgt_faces = _face_app.get(tgt)

    if not src_faces:
        raise ValueError("No face found in source image.")
    if not tgt_faces:
        raise ValueError("No face found in target image.")

    # “Simple” = take the biggest face in each image
    src_face = max(src_faces, key=lambda f: (f.bbox[2]-f.bbox[0]) * (f.bbox[3]-f.bbox[1]))
    tgt_face = max(tgt_faces, key=lambda f: (f.bbox[2]-f.bbox[0]) * (f.bbox[3]-f.bbox[1]))

    # Paste back into target with blending handled by model (paste_back=True)
    out = _swapper.get(tgt, tgt_face, src_face, paste_back=True)

    return _bgr_to_b64_png(out)