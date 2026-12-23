import glob, os
import pandas as pd

# hanya 4 file dataset utama (folder split diabaikan)
files = glob.glob("data/**/*_cleaned_v3.csv", recursive=True)
print("File dipakai:", len(files))

frames = []
for f in files:
    d = pd.read_csv(f).rename(columns={"hoax": "label"})
    frames.append(d)
    print(f"{os.path.basename(f):30s} baris: {len(d):6d}  label: {d['label'].value_counts().to_dict()}")

df = pd.concat(frames, ignore_index=True)
print("\nTOTAL baris:", len(df))
print("\nJumlah per label (0 = valid, 1 = hoaks):")
print(df["label"].value_counts())

df["clean_text"] = df["clean_text"].fillna("").astype(str)
df["jumlah_kata"] = df["clean_text"].str.split().str.len()
print("\nRata-rata jumlah kata per label:")
print(df.groupby("label")["jumlah_kata"].mean().round(0))

print("\nTeks yang sama persis (duplikat):", df.duplicated("clean_text").sum())

print("\nPersentase teks yang memuat kata tertentu, per label:")
for k in ["narasi", "hoaks", "hoax", "klarifikasi", "disinformasi"]:
    persen = df.groupby("label")["clean_text"].apply(
        lambda s: round(s.str.contains(k, regex=False).mean() * 100, 1))
    print(f"  '{k}': {persen.to_dict()}")