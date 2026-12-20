import cv2

path_foto = "dasar1_temp+30.jpg" #SESUAIKAN DENGAN NAMA FILE FOTO YANG ADA DI FOLDER.
gambar_original = cv2.imread(path_foto)
gambar_kompres = cv2.resize(gambar_original, None, fx=0.15, fy=0.15)


foto_lab = cv2.cvtColor(gambar_kompres, cv2.COLOR_BGR2LAB)
exposure, tint, temp = cv2.split(foto_lab)

avg_tint = tint.mean()
avg_temp = temp.mean()

print(tint.mean(), temp.mean())

offset_tint = avg_tint - 128
offset_temp = avg_temp - 128

#STANDAR BATAS TINT DITURUNKAN KE 3 KARENA TINT LEBIH SUSAH TERLIHAT PERBEDAANNYA.
def hitung_tint(nilai, label_hijau, label_magenta, batas =3): 
    if nilai > batas:
        return label_magenta
    elif nilai <- batas:
        return label_hijau
    else:
        return "Netral"

label_tint = hitung_tint(offset_tint, "Condong kehijauan", "Condong magenta")

def hitung_temp(nilai, label_dingin, label_hangat, batas=5):
    if nilai > batas:
        return label_hangat
    elif nilai <- batas:
        return label_dingin
    else:
        return "Netral"

label_temp = hitung_temp(offset_temp, "Condong dingin", "Condong hangat")

print("Temperatur:", label_temp, "(", round(offset_temp, 1), ")")
print("Tint:", label_tint, "(", round(offset_tint, 1), ")")