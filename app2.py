import streamlit as st
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import sympy as sp
import pandas as pd
import time
import re

st.set_page_config(page_title="Ultimate Math Visualization Suite", layout="wide")
st.title("🧠 Ultimate Advanced Mathematical Visualization Suite")

theme = st.sidebar.selectbox("Choose Theme", ["Light", "Dark"])
if theme == "Dark":
    st.markdown("""
        <style>
        body { background-color: #0c0f14 !important; color: white !important;}
        </style>
    """, unsafe_allow_html=True)

tabs = st.tabs([
    "🧮 Polynomial + Calculus",
    "🧊 Custom 3D Graphs",
    "🎯 Parametric Visualizer",
    "🎞️ Advanced Animations"
])

# =================================================================
# ====================== POLYNOMIAL + CALCULUS ====================
# =================================================================
with tabs[0]:
    st.header("🧮 Polynomial Visualizer + Calculus Engine")

    poly_input = st.text_input("Enter Polynomial", "3x^3 - 2x^2 - 4x + 7")

    x_min, x_max = st.slider("X-Axis Range", -20, 20, (-10, 10))
    resolution = st.slider("Resolution", 200, 5000, 1200)

    # ⭐️ NEW FEATURE — Y AXIS RANGE SLIDER
    y_min, y_max = st.slider("Y-Axis Range (Zoom Control)", -200, 200, (-20, 20))

    x = sp.Symbol('x')

    # ---------- SAFE POLYNOMIAL PARSER ----------
    def clean_polynomial(expr):
        expr = expr.lower().replace(" ", "")
        expr = expr.replace("^", "**")
        expr = re.sub(r"(\d)(x)", r"\1*\2", expr)
        expr = re.sub(r"(x)(\d)", r"\1*\2", expr)

        if not re.match(r"^[0-9x+\-*/().*]*$", expr):
            raise ValueError("Invalid characters detected")
        return expr

    try:
        expr_clean = clean_polynomial(poly_input)
        expr = sp.sympify(expr_clean)

        derivative = sp.diff(expr, x)

        # ---- FIX: Convert SymPy to NumPy to avoid JSON error ----
        f = sp.lambdify(x, expr, "numpy")
        d = sp.lambdify(x, derivative, "numpy")

        x_vals = np.linspace(x_min, x_max, resolution)
        f_vals = f(x_vals)
        d_vals = d(x_vals)

        show_derivative = st.checkbox("Show Derivative Curve", True)
        area_check = st.checkbox("Show Area Under Curve", False)

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=x_vals, y=f_vals, mode="lines", name="Polynomial"))

        if show_derivative:
            fig.add_trace(go.Scatter(
                x=x_vals,
                y=d_vals,
                mode="lines",
                name="Derivative",
                line=dict(dash="dash")
            ))

        if area_check:
            fig.add_trace(go.Scatter(
                x=np.concatenate([x_vals, x_vals[::-1]]),
                y=np.concatenate([f_vals, np.zeros_like(f_vals)]),
                fill="toself",
                name="Area Under Curve",
                opacity=0.3
            ))

        fig.update_layout(
            title="Polynomial & Calculus Visualization",
            xaxis_title="X",
            yaxis_title="Y",
            # ⭐️ APPLY Y-ZOOM RANGE HERE
            yaxis=dict(range=[y_min, y_max])
        )

        st.plotly_chart(fig, use_container_width=True)

        st.success(f"Derivative: **{sp.simplify(derivative)}**")

    except Exception as e:
        st.error("❌ Polynomial parsing failed. Try like: 3x^3 - 2x^2 + x - 1")
        st.exception(e)


# =================================================================
# ============================ 3D ================================
# =================================================================
with tabs[1]:
    st.header("🧊 Custom 3D Mathematical Graphing")

    type_3d = st.selectbox("Choose Graph Type", ["Surface", "Parametric 3D Curve"])

    if type_3d == "Surface":
        formula = st.text_input("Enter f(x,y)", "sin(x) + cos(y)")
        r = st.slider("Range", 5, 25, 10)

        x_vals = np.linspace(-r, r, 70)
        y_vals = np.linspace(-r, r, 70)
        X, Y = np.meshgrid(x_vals, y_vals)

        try:
            z_func = eval(
                formula,
                {"np": np,
                 "sin": np.sin,
                 "cos": np.cos,
                 "exp": np.exp,
                 "sqrt": np.sqrt},
                {"x": X, "y": Y}
            )

            fig = go.Figure(data=[go.Surface(z=z_func, x=X, y=Y, colorscale="Plasma")])
            fig.update_layout(
                title="Custom 3D Surface",
                scene=dict(zaxis_title="Z")
            )
            st.plotly_chart(fig, use_container_width=True)

        except Exception:
            st.error("Invalid Equation")

    else:
        t = np.linspace(0, 20, 500)
        option = st.selectbox(
            "Choose Curve",
            ["Helix", "Lissajous", "Spiral", "Trefoil"]
        )

        if option == "Helix":
            x = np.sin(t); y = np.cos(t); z = t
        elif option == "Lissajous":
            x = np.sin(3*t); y = np.sin(4*t); z = np.sin(5*t)
        elif option == "Spiral":
            x = t*np.sin(t); y = t*np.cos(t); z = t
        else:
            x = np.sin(t)+2*np.sin(2*t)
            y = np.cos(t)-2*np.cos(2*t)
            z = -np.sin(3*t)

        fig = go.Figure(data=[go.Scatter3d(x=x, y=y, z=z, mode="lines")])
        st.plotly_chart(fig, use_container_width=True)


# =================================================================
# ========================= PARAMETRIC ============================
# =================================================================
with tabs[2]:
    st.header("🎯 Parametric Curve Explorer")

    choice = st.selectbox("Choose Curve", [
        "Circle",
        "Ellipse",
        "Heart Shape",
        "Butterfly Curve",
        "Rose Curve"
    ])

    t = np.linspace(0, 10*np.pi, 1000)

    if choice == "Circle":
        x = np.cos(t); y = np.sin(t)

    elif choice == "Ellipse":
        x = 2*np.cos(t); y = np.sin(t)

    elif choice == "Heart Shape":
        x = 16*np.sin(t)**3
        y = 13*np.cos(t) - 5*np.cos(2*t) - 2*np.cos(3*t) - np.cos(4*t)

    elif choice == "Butterfly Curve":
        x = np.sin(t) * (np.exp(np.cos(t)) - 2*np.cos(4*t) + (np.sin(t/12))**5)
        y = np.cos(t) * (np.exp(np.cos(t)) - 2*np.cos(4*t) + (np.sin(t/12))**5)

    else:
        k = 5
        x = np.cos(k*t) * np.cos(t)
        y = np.cos(k*t) * np.sin(t)

    fig = px.line(x=x, y=y)
    fig.update_layout(title="Parametric Curve")
    st.plotly_chart(fig, use_container_width=True)


# =================================================================
# ========================= ANIMATION =============================
# =================================================================
with tabs[3]:
    st.header("🎞️ Advanced Animation Studio")

    speed = st.slider("Animation Speed", 0.01, 0.2, 0.05)

    x = np.linspace(0, 10, 400)
    fig = st.empty()

    for i in range(60):
        y = np.sin(x + i/2)
        chart = px.line(x=x, y=y, range_y=[-2, 2])
        fig.plotly_chart(chart, use_container_width=True)
        time.sleep(speed)

st.success("🔥 Y-Axis zoom added! Graphs are now easy & controlled 😊")
