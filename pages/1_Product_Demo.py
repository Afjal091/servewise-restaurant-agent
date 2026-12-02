"""ServeWise interactive order desk."""

import streamlit as st

from servewise.ordering import render_ordering


st.set_page_config(
    page_title="ServeWise | Order desk",
    page_icon="static/favicon.png",
    layout="wide",
    initial_sidebar_state="collapsed",
)

render_ordering()
