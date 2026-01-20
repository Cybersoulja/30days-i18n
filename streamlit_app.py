import glob
import os
import re
import gettext

import pandas as pd
import streamlit as st
from PIL import Image

import language_constants

st.set_page_config(layout="wide")

if "language" not in st.session_state:
    st.session_state["language"] = "en"

selected_language = st.session_state["language"]

try:
    localizator = gettext.translation('messages', localedir='locale', languages=[selected_language])
    localizator.install()
    _ = localizator.gettext
except Exception as e:
    def _(s): return s

query_params = st.experimental_get_query_params()


def update_params():
    st.experimental_set_query_params(
        challenge=st.session_state.day)


def format_day(label):
    return _("Day {day}").format(day=int(re.search(r'\d+', label).group()))


md_files = sorted(
    [int(x.strip("Day").strip(".md")) for x in glob.glob1(f"content/{selected_language}", "*.md")]
)

placeholder = st.empty()
with placeholder:
    st.write(_("Day {day}").format(day=1))
placeholder.empty()

# Logo and Navigation
col1, col2, col3 = st.columns((1, 4, 1))
with col2:
    if os.path.exists("streamlit-logo-secondary-colormark-darktext.png"):
        st.image(Image.open("streamlit-logo-secondary-colormark-darktext.png"))
    else:
        st.write("Streamlit Logo")
st.markdown(_("# 30 Days of Streamlit"))

days_list = [f"Day{x}" for x in md_files]

if query_params:
    try:
        selected_day = query_params["challenge"][0]
        if selected_day in days_list:
            st.session_state.day = selected_day
    except KeyError:
        st.session_state.day = days_list[0]

if "day" not in st.session_state:
    st.session_state.day = days_list[0] if days_list else "Day1"

selected_day = st.selectbox(
    _("Start the Challenge 👇"), days_list, key="day", on_change=update_params,
    format_func=format_day
)

with st.expander(_("About the #30DaysOfStreamlit")):
    st.markdown(_(
        """
    The **#30DaysOfStreamlit** is a coding challenge designed to help you get started in building Streamlit apps.
    
    Particularly, you'll be able to:
    - Set up a coding environment for building Streamlit apps
    - Build your first Streamlit app
    - Learn about all the awesome input/output widgets to use for your Streamlit app
    """
    ))

# Sidebar
st.sidebar.header(_("Language"))
def on_language_change():
    st.session_state["language"] = st.session_state["language_selector"]

languages = list(language_constants.LANGUAGE_FLAG_DICTIONARY.keys())
try:
    index = languages.index(st.session_state["language"])
except ValueError:
    index = 0

st.sidebar.selectbox(
    "Select a language",
    languages,
    index=index,
    key="language_selector",
    on_change=on_language_change,
    format_func=lambda x: f"{language_constants.LANGUAGE_FLAG_DICTIONARY.get(x, '')} {x}"
)


st.sidebar.header(_("About"))
st.sidebar.markdown(_(
    "[Streamlit](https://streamlit.io) is a Python library that allows the creation of interactive, data-driven web applications in Python."
))

st.sidebar.header(_("Resources"))
st.sidebar.markdown(_(
    """
- [Streamlit Documentation](https://docs.streamlit.io/)
- [Cheat sheet](https://docs.streamlit.io/library/cheatsheet)
- [Book](https://www.amazon.com/dp/180056550X) (Getting Started with Streamlit for Data Science)
- [Blog](https://blog.streamlit.io/how-to-master-streamlit-for-data-science/) (How to master Streamlit for data science)
"""
))

st.sidebar.header(_("Deploy"))
st.sidebar.markdown(_(
    "You can quickly deploy Streamlit apps using [Streamlit Community Cloud](https://streamlit.io/cloud) in just a few clicks."
))

# Display content
for day in days_list:
    if selected_day == day:
        st.markdown(_("# 🗓️ Which {day_num}").format(day_num=int(re.search(r'\d+', day).group())))
        with open(f"content/{selected_language}/{day}.md", "r") as f:
            st.markdown(f.read())
        if os.path.isfile(f"content/{selected_language}/figures/{day}.csv"):
            st.markdown("---")
            st.markdown(_("### Figures"))
            df = pd.read_csv(f"content/{selected_language}/figures/{day}.csv", engine="python")
            for i in range(len(df)):
                st.image(f"content/{selected_language}/images/{df.img[i]}")
                st.info(f"{df.figure[i]}: {df.caption[i]}")
