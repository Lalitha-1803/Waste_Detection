from flask import Flask, render_template, request, jsonify
from ultralytics import YOLO
import cv2
from PIL import Image
from io import BytesIO
import numpy as np
import base64

app = Flask(__name__)

# -------------------- LOAD YOLO MODEL --------------------
yolo = YOLO("yolov8n.pt")   # Keep the file in project folder


# -------------------- WASTE CATEGORY MAPPING --------------------
# IMPORTANT: These labels MUST match YOLO class names
WASTE_CATEGORIES = {
    "recyclable": [
        "bottle", "cup", "paper", "book", "box", "can", "bowl"
    ],
    "non_recyclable": [
        "banana", "apple", "orange", "food", "person", "chair",
        "umbrella", "backpack", "handbag", "shoe"
    ],
    "e_waste": [
        "laptop", "keyboard", "mouse", "cell phone", "tv", "remote",
        "monitor"
    ]
}

def get_waste_type(label):
    """Return waste category based on YOLO class name"""
    label = label.lower().strip()

    for category, items in WASTE_CATEGORIES.items():
        if label in items:
            return category

    return "unknown"


# -------------------- DRAW DETECTIONS --------------------
def draw_detections(frame, results):
    for r in results:
        for box in r.boxes:

            x1, y1, x2, y2 = map(int, box.xyxy[0])
            cls_id = int(box.cls[0])
            label = yolo.names[cls_id]   # YOLO class name
            conf = float(box.conf[0])

            # Find category
            waste_type = get_waste_type(label)

            # Debugging → shows category in terminal
            print("DETECTED:", label, "→", waste_type)

            # Colors
            color_map = {
                "recyclable": (0, 200, 0),       # green
                "non_recyclable": (0, 0, 200),   # red
                "e_waste": (200, 0, 0),          # blue
                "unknown": (180, 180, 180)       # gray
            }
            color = color_map.get(waste_type, (255, 255, 255))

            # Draw box
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)

            # Text
            text = f"{label} | {waste_type}"
            cv2.putText(frame, text, (x1, y1 - 8),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

    return frame


# -------------------- ROUTES --------------------

@app.route("/")
def home():
    return render_template("camera.html")


@app.route("/detect_frame", methods=["POST"])
def detect_frame():
    try:
        data = request.get_json()
        data_url = data.get("image")

        if not data_url:
            return jsonify({"error": "No image"}), 400

        # Convert base64 → image
        img_b64 = data_url.split(",")[1]
        img_bytes = base64.b64decode(img_b64)

        pil_img = Image.open(BytesIO(img_bytes)).convert("RGB")
        frame = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)

        # YOLO detection
        results = yolo(frame, verbose=False)

        # Draw boxes with waste category
        frame = draw_detections(frame, results)

        # Convert back to JPG
        ok, buffer = cv2.imencode(".jpg", frame)
        encoded = base64.b64encode(buffer).decode("utf-8")

        return jsonify({"image": f"data:image/jpeg;base64,{encoded}"})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# -------------------- RUN SERVER --------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)