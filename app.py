import streamlit as st
import cv2
import numpy as np
from analisis_warna import (offset,tint,temp, wb, exposure, kontras)

st.title("Kromabalans: Deteksi Color Cast")

file = st.file_uploader("Drag and drop foto di sini", type=["jpg", "jpeg", "png"])

if file is not None:
    data = np.frombuffer(file.read(), np.uint8)
    foto = cv2.imdecode(data, cv2.IMREAD_COLOR)
    st.image(cv2.cvtColor(foto, cv2.COLOR_BGR2RGB), use_container_width=True)

    label_exp, rata_L = exposure(foto)
    nilai_kontras, bayangan, sorotan = kontras(foto)

    st.write(f"Exposure: **{label_exp}** ({rata_L:.0f})")
    st.write(f"Contrast: **{nilai_kontras:.0f}** | Shadows: **{bayangan:.0f}%** | Highlights: **{sorotan:.0f}%**")

    if nilai_kontras < 40:
        st.caption("Contrast rendah: tonal datar.")
    elif nilai_kontras < 70:
        st.caption("Contrast sedang: tonal seimbang.")
    else:
        st.caption("Contrast tinggi: shadows dalam, highlights terang.")

    if wb(foto):
        st.write("**Foto hitam putih**")
    else:
        offset_tint, offset_temp = offset(foto)
        label_tint = tint(offset_tint, "Ada nuansa kehijauan", "Ada nuansa ungu kemerahan")
        label_temp = temp(offset_temp, "Warna terlihat dingin (kebiruan)", "Warna terlihat hangat (kekuningan)")

        if label_temp == "Netral":
            label_temp = "Warna seimbang, tidak condong hangat atau dingin"
        if label_tint == "Netral":
            label_tint = "Hijau dan ungu seimbang"

        st.write(f"Suhu warna: **{label_temp}**")
        st.write(f"Nuansa warna: **{label_tint}**")
        st.caption(f"Angka teknis: temp {offset_temp:.1f} | tint {offset_tint:.1f}")
        st.caption("Shadows/Highlights = persentase piksel di area sangat gelap/sangat terang.")