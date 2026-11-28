
import streamlit as st
import pulp
import matplotlib.pyplot as plt
import numpy as np

# Configuration de la page web
st.set_page_config(page_title="Solveur PL", layout="wide")
st.title("📊 Résolution de Problème Linéaire")
st.write("Modifiez les contraintes dans le menu de gauche pour voir le graphique et les résultats se mettre à jour.")

# --- MENU DE GAUCHE (Saisie des données) ---
st.sidebar.header("1. Fonction Objectif (Z)")
c1_obj = st.sidebar.number_input("Coefficient de x1", value=100)
c2_obj = st.sidebar.number_input("Coefficient de x2", value=200)

st.sidebar.header("2. Contraintes")

st.sidebar.subheader("Contrainte 1")
a1 = st.sidebar.number_input("a1 (coef x1)", value=4)
a2 = st.sidebar.number_input("a2 (coef x2)", value=3)
b1 = st.sidebar.number_input("Limite (b1)", value=240)

st.sidebar.subheader("Contrainte 2")
a3 = st.sidebar.number_input("a3 (coef x1)", value=2)
a4 = st.sidebar.number_input("a4 (coef x2)", value=1)
b2 = st.sidebar.number_input("Limite (b2)", value=100)

st.sidebar.subheader("Contrainte 3 (max x2)")
b3 = st.sidebar.number_input("Limite (b3)", value=60)

# --- PARTIE 1 : RESOLUTION AVEC PULP ---
prob = pulp.LpProblem("Probleme", pulp.LpMaximize)

x1 = prob.add_variable("x1", lowBound=0)
x2 = prob.add_variable("x2", lowBound=0)

# Objectif
prob += c1_obj * x1 + c2_obj * x2, "Z"

# Contraintes
prob += a1 * x1 + a2 * x2 <= b1, "C1"
prob += a3 * x1 + a4 * x2 <= b2, "C2"
prob += x2 <= b3, "C3"

# Résolution
prob.solve()

# --- PARTIE 2 : AFFICHAGE DES RESULTATS ET DU GRAPHIQUE ---
col1, col2 = st.columns(2)

with col1:
    st.header("Résultats Optimaux (PuLP)")

    if pulp.LpStatus[prob.status] == 'Optimal':
        st.success("Solution optimale trouvée !")
        st.metric(label="Valeur maximale de Z", value=f"{pulp.value(prob.objective):.2f}")
        st.metric(label="Quantité optimale x1", value=f"{x1.varValue:.2f}")
        st.metric(label="Quantité optimale x2", value=f"{x2.varValue:.2f}")
    else:
        st.error("Aucune solution optimale trouvée (vérifiez vos contraintes).")

with col2:
    st.header("Approche Graphique")
    fig, ax = plt.subplots()

    # Création des lignes pour le graphique
    x1_vals = np.linspace(
        0,
        max(b1/a1 if a1!=0 else 100, b2/a3 if a3!=0 else 100),
        400
    )

    # Droite C1
    if a2 != 0:
        x2_c1 = (b1 - a1 * x1_vals) / a2
        ax.plot(x1_vals, x2_c1, label=f'{a1}x1 + {a2}x2 <= {b1}')

    # Droite C2
    if a4 != 0:
        x2_c2 = (b2 - a3 * x1_vals) / a4
        ax.plot(x1_vals, x2_c2, label=f'{a3}x1 + {a4}x2 <= {b2}')

    # Droite C3
    ax.axhline(y=b3, color='g', linestyle='--', label=f'x2 <= {b3}')

    # Limites du graphique
    ax.set_xlim(0, max(x1_vals))
    ax.set_ylim(
        0,
        max(b1/a2 if a2!=0 else 100, b2/a4 if a4!=0 else 100, b3) * 1.2
    )

    ax.set_xlabel('x1')
    ax.set_ylabel('x2')
    ax.legend()
    ax.grid(True)

    # Ajouter le point optimal
    if pulp.LpStatus[prob.status] == 'Optimal' and x1.varValue is not None:
        ax.plot(
            x1.varValue,
            x2.varValue,
            'ro',
            markersize=10,
            label='Solution Optimale'
        )
        ax.legend()

    st.pyplot(fig)
