import streamlit as st

def require_login():
    
    if "account" not in st.session_state:
        st.error("Geen account ingelogd.")
        st.stop()
        
    return st.session_state["account"]