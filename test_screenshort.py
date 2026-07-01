import cv2

from screenshot import Screenshot

image = cv2.imread("images/test.jpg")

ss = Screenshot()

path = ss.save(image)

print(path)