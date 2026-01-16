# Image Encoder-Decoder Lab

This project implements spatial and intensity resolution experiments on digital images.

## Features

- **Spatial Resolution**: 100×100, 200×200, 400×400, 800×800
- **Intensity Resolution**: 1-bit (2 levels), 2-bit (4 levels), 4-bit (16 levels), 8-bit (256 levels)
- **Custom Binary Format**: 4-bit header + image data
- **GUI and CLI interfaces**

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### GUI Version
```bash
python image_encoder_decoder.py
```

### CLI Version
```bash
# Encode image
python cli_encoder.py encode input.jpg 2 3 output.bin

# Decode image
python cli_encoder.py decode output.bin decoded.jpg
```

## File Format

- **Header (1 byte)**: First 2 bits = spatial index, Next 2 bits = intensity index
- **Data**: Quantized image pixels

## Parameters

- **Spatial indices**: 0=100×100, 1=200×200, 2=400×400, 3=800×800
- **Intensity indices**: 0=1bit, 1=2bits, 2=4bits, 3=8bits