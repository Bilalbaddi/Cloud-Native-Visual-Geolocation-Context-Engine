import cv2
from io import BytesIO
import numpy as np

def process_image(image_file):
    # 1. Read the uploaded file into memory
    in_memory_file = BytesIO()
    image_file.save(in_memory_file)
    image_bytes = in_memory_file.getvalue()

    # 2. Decode bytes to OpenCV format
    nparr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    # CHECK: If image failed to load, return None
    if img is None:
        return None, "Invalid Image"

    # 3. OPTIMIZATION: Resize if the image is too huge (> 1080p)
    # This makes the API call 2x faster without losing detection quality.
    height, width = img.shape[:2]
    max_dimension = 1080

    if max(height, width) > max_dimension:
        scale = max_dimension / max(height, width)
        new_width = int(width * scale)
        new_height = int(height * scale)
        img = cv2.resize(img, (new_width, new_height), interpolation=cv2.INTER_AREA)

    # 4. Encode back to JPG (Compressed for AI)
    # We strip metadata and ensure it's a standard JPEG
    is_success, buffer = cv2.imencode(".jpg", img)

    if is_success:
        # Return the processed bytes and a Success flag/Message
        return buffer.tobytes(), "Success"
    else:
        return None, "Encoding Failed"