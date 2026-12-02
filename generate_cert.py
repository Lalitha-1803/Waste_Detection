import ssl, pathlib

key_file = pathlib.Path("key.pem")
cert_file = pathlib.Path("cert.pem")

if not key_file.exists() or not cert_file.exists():
    print("Generating self-signed certificate...")
    try:
        ssl._create_self_signed_cert()
    except Exception as e:
        print("⚠️ Your Python version might not support this function.")
        print("Error:", e)
else:
    print("Certificate and key already exist.")
