"""
IMDb Visualization & Analysis Module.
This module fetches data from MongoDB, cleans it using Pandas,
performs statistical analysis, and generates Seaborn visualizations.
Target: Extra points for Data Cleaning (+10), Analysis (+5), and Visualization (+5).
"""

import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from dotenv import load_dotenv
from databasemanager import MongoDBManager

# 1. AYARLAR VE BAĞLANTI
# ---------------------------------------------------------
load_dotenv()
MY_URI = os.getenv("MONGO_URI")

# Veritabanı bağlantısı
print("--> Connecting to MongoDB...")
db_manager = MongoDBManager(MY_URI, "IMDb_Archive", "Allcontent")
db_manager.connect()

# 2. VERİ ÇEKME (DATA FETCHING)
# ---------------------------------------------------------
print("--> Fetching data from collection...")
# MongoDB cursor'ını listeye, oradan da Pandas DataFrame'e çeviriyoruz
raw_data = list(db_manager.collection.find({}, {"_id": 0})) # _id'yi dahil etme
df = pd.DataFrame(raw_data)

print(f"--> Raw data fetched. Total records: {len(df)}")

# 3. VERİ TEMİZLEME (DATA CLEANING) - [+10 Puanlık Kısım]
# ---------------------------------------------------------
# Hocanın istediği "Messy Data Cleaning" adımları burada:

# Adım 1: Eksik verileri temizle (Rating veya Year olmayan satırları at)
df_clean = df.dropna(subset=['rating', 'year', 'title'])

# Adım 2: Veri tiplerini garantiye al (Sayısal veriler string kalmasın)
df_clean['rating'] = pd.to_numeric(df_clean['rating'], errors='coerce')
df_clean['year'] = pd.to_numeric(df_clean['year'], errors='coerce')

# Adım 3: Tekrar eden (Duplicate) verileri temizle
df_clean = df_clean.drop_duplicates(subset=['title', 'year'])

# Adım 4: Yıl filtresi (Hatalı veri varsa, örn: yıl 0 veya 2030 ise temizle)
df_clean = df_clean[(df_clean['year'] > 1900) & (df_clean['year'] <= 2026)]

print(f"--> Data cleaning complete. Valid records: {len(df_clean)}")
print("-" * 50)


# 4. İSTATİSTİKSEL ANALİZ (ADVANCED ANALYSIS) - [+5 Puanlık Kısım]
# ---------------------------------------------------------
print("STATISTICAL ANALYSIS REPORT")
print("-" * 50)

# Temel İstatistikler (Mean, Max, Min, Std Dev)
stats = df_clean['rating'].describe()
print(f"Average Rating: {stats['mean']:.2f}")
print(f"Max Rating:     {stats['max']}")
print(f"Min Rating:     {stats['min']}")

# Quartiles (Çeyrekler) Hesabı - "Box Plot" mantığı
q1 = df_clean['rating'].quantile(0.25)
q3 = df_clean['rating'].quantile(0.75)
iqr = q3 - q1
print(f"25th Percentile (Q1): {q1}")
print(f"75th Percentile (Q3): {q3}")
print(f"Interquartile Range (IQR): {iqr:.2f}")
print("-" * 50)


# 5. GÖRSELLEŞTİRME (VISUALIZATION) - [+5 Puanlık Kısım]
# ---------------------------------------------------------
# Seaborn temasını ayarla
sns.set_theme(style="whitegrid")

# Grafiklerin sığacağı büyük bir pencere oluştur (2 satır, 2 sütun)
fig, axes = plt.subplots(2, 2, figsize=(16, 10))
fig.suptitle(f'IMDb Analysis Dashboard (N = {len(df_clean)})', fontsize=16)

# GRAFİK A: Rating Dağılımı (Histogram)
sns.histplot(data=df_clean, x="rating", kde=True, color="skyblue", ax=axes[0, 0])
axes[0, 0].set_title("Distribution of IMDb Ratings")
axes[0, 0].set_xlabel("Rating")

# GRAFİK B: Yıllara Göre Film Sayısı (Line Plot)
movies_per_year = df_clean['year'].value_counts().sort_index()
sns.lineplot(x=movies_per_year.index, y=movies_per_year.values, color="coral", ax=axes[0, 1])
axes[0, 1].set_title("Content Volume Over Years")
axes[0, 1].set_ylabel("Number of Movies/Shows")

# GRAFİK C: Puanların Kutu Grafiği (Box Plot) - İstatistiksel Analiz Görseli
sns.boxplot(x=df_clean["rating"], color="lightgreen", ax=axes[1, 0])
axes[1, 0].set_title("Box Plot of Ratings (Outlier Detection)")

# GRAFİK D: En Yüksek Puanlı 10 Film (Bar Plot)
top_10 = df_clean.sort_values(by="rating", ascending=False).head(10)
sns.barplot(data=top_10, x="rating", y="title", palette="viridis", ax=axes[1, 1])
axes[1, 1].set_title("Top 10 Highest Rated Content")
axes[1, 1].set_xlabel("Rating")

# Düzenleme ve Gösterme
plt.tight_layout()
print("--> Generating plots...")
plt.show()