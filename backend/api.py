from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import base64

from backend.swapper import swap_faces_base64

app = FastAPI()

class SwapReq(BaseModel):
    sourceBase64: str
    targetBase64: str

@app.api_route("/health", methods=["GET", "HEAD"])
def health():
    return {"ok": True}

@app.post("/swap")
def swap(req: SwapReq):
    try:
        result_b64 = swap_faces_base64(req.sourceBase64, req.targetBase64)
        return {"resultBase64": result_b64}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))