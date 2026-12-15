import cv2

gambar_beuty = cv2.imread("beuty.jpg")
gambar_kompres = cv2.resize(gambar_beuty, None, fx=0.15, fy=0.15)
beuty_lab = cv2.cvtColor(gambar_kompres, cv2.COLOR_BGR2LAB)


exposure, tint, temp = cv2.split(beuty_lab)

print("AVG exposure:", exposure.mean())
print("AVG tint:", tint.mean())
print("AVG temp:", temp.mean())

