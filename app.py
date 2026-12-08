from pathlib import Path

import streamlit as st  # Streamlit: framework pentru interfață web rapidă
import pandas as pd     # pandas: manipulare și analiză tabele (DataFrame)
import numpy as np      # numpy: operații numerice și array-uri
import matplotlib.pyplot as plt  # matplotlib.pyplot: plot-uri de bază
import seaborn as sns   # seaborn: vizualizări statistice (bazate pe matplotlib)

from sklearn.preprocessing import StandardScaler, LabelEncoder  # scaler și encoder pentru preprocesare
from sklearn.cluster import KMeans  # algoritm KMeans pentru clustering
from sklearn.linear_model import LinearRegression  # model regresie liniară
from sklearn.model_selection import train_test_split  # împărțire set date antrenament/test
from sklearn.metrics import mean_squared_error, r2_score  # metrici regresie
from sklearn.linear_model import LogisticRegression  # model regresie logistică (clasificare)
from sklearn.metrics import accuracy_score, classification_report  # metrici clasificare
import geopandas as gpd  # geopandas: date geospațiale și shapefiles
import statsmodels.api as sm  # statsmodels: regresii/analiză statistică avansată

# -----------------------------
# CONFIG
# -----------------------------
st.set_page_config(page_title="Food Waste Analysis - Synthetic Data", layout="wide")

st.title("Analiza risipei alimentare - date sintetice")

# -----------------------------
# LOAD DATA
# -----------------------------
DATA_FILE = Path(__file__).with_name("lidl_food_waste_dataset.csv")
df = pd.read_csv(DATA_FILE)  # încarcă fișier CSV într-un DataFrame pandas

st.subheader("Previzualizare Set de Date")  # subtitlu pentru previzualizare
st.dataframe(df.head())  # afișează primele rânduri ale DataFrame-ului în UI

# -----------------------------
# DATA CLEANING
# -----------------------------
st.subheader("Curatare Date")  # subtitlu secțiune curățare

# afișează numărul de valori lipsă pe fiecare coloană
st.write("Valori lipsă:", df.isnull().sum())

# elimină rândurile cu orice valoare NaN (simplu, dar distructiv)
df = df.dropna()

# elimină outlierii foarte mari în 'quantity_wasted' (taie top 1%)
df = df[df["quantity_wasted"] < df["quantity_wasted"].quantile(0.99)]

st.success("Date curatate cu succes!")  # mesaj de confirmare în UI

# -----------------------------
# BASIC ANALYSIS
# -----------------------------
st.subheader("Deseuri dupa Categorie")  # subtitlu analiza pe categorie
st.write("Total deseuri alimentare (kg) grupate pe categorie produs - identifica care tipuri de produse genereaza cele mai multe deseuri.")

# calculează suma deșeurilor pe fiecare categorie de produs
waste_cat = df.groupby("product_category")["quantity_wasted"].sum()

# creează figura și plotează un bar chart pentru 'waste_cat'
fig, ax = plt.subplots(figsize=(12, 5))
waste_cat.plot(kind="bar", ax=ax, color='steelblue')
ax.set_title("Total Deseuri Alimentare dupa Categorie Produs (kg)", fontsize=14, fontweight='bold')
ax.set_xlabel("Categorie Produs", fontsize=12)
ax.set_ylabel("Cantitate Risipita (kg)", fontsize=12)
ax.grid(axis='y', alpha=0.3)  # grid pe axa y pentru citire ușoară
plt.xticks(rotation=45, ha='right')  # rotește etichetele pentru lizibilitate
st.pyplot(fig)  # afișează figura în Streamlit

# -----------------------------
# COUNTRY ANALYSIS
# -----------------------------
st.subheader("Deseuri dupa Tara")  # subtitlu analiza pe țară
st.write("Total deseuri alimentare (kg) grupate pe tara - compara nivelurile de deseuri in diferite regiuni.")

# suma deșeurilor pe țară
waste_country = df.groupby("country")["quantity_wasted"].sum()

fig, ax = plt.subplots(figsize=(12, 5))
waste_country.plot(kind="bar", ax=ax, color='coral')
ax.set_title("Total Deseuri Alimentare dupa Tara (kg)", fontsize=14, fontweight='bold')
ax.set_xlabel("Tara", fontsize=12)
ax.set_ylabel("Cantitate Risipita (kg)", fontsize=12)
ax.grid(axis='y', alpha=0.3)
plt.xticks(rotation=45, ha='right')
st.pyplot(fig)

# -----------------------------
# GEOSPATIAL ANALYSIS
# -----------------------------
st.subheader("Harta Deseurilor in Europa")  # subtitlu harta geospațială

try:
    world = gpd.read_file(
        "https://naciscdn.org/naturalearth/110m/cultural/ne_110m_admin_0_countries.zip"
    )
except Exception as exc:
    st.warning("Harta nu a putut fi încărcată; afișez graficul alternativ.")
    with st.expander("Detalii pentru diagnostic"):
        st.code(str(exc))
    fig, ax = plt.subplots(figsize=(12, 6))
    waste_country.sort_values(ascending=False).head(10).plot(kind='barh', ax=ax)
    ax.set_xlabel("Total Deseuri (kg)")
    ax.set_title("Top 10 Tari dupa Deseuri")
    st.pyplot(fig)
else:
    # transformă seria waste_country într-un DataFrame pentru merge
    waste_country_df = waste_country.reset_index()
    waste_country_df.columns = ['country', 'total_waste']
    # face merge între geodate și valorile calculate (aliniere după nume țară)
    world = world.merge(waste_country_df, left_on='NAME', right_on='country', how='left')
    # înlocuiește NaN cu 0 pentru țările fără date
    world['total_waste'] = world['total_waste'].fillna(0)

    # filtrează doar Europa
    europe = world[world['CONTINENT'] == 'Europe']

    # plotează harta choropleth a Europei colorată după total_waste
    fig, ax = plt.subplots(1, 1, figsize=(15, 10))
    europe.plot(column='total_waste', ax=ax, legend=True, cmap='OrRd', edgecolor='k')
    ax.set_xlim([-10, 40])  # limite longitudine pentru zoom pe Europa
    ax.set_ylim([35, 71])   # limite latitudine pentru zoom pe Europa
    ax.set_title("Deseuri Alimentare in Tarile Europene (kg)")
    st.pyplot(fig)

# -----------------------------
# PROGRAM EFFECTIVENESS
# -----------------------------
st.subheader("Eficacitate Programe Gospodarie Deseuri")
st.write("Deseuri medii, pierderi venit si economii CO2 dupa tip program - evalueaza care programe sunt cele mai eficace.")

# calculează mediile per tip de program pentru câteva coloane relevante
program_analysis = df.groupby("waste_management_program")[
    ["quantity_wasted", "revenue_loss_eur", "co2_emissions_saved_kg"]
].mean()

# redenumește coloanele pentru afișare prietenoasă
program_analysis_renamed = program_analysis.rename(columns={
    "quantity_wasted": "Deseuri Medii (kg)",
    "revenue_loss_eur": "Pierderi Venit Medii (EUR)",
    "co2_emissions_saved_kg": "CO2 Economisit (kg)"
})

st.dataframe(program_analysis_renamed.round(2))  # afișează tabel rotunjit la 2 zecimale

# -----------------------------
# ENCODING
# -----------------------------
st.subheader("Codificarea Datelor")  # subtitlu preprocesare categorice

# creează un LabelEncoder (atenție: reînfolosirea aceluiași obiect peste două coloane suprascrie mapping intern)
le = LabelEncoder()

df_encoded = df.copy()  # copie pentru a nu modifica originalul
# potrivește și transformă 'product_category' în valori numerice (0..n-1)
df_encoded["product_category"] = le.fit_transform(df_encoded["product_category"])
# potrivește și transformă 'waste_management_program' (reaplicând encoder pe o altă coloană)
df_encoded["waste_management_program"] = le.fit_transform(df_encoded["waste_management_program"])

# -----------------------------
# SCALING
# -----------------------------
scaler = StandardScaler()  # standardizare: va transforma caracteristicile la media 0 și deviația standard 1

features = df_encoded[[
    "quantity_stocked",
    "quantity_wasted",
    "unit_price_eur",
    "discount_rate"
]]  # selectează coloanele numerice relevante pentru scalare

scaled_features = scaler.fit_transform(features)  # potrivește scaler pe date și returnează array normalizat
# -----------------------------
# CORRELATION ANALYSIS (Seaborn)
# -----------------------------
st.subheader("Analiza Corelatie")
st.write("Harta termica aratand corellatiile intre variabilele numerice - identifica relatiile intre deseuri, pret si pierderi.")

# selectează coloanele numerice pentru matricea de corelație
numeric_cols = df_encoded[[
    "quantity_stocked",
    "quantity_wasted",
    "unit_price_eur",
    "revenue_loss_eur",
    "discount_rate",
    "co2_emissions_saved_kg"
]]

fig, ax = plt.subplots(figsize=(10, 8))
# calculează corelațiile și afișează heatmap cu valori annotate (2 zecimale)
sns.heatmap(numeric_cols.corr(), annot=True, fmt=".2f", cmap="coolwarm", ax=ax, cbar_kws={"label": "Correlation"}, square=True)
ax.set_title("Matrice Corelatie intre Variabile", fontsize=14, fontweight='bold')
st.pyplot(fig)
# -----------------------------
# CLUSTERING (KMeans)
# -----------------------------
st.subheader("Clustering Magazine")
st.write(
    "Clustering K-Means pentru a grupa magazinele pe baza caracteristicilor selectate. "
    "Culorile diferențiază grupurile; ID-urile clusterelor sunt arbitrare."
)

# inițializează KMeans cu 3 clustere și seed pentru reproducibilitate
kmeans = KMeans(n_clusters=3, random_state=42)
# atribuie fiecărui rând un cluster (pe baza scaled_features)
df_encoded["cluster"] = kmeans.fit_predict(scaled_features)

fig, ax = plt.subplots(figsize=(10, 6))
# scatter plot: quantity_wasted vs revenue_loss_eur, colorat după cluster
scatter = ax.scatter(
    df_encoded["quantity_wasted"],
    df_encoded["revenue_loss_eur"],
    c=df_encoded["cluster"],
    cmap='viridis',
    s=100,
    alpha=0.6,
    edgecolors='black'
)
ax.set_title("Clustering Magazine: Deseuri vs Pierderi Venit", fontsize=14, fontweight='bold')
ax.set_xlabel("Cantitate Risipita (kg)", fontsize=12)
ax.set_ylabel("Pierderi Venit (EUR)", fontsize=12)
cbar = plt.colorbar(scatter, ax=ax)
cbar.set_label("Cluster", fontsize=12)
ax.grid(alpha=0.3)
st.pyplot(fig)

st.write(
    "ID-urile clusterelor sunt atribuite de K-Means și nu reprezintă, prin ele "
    "însele, niveluri ordonate de eficiență."
)

# -----------------------------
# LOGISTIC REGRESSION
# -----------------------------
st.subheader("Regresie Logistica (Clasificare Deseuri Mari)")
st.write("Model de clasificare binara: prezice daca un magazin va avea DESEURI MARI (peste mediana) sau DESEURI SCAZUTE pe baza strategiilor de stoc, pret si reduceri.")

# definește pragul: mediana cantității risipite
median_waste = df_encoded["quantity_wasted"].median()
# creează eticheta binară: 1 dacă peste mediana, altfel 0
df_encoded["high_waste"] = (df_encoded["quantity_wasted"] > median_waste).astype(int)
# variabile explicative pentru modelul logistic
X_log = df_encoded[["quantity_stocked", "unit_price_eur", "discount_rate", "product_category"]]
y_log = df_encoded["high_waste"]
# împarte datele (20% test), cu random_state pentru reproducibilitate
X_train_log, X_test_log, y_train_log, y_test_log = train_test_split(X_log, y_log, test_size=0.2, random_state=42)
log_model = LogisticRegression(random_state=42)  # inițializează modelul
log_model.fit(X_train_log, y_train_log)  # antrenează modelul
y_pred_log = log_model.predict(X_test_log)  # prezice pe setul de test
accuracy = accuracy_score(y_test_log, y_pred_log)  # calculează acuratețea
st.write(f"**Acuratete Model: {accuracy:.2%}**")
st.write("**Raport Clasificare:**")
st.text(classification_report(y_test_log, y_pred_log))  # afișează precision/recall/f1

# -----------------------------
# REGRESSION (Predict Loss)
# -----------------------------
st.subheader("Model Regresie Liniara (Predicte Pierderi Venit)")
st.write("Regresie liniara pentru a prezice pierderi venit (EUR) pe baza cantitatii stoc, cantitatii deseuri, pret unitar si rata reduceri.")

# definește X și y pentru regresie
X = df_encoded[[
    "quantity_stocked",
    "quantity_wasted",
    "unit_price_eur",
    "discount_rate",
    "product_category"
]]
y = df_encoded["revenue_loss_eur"]

# împarte datele (implicit fără random_state; poți adăuga random_state pentru reproducibilitate)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = LinearRegression()  # inițializează modelul de regresie liniară
model.fit(X_train, y_train)  # antrenează modelul pe datele de antrenament

y_pred = model.predict(X_test)  # prezice pe setul de test

r2 = r2_score(y_test, y_pred)  # R²: proporție din varianță explicată de model
mse = mean_squared_error(y_test, y_pred)  # eroarea medie pătratică
rmse = np.sqrt(mse)  # radacina MSE: interpretabile în unități originale

st.write(f"**Scor R² (varianta explicata):** {r2:.4f}")
st.write(f"**MSE (Eroare Medie Patratica):** {mse:.2f}")
st.write(f"**RMSE (Radacina Erorii Medii Patratice):** {rmse:.2f} EUR")

# -----------------------------
# STATS MODELS MULTIPLE REGRESSION
# -----------------------------
st.subheader("Regresie Multipla Statsmodels")  # analiză detaliată cu statsmodels

# adaugă coloana constantă (intercept) la X pentru OLS
X_sm = sm.add_constant(X)
model_sm = sm.OLS(y, X_sm).fit()  # potrivește modelul OLS (statsmodels)
st.write(model_sm.summary())  # afișează sumar statistic complet (coeficienți, p-valori etc.)

# -----------------------------
# PREDICTION TOOL
# -----------------------------
st.subheader("Predicte Pierderi Venit")  # mini-tool pentru a testa predicții pe baza inputului utilizator

# controale UI pentru inputuri: slider-e
qty_stocked = st.slider("Cantitate Depozitata", 0, 300, 100)
qty_wasted = st.slider("Cantitate Risipita", 0, 150, 20)
price = st.slider("Pret Unitar", 1.0, 30.0, 5.0)
discount = st.slider("Reducere", 0.0, 0.5, 0.1)

input_data = pd.DataFrame(
    [[qty_stocked, qty_wasted, price, discount, 1]],
    columns=X.columns,
)
prediction = model.predict(input_data)  # prezice folosind modelul antrenat

st.success(f"Pierderi Venit Estimate: {prediction[0]:.2f} EUR")

# -----------------------------
# FINAL INSIGHTS
# -----------------------------
st.subheader("Insights Afaceri")  # concluzii și recomandări pe baza analizei

st.markdown("""
- Categoriile cu deseuri mari ar trebui sa primeasca reduceri dinamice mai devreme
- Expansiunea programelor de refolosire reduce deseurile si mareste economiile de CO2
- Predictia cererii bazata pe IA poate reduce suprastocajul
- Magazinele din clustere cu deseuri mari au nevoie de optimizare operationala
""")
