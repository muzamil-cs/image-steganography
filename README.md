# PixelVault — Image Steganography (Encode / Decode)

A simple, UI-based cybersecurity mini-project. Hides a secret text message
inside an image using LSB (Least Significant Bit) steganography, and lets you
decode it back out. No AI/detection module — just Encode and Decode.

## Project structure
```
stego_project/
├── app.py              # Flask backend (routes: /, /encode, /decode)
├── stego.py            # Core LSB encode/decode logic
├── requirements.txt
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── encode.html
│   └── decode.html
├── static/
│   └── style.css
└── uploads/             # temp folder for uploaded/generated images
```

## How to run it in VS Code

1. Open the `stego_project` folder in VS Code.
2. Open a terminal (Terminal → New Terminal) and create a virtual environment:
   ```
   python -m venv venv
   ```
3. Activate it:
   - Windows: `venv\Scripts\activate`
   - Mac/Linux: `source venv/bin/activate`
4. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
5. Run the app:
   ```
   python app.py
   ```
6. Open the link it prints (usually `http://127.0.0.1:5000`) in your browser.

## How it works

- **Encode**: upload a cover image + type a message. Each character becomes
  8 bits, and each bit replaces the last (least significant) bit of a pixel's
  color channel — a change too small to see. A 16-bit marker is added at the
  end so the decoder knows where the message stops. Output is always saved as
  PNG, since PNG is lossless (JPEG compression would destroy the hidden bits).
- **Decode**: upload the resulting image. The app reads the last bit of every
  pixel channel in order until it hits the end marker, then reassembles the
  original text.
