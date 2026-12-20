import cv2

def offset(gambar_original):
    batas_netral = 25
    gambar_kompres = cv2.resize(gambar_original, None, fx=0.15, fy=0.15)
    foto_lab = cv2.cvtColor(gambar_kompres, cv2.COLOR_BGR2LAB)
    exposure, tint, temp = cv2.split(foto_lab)

    jarak_tint = abs(tint.astype(int) - 128)
    jarak_temp = abs(temp.astype(int) - 128)

    lolos = (jarak_tint < batas_netral) & (jarak_temp < batas_netral)

    if lolos.sum() > 0:
        avg_tint = tint[lolos].mean()
        avg_temp = temp[lolos].mean()
    else:
        avg_tint = tint.mean()
        avg_temp = temp.mean()

    offset_tint = avg_tint - 128
    offset_temp = avg_temp - 128
    return offset_tint, offset_temp

def tint(nilai, label_hijau, label_magenta, batas=3):
    if nilai > batas:
        return label_magenta
    elif nilai < -batas:
        return label_hijau
    else:
        return "Netral"

def temp(nilai, label_dingin, label_hangat, batas=5):
    if nilai > batas:
        return label_hangat
    elif nilai < -batas:
        return label_dingin
    else:
        return "Netral"

def lab(gambar_original):
    gambar_kompres = cv2.resize(gambar_original, None, fx=0.15, fy=0.15)
    foto_lab = cv2.cvtColor(gambar_kompres, cv2.COLOR_BGR2LAB)
    return cv2.split(foto_lab)

def wb(gambar_original, batas=3):
    exposure, tint, temp = lab(gambar_original)
    return tint.std() < batas and temp.std() < batas

def exposure(gambar_original, batas_gelap=80, batas_terang=170):
    exposure, tint, temp = lab(gambar_original)
    rata_L = exposure.mean()
    if rata_L < batas_gelap:
        return "Gelap", rata_L
    elif rata_L > batas_terang:
        return "Terang", rata_L
    else:
        return "Normal", rata_L

def kontras(gambar_original):
    exposure, tint, temp = lab(gambar_original)
    nilai_kontras = exposure.std()
    bayangan = (exposure < 50).mean() * 100
    sorotan = (exposure > 205).mean() * 100
    return nilai_kontras, bayangan, sorotan