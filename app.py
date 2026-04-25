import streamlit as st
import sympy as sp
import numpy as np
import matplotlib.pyplot as plt

# Setup Page
st.set_page_config(page_title="Calculus Studio", layout="wide")
st.title("Calculus Studio: Logic-First Solver")

# Sidebar for controls
st.sidebar.header("Mathematical Settings")
mode = st.sidebar.selectbox("Operation", ["Integration", "Derivative", "Limit", "Function Analysis"])
var_name = st.sidebar.text_input("Variable of Interest", "x")

col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("Input Section")
    user_input = st.text_input("Enter Equation (use '*' for multiplication, e.g., 2*x):", "x**2 + sin(x)")

with col2:
    st.subheader("Mathematical Result")
    
    if user_input:
        try:
            # 1. Define the math variable and parse expression
            target_var = sp.Symbol(var_name)
            # transform_eval=False prevents sympify from doing too much pre-calculation
            expr = sp.sympify(user_input)
            
            # 2. Logic Check: Is the variable actually in the equation?
            all_vars = expr.atoms(sp.Symbol)
            if target_var not in all_vars and len(all_vars) > 0:
                st.warning(f"⚠️ Variable '{var_name}' not found. Found: {all_vars}. Solving as a constant.")
            elif len(all_vars) == 0:
                st.info("💡 This is a constant expression (no variables).")

            # 3. Operations Logic
            if mode == "Integration":
                result = sp.integrate(expr, target_var)
                st.latex(rf"\int {sp.latex(expr)} \, d{var_name} = {sp.latex(result)} + C")
                
            elif mode == "Derivative":
                result = sp.diff(expr, target_var)
                st.latex(rf"\frac{{d}}{{d{var_name}}} ({sp.latex(expr)}) = {sp.latex(result)}")
                
            elif mode == "Limit":
                point = st.number_input(f"Value that {var_name} approaches:", value=0)
                result = sp.limit(expr, target_var, point)
                st.latex(rf"\lim_{{{var_name} \to {point}}} {sp.latex(expr)} = {sp.latex(result)}")
            
            elif mode == "Function Analysis":
                st.write(f"**Domain:** {sp.latex(sp.calculus.util.continuous_domain(expr, target_var, sp.S.Reals))}")
                st.write(f"**Simplified Form:**")
                st.latex(sp.latex(sp.simplify(expr)))

            # Step-by-Step Logic Expander
            with st.expander("View Logic Approach"):
                st.write(f"1. **Parsed Tokens:** {list(expr.atoms())}")
                st.write(f"2. **Target Variable:** {target_var}")
                st.write(f"3. **Applied Rule:** {mode} algorithm (Symbolic)")

        except sp.SympifyError:
            st.error("❌ **Syntax Error:** I can't read that. Did you forget a '*' or have mismatched brackets?")
        except Exception as e:
            st.error(f"❌ **Math Error:** {e}")

# Graphing Section
st.divider()
st.subheader("Visual Logic: Function Graph")

if user_input:
    try:
        # Create numerical function
        f_numeric = sp.lambdify(target_var, expr, modules=['numpy'])
        x_vals = np.linspace(-10, 10, 400)
        
        # Handle constant functions (like '5') which lambdify returns as a single int
        y_vals = f_numeric(x_vals)
        if isinstance(y_vals, (int, float, np.number)):
            y_vals = np.full_like(x_vals, y_vals)
        
        # Plotting
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.plot(x_vals, y_vals, label=f'f({var_name})', color='cyan', linewidth=2)
        
        # UI Styling to match Streamlit Dark
        ax.axhline(0, color='white', linewidth=0.8)
        ax.axvline(0, color='white', linewidth=0.8)
        ax.set_facecolor('#0e1117')
        fig.patch.set_facecolor('#0e1117')
        ax.tick_params(colors='white')
        ax.grid(True, linestyle=':', alpha=0.3)
        ax.legend()
        
        st.pyplot(fig)
        
    except Exception:
        st.info("Graphing unavailable for this specific input (e.g., multi-variable or complex-only results).")
