import cv2

gambar_beuty = cv2.imread("beuty.jpg")
print(gambar_beuty is None)

gambar_kompres = cv2.resize(gambar_beuty, None, fx=0.15, fy=0.15)
print(gambar_beuty.shape)
print(gambar_beuty.mean())

cv2.imshow("Beuty", gambar_kompres)
cv2.waitKey(0)
cv2.destroyAllWindows()

