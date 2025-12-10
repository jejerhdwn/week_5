import streamlit as st
import random, math, os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import hsv_to_rgb

# -----------------------------
# CSV 파일 준비
# -----------------------------
PALETTE_FILE = "palette.csv"

# 초기 팔레트 생성
default_palette = [
    {"name": "sky",           "r": 0.40, "g": 0.70, "b": 1.00},
    {"name": "sun",           "r": 1.00, "g": 0.80, "b": 0.20},
    {"name": "forest",        "r": 0.20, "g": 0.60, "b": 0.30},
    {"name": "vintage_brown", "r": 0.55, "g": 0.40, "b": 0.30},
    {"name": "vintage_red",   "r": 0.70, "g": 0.30, "b": 0.35},
    {"name": "dusty_pink",    "r": 0.85, "g": 0.65, "b": 0.70},
    {"name": "sage_green",    "r": 0.60, "g": 0.70, "b": 0.55},
    {"name": "cream",         "r": 0.95, "g": 0.90, "b": 0.80},
    {"name": "muted_orange",  "r": 0.85, "g": 0.55, "b": 0.40},
    {"name": "soft_lilac",    "r": 0.75, "g": 0.65, "b": 0.80},
    {"name": "warm_olive",    "r": 0.50, "g": 0.55, "b": 0.35},
    {"name": "dusty_teal",    "r": 0.40, "g": 0.65, "b": 0.60},
    {"name": "light_caramel", "r": 0.90, "g": 0.75, "b": 0.55},
]

if not os.path.exists(PALETTE_FILE):
    pd.DataFrame(default_palette).to_csv(PALETTE_FILE, index=False)

# 읽기/쓰기 함수
def read_palette():
    return pd.read_csv(PALETTE_FILE)

def save_palette(df):
    df.to_csv(PALETTE_FILE, index=False)

# -----------------------------
# 팔레트 시각화
# -----------------------------
def show_palette(palette):
    fig, ax = plt.subplots(figsize=(6, 1.5))
    for i, c in enumerate(palette):
        ax.fill_between([i, i+1], 0, 1, color=c)
        ax.text(i+0.5, -0.2, f"{i+1}", ha="center", va="top", fontsize=8)
    ax.axis("off")
    st.pyplot(fig)

def load_csv_palette():
    df = read_palette()
    return [(row.r, row.g, row.b) for row in df.itertuples()]

# -----------------------------
# Blob 생성 함수
# -----------------------------
def blob(center=(0.5, 0.5), r=0.3, points=200, wobble=0.15):
    angles = np.linspace(0, 2*math.pi, points, endpoint=False)
    radii  = r * (1 + wobble*(np.random.rand(points)-0.5))
    x = center[0] + radii * np.cos(angles)
    y = center[1] + radii * np.sin(angles)
    return x, y

# -----------------------------
# 팔레트 생성
# -----------------------------
def make_palette(k=6, mode="pastel", base_h=0.60):
    cols = []

    if mode == "csv":
        return load_csv_palette()

    for _ in range(k):
        if mode == "pastel":
            h = random.random(); s = random.uniform(0.15,0.35); v = random.uniform(0.9,1.0)
        elif mode == "vivid":
            h = random.random(); s = random.uniform(0.8,1.0);  v = random.uniform(0.8,1.0)
        elif mode == "mono":
            h = base_h;         s = random.uniform(0.2,0.6);   v = random.uniform(0.5,1.0)
        else:  # random
            h = random.random(); s = random.uniform(0.3,1.0); v = random.uniform(0.5,1.0)
        cols.append(tuple(hsv_to_rgb([h,s,v])))

    return cols

# -----------------------------
# 포스터 생성
# -----------------------------
def draw_poster(n_layers=8, wobble=0.15, palette_mode="pastel", seed=0):
    random.seed(seed); np.random.seed(seed)
    fig, ax = plt.subplots(figsize=(6,8))
    ax.axis('off')
    ax.set_facecolor((0.97,0.97,0.97))

    palette = make_palette(6, mode=palette_mode)
    for _ in range(n_layers):
        cx, cy = random.random(), random.random()
        rr = random.uniform(0.15, 0.45)
        x, y = blob((cx,cy), r=rr, wobble=wobble)
        color = random.choice(palette)
        alpha = random.uniform(0.3, 0.6)
        ax.fill(x, y, color=color, alpha=alpha, edgecolor=(0,0,0,0))

    ax.text(0.05, 0.95, f"Generative Poster • {palette_mode}",
            transform=ax.transAxes, fontsize=12, weight="bold")

    st.pyplot(fig)

# =============================
# Streamlit UI
# =============================
st.title("🎨 Generative Abstract Poster — Palette & Poster Tool")

tab1, tab2 = st.tabs(["🎨 Poster Generator", "🎛 Palette Manager"])

# -----------------------------
# TAB 1 : Poster Generator
# -----------------------------
with tab1:
    st.subheader("Generate Poster")

    palette_mode = st.selectbox(
        "Palette Mode",
        ["pastel", "vivid", "mono", "random", "csv"]
    )

    n_layers = st.slider("Layers", 3, 20, 8)
    wobble = st.slider("Wobble", 0.01, 3.0, 0.15)
    seed = st.slider("Seed", 0, 9999, 0)

    if st.button("Generate Poster"):
        draw_poster(n_layers, wobble, palette_mode, seed)

# -----------------------------
# TAB 2 : Palette Manager
# -----------------------------
with tab2:
    st.subheader("Manage Custom CSV Palette")

    df = read_palette()
    st.dataframe(df)

    colA, colB = st.columns(2)

    # --- Add new color ---
    with colA:
        st.write("### ➕ Add Color")
        new_name = st.text_input("Name")
        r = st.slider("R", 0.0, 1.0, 0.5)
        g = st.slider("G", 0.0, 1.0, 0.5)
        b = st.slider("B", 0.0, 1.0, 0.5)

        if st.button("Add"):
            df.loc[len(df)] = [new_name, r, g, b]
            save_palette(df)
            st.success(f"Added {new_name}")

    # --- Delete color ---
    with colB:
        st.write("### 🗑 Delete Color")
        del_name = st.selectbox("Select color to delete", df["name"].tolist())
        if st.button("Delete"):
            df = df[df["name"] != del_name]
            save_palette(df)
            st.error(f"Deleted {del_name}")

    st.write("### 🎨 Current CSV Palette")
    show_palette(load_csv_palette())
