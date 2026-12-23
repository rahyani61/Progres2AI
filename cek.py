import os
from dotenv import load_dotenv
from tavily import TavilyClient
from google import genai

load_dotenv()
tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL = "gemini-2.5-flash"  # kalau error "model not found", ganti dengan nama model terbaru di AI Studio

DOMAIN = ["kompas.com", "kompas.tv", "tempo.co",
          "antaranews.com", "turnbackhoax.id"]

def ekstrak_klaim(teks):
    r = client.models.generate_content(
        model=MODEL,
        contents=f"Ringkas klaim utama teks ini jadi 1 kalimat singkat:\n{teks}")
    return r.text.strip()

def cari_bukti(klaim):
    hasil = tavily.search(query=klaim, include_domains=DOMAIN, max_results=4)
    return hasil["results"]

def bandingkan(teks, klaim, bukti):
    daftar = "\n".join(
        f"[{i+1}] {b['title']}\nLink: {b['url']}\nIsi: {b['content']}\n"
        for i, b in enumerate(bukti))
    prompt = f"""Teks yang diuji: {teks}
Klaim inti: {klaim}

Bukti dari media tepercaya:
{daftar or 'Tidak ada hasil.'}

Tugas: untuk tiap sumber, jelaskan apakah mendukung, membantah, atau tidak
berkaitan. Lalu beri status: Selaras / Bertentangan / Belum dapat dipastikan.
Jangan memvonis mutlak. Hanya gunakan link dari daftar di atas.
Akhiri dengan satu baris terpisah berformat: Status akhir: Selaras, atau
Status akhir: Bertentangan, atau Status akhir: Belum dapat dipastikan."""
    return client.models.generate_content(model=MODEL, contents=prompt).text

if __name__ == "__main__":
    teks = input("Tempel teks berita: ")
    klaim = ekstrak_klaim(teks)
    print("\nKlaim inti:", klaim)
    bukti = cari_bukti(klaim)
    print("\n", bandingkan(teks, klaim, bukti))
    print("\nLink asli:")
    for b in bukti:
        print("-", b["url"])