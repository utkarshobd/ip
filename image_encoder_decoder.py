import numpy as np
import cv2
from tkinter import filedialog, messagebox, Tk, Label, Button, StringVar, OptionMenu
import struct
from scipy.io import savemat, loadmat

class ImageEncoderDecoder:
    def __init__(self):
        self.spatial_resolutions = [(100, 100), (200, 200), (400, 400), (800, 800)]
        self.bit_depths = [1, 2, 4, 8]
        self.image = None
        
    def load_image(self):
        file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp")])
        if file_path:
            self.image = cv2.imread(file_path)  # Load in color
            return True
        return False
    
    def crop_to_square(self, image):
        if len(image.shape) == 3:
            h, w, c = image.shape
        else:
            h, w = image.shape
        size = min(h, w)
        start_h = (h - size) // 2
        start_w = (w - size) // 2
        return image[start_h:start_h + size, start_w:start_w + size]
    
    def resize_image(self, image, resolution):
        return cv2.resize(image, resolution, interpolation=cv2.INTER_AREA)
    
    def quantize_image(self, image, bit_depth):
        levels = 2 ** bit_depth
        if bit_depth == 1:
            # 1-bit: threshold at middle gray
            return (image > 127).astype(np.uint8) * 255
        else:
            # Multi-bit: uniform quantization
            scale = (levels - 1) / 255.0
            quantized = np.round(image * scale) / scale
            return quantized.astype(np.uint8)
    
    def encode_image(self, spatial_idx, intensity_idx):
        if self.image is None:
            return False
            
        # Crop to square
        square_img = self.crop_to_square(self.image)
        
        # Resize to selected resolution
        resolution = self.spatial_resolutions[spatial_idx]
        resized_img = self.resize_image(square_img, resolution)
        
        # Quantize intensities
        bit_depth = self.bit_depths[intensity_idx]
        quantized_img = self.quantize_image(resized_img, bit_depth)
        
        # Create header (4 bits: 2 for spatial + 2 for intensity)
        header = (spatial_idx << 2) | intensity_idx
        
        # Save to binary or mat file
        filename = filedialog.asksaveasfilename(defaultextension=".bin", filetypes=[("Binary files", "*.bin"), ("MAT files", "*.mat")])
        if filename:
            if filename.endswith('.mat'):
                savemat(filename, {'header': header, 'image': quantized_img, 'spatial_idx': spatial_idx, 'intensity_idx': intensity_idx})
            else:
                with open(filename, 'wb') as f:
                    f.write(struct.pack('B', header))
                    if len(quantized_img.shape) == 3:
                        f.write(struct.pack('H', quantized_img.shape[2]))  # Save number of channels
                    else:
                        f.write(struct.pack('H', 1))  # Grayscale
                    f.write(quantized_img.tobytes())
            return True
        return False
    
    def decode_image(self):
        filename = filedialog.askopenfilename(filetypes=[("Binary files", "*.bin"), ("MAT files", "*.mat")])
        if not filename:
            return None
            
        if filename.endswith('.mat'):
            data = loadmat(filename)
            spatial_idx = int(data['spatial_idx'][0][0])
            intensity_idx = int(data['intensity_idx'][0][0])
            image = data['image']
            return image, spatial_idx, intensity_idx
        else:
            with open(filename, 'rb') as f:
                header = struct.unpack('B', f.read(1))[0]
                spatial_idx = (header >> 2) & 0x03
                intensity_idx = header & 0x03
                
                resolution = self.spatial_resolutions[spatial_idx]
                channels = struct.unpack('H', f.read(2))[0]
                data = f.read()
                
                if channels == 1:
                    image = np.frombuffer(data, dtype=np.uint8).reshape(resolution)
                else:
                    image = np.frombuffer(data, dtype=np.uint8).reshape(resolution + (channels,))
                return image, spatial_idx, intensity_idx

def create_gui():
    root = Tk()
    root.title("Image Encoder-Decoder")
    root.geometry("400x300")
    
    encoder_decoder = ImageEncoderDecoder()
    
    spatial_var = StringVar(value="100x100")
    intensity_var = StringVar(value="8 bits")
    
    def load_and_encode():
        if encoder_decoder.load_image():
            spatial_options = ["100x100", "200x200", "400x400", "800x800"]
            intensity_options = ["1 bit", "2 bits", "4 bits", "8 bits"]
            
            spatial_idx = spatial_options.index(spatial_var.get())
            intensity_idx = intensity_options.index(intensity_var.get())
            
            if encoder_decoder.encode_image(spatial_idx, intensity_idx):
                messagebox.showinfo("Success", "Image encoded and saved!")
            else:
                messagebox.showerror("Error", "Failed to save encoded image")
        else:
            messagebox.showerror("Error", "Failed to load image")
    
    def decode_and_display():
        result = encoder_decoder.decode_image()
        if result:
            image, spatial_idx, intensity_idx = result
            cv2.imshow(f"Decoded Image - {encoder_decoder.spatial_resolutions[spatial_idx]} - {encoder_decoder.bit_depths[intensity_idx]} bits", image)
            cv2.waitKey(0)
            cv2.destroyAllWindows()
        else:
            messagebox.showerror("Error", "Failed to decode image")
    
    Label(root, text="Spatial Resolution:").pack(pady=5)
    OptionMenu(root, spatial_var, "100x100", "200x200", "400x400", "800x800").pack()
    
    Label(root, text="Intensity Resolution:").pack(pady=5)
    OptionMenu(root, intensity_var, "1 bit", "2 bits", "4 bits", "8 bits").pack()
    
    Button(root, text="Load Image & Encode", command=load_and_encode, bg="lightblue").pack(pady=10)
    Button(root, text="Decode Image", command=decode_and_display, bg="lightgreen").pack(pady=5)
    Button(root, text="Exit", command=root.quit, bg="lightcoral").pack(pady=5)
    
    root.mainloop()

if __name__ == "__main__":
    create_gui()

