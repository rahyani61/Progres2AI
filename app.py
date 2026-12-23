import streamlit as st
from cek import ekstrak_klaim, cari_bukti, bandingkan

st.set_page_config(page_title="Pemeriksa Klaim Hoaks", page_icon="🔎")
st.title("🔎 Pemeriksa Klaim Hoaks")
st.caption("Menampilkan bukti dari media tepercaya. Hasil berupa indikasi, bukan vonis mutlak.")

teks = st.text_area("Tempel teks berita atau postingan:", height=150)

if st.button("Periksa") and teks.strip():
    try:
        with st.spinner("Mengambil klaim inti..."):
            klaim = ekstrak_klaim(teks)
        st.subheader("Klaim inti")
        st.info(klaim)

        with st.spinner("Mencari bukti di media tepercaya..."):
            bukti = cari_bukti(klaim)

        if not bukti:
            st.warning("Tidak ditemukan berita terkait di media tepercaya. Kebenaran belum dapat dipastikan.")
        else:
            with st.spinner("Membandingkan isi..."):
                hasil = bandingkan(teks, klaim, bukti)
            st.subheader("Hasil perbandingan")
            st.markdown(hasil)
            st.subheader("Link sumber")
            for b in bukti:
                st.markdown(f"- [{b['title']}]({b['url']})")
    except Exception as e:
        st.error(f"Terjadi kesalahan: {e}. Periksa koneksi internet dan API key.")