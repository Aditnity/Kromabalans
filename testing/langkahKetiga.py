import cv2
import langkahKedua

avg_tint = tint.mean()
avg_temp = temp.mean()

offset_tint = avg_tint - 128
offset_temp = avg_temp - 128

if offset_temp > 5:
    label_temp = "Hangat"
elif offset_temp < 5:
    label_temp = "Dingin"
else:
    label_temp = "Netral"

print("Temperatur:", label_temp, "(", round(offset_temp, 1), ")")