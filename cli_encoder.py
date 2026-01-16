import numpy as np
import cv2
import struct
import sys

def process_image(input_path, spatial_idx, intensity_idx, output_path):
    # Load image in color
    image = cv2.imread(input_path)
    if image is None:
        print("Error: Could not load image")
        return False
    
    # Crop to square
    if len(image.shape) == 3:
        h, w, c = image.shape
    else:
        h, w = image.shape
    size = min(h, w)
    start_h, start_w = (h - size) // 2, (w - size) // 2
    square_img = image[start_h:start_h + size, start_w:start_w + size]
    
    # Resize
    resolutions = [(100, 100), (200, 200), (400, 400), (800, 800)]
    resized_img = cv2.resize(square_img, resolutions[spatial_idx], interpolation=cv2.INTER_AREA)
    
    # Quantize
    bit_depths = [1, 2, 4, 8]
    bit_depth = bit_depths[intensity_idx]
    levels = 2 ** bit_depth
    if bit_depth == 1:
        # 1-bit: threshold at middle gray
        quantized_img = (resized_img > 127).astype(np.uint8) * 255
    else:
        # Multi-bit: uniform quantization
        scale = (levels - 1) / 255.0
        quantized_img = (np.round(resized_img * scale) / scale).astype(np.uint8)
    
    # Save with header
    header = (spatial_idx << 2) | intensity_idx
    with open(output_path, 'wb') as f:
        f.write(struct.pack('B', header))
        f.write(quantized_img.tobytes())
    
    print(f"Encoded: {resolutions[spatial_idx]} resolution, {bit_depths[intensity_idx]} bits")
    return True

def decode_image(input_path, output_path):
    with open(input_path, 'rb') as f:
        header = struct.unpack('B', f.read(1))[0]
        spatial_idx = (header >> 2) & 0x03
        intensity_idx = header & 0x03
        
        resolutions = [(100, 100), (200, 200), (400, 400), (800, 800)]
        bit_depths = [1, 2, 4, 8]
        
        resolution = resolutions[spatial_idx]
        data = f.read()
        
        image = np.frombuffer(data, dtype=np.uint8).reshape(resolution)
        cv2.imwrite(output_path, image)
        
        print(f"Decoded: {resolution} resolution, {bit_depths[intensity_idx]} bits")
        return True

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage:")
        print("  Encode: python cli_encoder.py encode <input_image> <spatial_idx> <intensity_idx> <output.bin>")
        print("  Decode: python cli_encoder.py decode <input.bin> <output_image>")
        print("  Spatial indices: 0=100x100, 1=200x200, 2=400x400, 3=800x800")
        print("  Intensity indices: 0=1bit, 1=2bits, 2=4bits, 3=8bits")
    elif sys.argv[1] == "encode" and len(sys.argv) == 6:
        process_image(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5])
    elif sys.argv[1] == "decode" and len(sys.argv) == 4:
        decode_image(sys.argv[2], sys.argv[3])
    else:
        print("Invalid arguments")