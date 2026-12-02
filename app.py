"""ServeWise landing page."""

import streamlit as st

from servewise.landing import render_landing


st.set_page_config(
    page_title="ServeWise | The order, heard right",
    page_icon="static/favicon.png",
    layout="wide",
    initial_sidebar_state="collapsed",
)

render_landing()
