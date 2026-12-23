import glob, os
import numpy as np, pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix

# hanya baca 4 file dataset utama (folder split diabaikan)
files = glob.glob("data/**/*_cleaned_v3.csv", recursive=True)
print("File dipakai:", files)

frames = []
for f in files:
    d = pd.read_csv(f).rename(columns={"hoax": "label"})
    if not {"clean_text", "label"}.issubset(d.columns):
        print("DILEWATI (kolom tidak lengkap):", f, list(d.columns))
        continue
    frames.append(d[["clean_text", "label"]])

df = pd.concat(frames, ignore_index=True)
df["clean_text"] = df["clean_text"].fillna("").astype(str)
df = df.drop_duplicates("clean_text")

# buang kata yang membocorkan label
bocor = r"\b(narasi|hoaks|hoax|disinformasi|misinformasi|klarifikasi|turnbackhoax)\b"
df["clean_text"] = (df["clean_text"].str.replace(bocor, " ", regex=True)
                    .str.replace(r"\s+", " ", regex=True).str.strip())
df["clean_text"] = df["clean_text"].str.replace(r"\b(19|20)\d{2}\b", " ", regex=True)

# samakan sebaran panjang teks valid dengan teks hoaks
rng = np.random.default_rng(42)
panjang_hoaks = df[df.label == 1]["clean_text"].str.split().str.len().values
valid = df.label == 0
df.loc[valid, "clean_text"] = df.loc[valid, "clean_text"].apply(
    lambda t: " ".join(t.split()[:int(rng.choice(panjang_hoaks))]))
df = df[df["clean_text"].str.split().str.len() >= 5]

train, temp = train_test_split(df, test_size=0.2, stratify=df.label, random_state=42)
val, test = train_test_split(temp, test_size=0.5, stratify=temp.label, random_state=42)

vec = TfidfVectorizer(ngram_range=(1, 2), min_df=2, max_features=50000)
clf = LogisticRegression(max_iter=1000).fit(vec.fit_transform(train.clean_text), train.label)
pred = clf.predict(vec.transform(test.clean_text))

laporan = classification_report(test.label, pred, target_names=["valid", "hoaks"], digits=4)
cm = confusion_matrix(test.label, pred)
nama = np.array(vec.get_feature_names_out()); w = clf.coef_[0]
teks = (f"Data latih/validasi/uji: {len(train)}/{len(val)}/{len(test)}\n\n{laporan}\n"
        f"Confusion matrix [[TN FP],[FN TP]]:\n{cm}\n\n"
        f"Kata paling condong hoaks: {list(nama[np.argsort(w)[-15:][::-1]])}\n"
        f"Kata paling condong valid: {list(nama[np.argsort(w)[:15]])}\n")
os.makedirs("hasil", exist_ok=True)
open("hasil/baseline_laporan.txt", "w", encoding="utf-8").write(teks)
print(teks)