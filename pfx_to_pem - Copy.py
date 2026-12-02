# pfx_to_pem.py
from cryptography.hazmat.primitives.serialization.pkcs12 import load_key_and_certificates
from cryptography.hazmat.primitives import serialization
import pathlib

pfx_path = pathlib.Path("cert.pfx")
if not pfx_path.exists():
    raise SystemExit("cert.pfx not found in current folder. Export it from certificate store first.")

password = b"MyP@ssw0rd"  # must match the password used during export

with open("cert.pfx", "rb") as f:
    pfx_data = f.read()

pkey, cert, additional = load_key_and_certificates(pfx_data, password)

# write key.pem (private key)
with open("key.pem", "wb") as kf:
    kf.write(
        pkey.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.TraditionalOpenSSL,
            encryption_algorithm=serialization.NoEncryption()
        )
    )

# write cert.pem (certificate)
with open("cert.pem", "wb") as cf:
    cf.write(cert.public_bytes(serialization.Encoding.PEM))

print("Created cert.pem and key.pem")
