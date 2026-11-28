"""
stego.py
Core LSB (Least Significant Bit) steganography logic.
Handles hiding a text message inside an image, and extracting it back out.
"""

from PIL import Image

# Marks the end of the hidden message inside the bitstream.
DELIMITER = "1111111111111110"  # 16-bit sentinel, unlikely to occur naturally


def _text_to_bits(text: str) -> str:
    """Convert a string into a string of '0'/'1' bits (UTF-8 encoded)."""
    byte_data = text.encode("utf-8")
    return "".join(format(byte, "08b") for byte in byte_data)


def _bits_to_text(bits: str) -> str:
    """Convert a string of '0'/'1' bits back into text (UTF-8 decoded)."""
    byte_chunks = [bits[i:i + 8] for i in range(0, len(bits), 8)]
    byte_values = bytearray(int(chunk, 2) for chunk in byte_chunks)
    return byte_values.decode("utf-8", errors="replace")


def get_capacity(image_path: str) -> int:
    """Return the max number of characters that can be hidden in this image."""
    img = Image.open(image_path)
    width, height = img.size
    channels = len(img.getbands())
    total_bits = width * height * channels
    usable_bits = total_bits - len(DELIMITER)
    return max(usable_bits // 8, 0)


def encode_message(image_path: str, message: str, output_path: str) -> str:
    """
    Hide `message` inside the image at `image_path` using LSB substitution.
    Saves the result (lossless PNG) to `output_path`.
    """
    img = Image.open(image_path)
    img = img.convert("RGB")  # normalize to 3 channels for predictable capacity
    pixels = list(img.getdata())

    bits = _text_to_bits(message) + DELIMITER

    if len(bits) > len(pixels) * 3:
        raise ValueError(
            f"Message too large for this image. "
            f"Max capacity is ~{get_capacity(image_path)} characters."
        )

    bit_index = 0
    new_pixels = []

    for pixel in pixels:
        r, g, b = pixel[0], pixel[1], pixel[2]
        new_channels = []
        for channel in (r, g, b):
            if bit_index < len(bits):
                # Replace the least significant bit with the next message bit
                channel = (channel & ~1) | int(bits[bit_index])
                bit_index += 1
            new_channels.append(channel)
        new_pixels.append(tuple(new_channels))

    img.putdata(new_pixels)
    img.save(output_path, "PNG")  # PNG is lossless -> required for LSB to survive
    return output_path


def decode_message(image_path: str) -> str:
    """Extract a hidden text message from an image encoded with encode_message()."""
    img = Image.open(image_path)
    img = img.convert("RGB")
    pixels = list(img.getdata())

    bits = ""
    for pixel in pixels:
        for channel in pixel[:3]:
            bits += str(channel & 1)
            if bits.endswith(DELIMITER):
                message_bits = bits[:-len(DELIMITER)]
                return _bits_to_text(message_bits)

    raise ValueError("No hidden message found in this image (or it is corrupted).")
