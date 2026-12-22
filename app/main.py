from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.crypto import (
    ensure_keys, encrypt_message, decrypt_message,
    sign_message, verify_message, encrypt_and_sign, decrypt_and_verify
)

ensure_keys()
app = FastAPI(title="Encryption + Signature Service")

class MessageRequest(BaseModel):
    message: str

class EncryptResponse(BaseModel):
    encrypted: str
    iv: str
    key: str

class SignResponse(BaseModel):
    message: str
    signature: str

class DecryptRequest(BaseModel):
    encrypted: str
    iv: str
    key: str

class VerifyRequest(BaseModel):
    message: str
    signature: str

class EncryptAndSignResponse(BaseModel):
    encrypted: str
    iv: str
    key: str
    signature: str

class DecryptAndVerifyRequest(BaseModel):
    encrypted: str
    iv: str
    key: str
    signature: str

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/encrypt", response_model=EncryptResponse)
def encrypt(req: MessageRequest):
    return encrypt_message(req.message)

@app.post("/decrypt")
def decrypt(req: DecryptRequest):
    try:
        decrypted = decrypt_message(req.encrypted, req.iv, req.key)
        return {"message": decrypted}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/sign", response_model=SignResponse)
def sign(req: MessageRequest):
    return {"message": req.message, "signature": sign_message(req.message)}

@app.post("/verify")
def verify(req: VerifyRequest):
    ok = verify_message(req.message, req.signature)
    return {"valid": ok}

@app.post("/encrypt-and-sign", response_model=EncryptAndSignResponse)
def encrypt_sign(req: MessageRequest):
    return encrypt_and_sign(req.message)

@app.post("/decrypt-and-verify")
def decrypt_verify(req: DecryptAndVerifyRequest):
    result = decrypt_and_verify(req.encrypted, req.iv, req.key, req.signature)
    if not result["valid"]:
        raise HTTPException(status_code=400, detail="Signature verification failed")
    return result