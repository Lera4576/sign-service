from fastapi.testclient import TestClient
from app.main import app
from app.crypto import (
    encrypt_message, decrypt_message, sign_message, verify_message,
    encrypt_and_sign, decrypt_and_verify
)

client = TestClient(app)

def test_encrypt_decrypt():
    msg = "hello world"
    encrypted = encrypt_message(msg)
    decrypted = decrypt_message(encrypted["encrypted"], encrypted["iv"], encrypted["key"])
    assert decrypted == msg

def test_sign_verify():
    msg = "hello world"
    sig = sign_message(msg)
    assert verify_message(msg, sig) is True
    assert verify_message("tampered", sig) is False

def test_encrypt_and_sign():
    msg = "secret message"
    result = encrypt_and_sign(msg)
    assert "encrypted" in result
    assert "signature" in result
    
    decrypted = decrypt_and_verify(
        result["encrypted"], result["iv"], result["key"], result["signature"]
    )
    assert decrypted["message"] == msg
    assert decrypted["valid"] is True

def test_api_encrypt_decrypt():
    r = client.post("/encrypt", json={"message": "test"})
    assert r.status_code == 200
    data = r.json()
    
    r2 = client.post("/decrypt", json=data)
    assert r2.status_code == 200
    assert r2.json()["message"] == "test"

def test_api_sign_verify():
    r = client.post("/sign", json={"message": "test"})
    assert r.status_code == 200
    data = r.json()
    
    r2 = client.post("/verify", json={"message": data["message"], "signature": data["signature"]})
    assert r2.json()["valid"] is True

def test_api_encrypt_and_sign():
    r = client.post("/encrypt-and-sign", json={"message": "secret"})
    assert r.status_code == 200
    data = r.json()
    
    r2 = client.post("/decrypt-and-verify", json=data)
    assert r2.status_code == 200
    assert r2.json()["message"] == "secret"
    assert r2.json()["valid"] is True