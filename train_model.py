import cv2
import os
import numpy as np
from PIL import Image

path = 'dataset'
recognizer = cv2.face.LBPHFaceRecognizer_create()

faces = []
ids = []

for file in os.listdir(path):
    img_path = os.path.join(path, file)
    img = Image.open(img_path).convert('L')
    img_np = np.array(img, 'uint8')

    id = int(file.split('.')[1])

    faces.append(img_np)
    ids.append(id)

recognizer.train(faces, np.array(ids))
recognizer.save('trainer/trainer.yml')

print("Training Complete")
