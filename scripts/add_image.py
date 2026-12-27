import time

import cv2
from insightface.app import FaceAnalysis
import numpy as np
model = FaceAnalysis(
    name="buffalo_l",
    root=r"E:\insightface\models",
    providers=[
        "CUDAExecutionProvider",
        "CPUExecutionProvider"
    ],
    addons=["liveness"],
    liveness_mode="observe"
)

model.prepare(ctx_id=1, det_size=(640, 640))


def return_image(img):

    if img is None:
        raise ValueError("Image not found or invalid")

    faces = model.get(img)

    if len(faces) != 1:
        raise ValueError("Exactly one face is required")
    embedding = faces[0]["embedding"].tobytes()
    img = img.tobytes()
    return embedding, img
