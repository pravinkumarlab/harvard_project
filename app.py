import streamlit as st
import pandas as pd
from streamlit_option_menu import option_menu

from etl import fetch_objects, transform
from database import init_db, insert_dataframe, engine
from sql_queries import QUERIES
from home import show_home
from report import show_report

st.set_page_config(
    page_title="Harvard’s Artifacts Collection",
    layout="wide"
)

st.markdown(
    "<h2 style='text-align:center;'>🏛️ Harvard’s Artifacts Collection</h2>",
    unsafe_allow_html=True
)

# ─────────────────────────────────────────────
# SIDEBAR MENU
# ─────────────────────────────────────────────
with st.sidebar:
    selected = option_menu(
        "Main Menu",
        ["Home", "Queries", "Report"],
        icons=["house", "database", "file-earmark-text"],
        default_index=0
    )

# ─────────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────────
if "stage" not in st.session_state:
    st.session_state.stage = None

if "dfs" not in st.session_state:
    st.session_state.dfs = None

if "raw_data" not in st.session_state:
    st.session_state.raw_data = None

# ─────────────────────────────────────────────
# HOME PAGE
# ─────────────────────────────────────────────
if selected == "Home":
    show_home()

# ─────────────────────────────────────────────
# QUERIES PAGE
# ─────────────────────────────────────────────
elif selected == "Queries":

    st.subheader("Artifact Data Collection & Analysis")

    st.info("""
    ### 🧭 How to Use This Application

    **Step 1 – Collect Data**  
    Select classification and fetch data.

    **Step 2 – Insert to SQL**  
    Store data in SQLite.

    **Step 3 – Run Queries**  
    Analyze using SQL queries.
    """)

    # ───────── BUTTONS
    c1, c2, c3 = st.columns(3)

    with c1:
        if st.button("▶ Collect Data"):
            st.session_state.stage = "collect"

    with c2:
        if st.button("▶ Insert to SQL"):
            st.session_state.stage = "insert"

    with c3:
        if st.button("▶ SQL Queries"):
            st.session_state.stage = "sql"

    st.markdown("---")

    # ─────────────────────────────────────────
    # STAGE 1 — COLLECT
    # ─────────────────────────────────────────
    if st.session_state.stage == "collect":

        classification = st.selectbox(
            "Select Classification",
            [
                "Paintings", "Coins", "Sculpture", "Manuscripts",
                "Photographs", "Drawings", "Prints",
                "Textile Arts", "Archival Material",
                "Fragments", "Seals", "Straus Materials"
            ]
        )

        if st.button("Collect Data Now"):
            with st.spinner("Fetching data..."):
                records = fetch_objects(classification)
                meta, media, colors = transform(records)

                st.session_state.dfs = (meta, media, colors)

            st.success("Data collected successfully")

    # ─────────────────────────────────────────
    # STAGE 2 — INSERT INTO SQL
    # ─────────────────────────────────────────
    elif st.session_state.stage == "insert":

        if st.session_state.dfs is None:
            st.warning("Please collect data first.")
        else:
            if st.button("Insert into Database"):

                init_db()

                meta, media, colors = st.session_state.dfs

                #  REMOVE DUPLICATES (important)
                existing_ids = pd.read_sql("SELECT id FROM artifact_metadata", engine)
                if not existing_ids.empty:
                    meta = meta[~meta["id"].isin(existing_ids["id"])]

                existing_media = pd.read_sql("SELECT objectid FROM artifact_media", engine)
                if not existing_media.empty:
                    media = media[~media["objectid"].isin(existing_media["objectid"])]

                existing_colors = pd.read_sql("SELECT objectid FROM artifact_colors", engine)
                if not existing_colors.empty:
                    colors = colors[~colors["objectid"].isin(existing_colors["objectid"])]

                #  INSERT
                insert_dataframe(meta, "artifact_metadata")
                insert_dataframe(media, "artifact_media")
                insert_dataframe(colors, "artifact_colors")

                st.success("Data inserted successfully")
                # 🔥 SHOW INSERTED TABLES

                st.markdown("## 🏺 Artifact Metadata")
                meta_db = pd.read_sql(
                    "SELECT * FROM artifact_metadata ORDER BY classification",
                    engine
                )
                st.dataframe(meta_db, use_container_width=True)

                st.markdown("## 🖼️ Artifact Media")
                media_db = pd.read_sql(
                    "SELECT * FROM artifact_media",
                    engine
                )
                st.dataframe(media_db, use_container_width=True)

                st.markdown("## 🎨 Artifact Colors")
                colors_db = pd.read_sql(
                    "SELECT * FROM artifact_colors",
                    engine
                )
                st.dataframe(colors_db, use_container_width=True)

    # ─────────────────────────────────────────
    # STAGE 3 — SQL QUERIES
    # ─────────────────────────────────────────
    elif st.session_state.stage == "sql":

        st.subheader("SQL Queries")

        query_name = st.selectbox(
            "Select Query",
            list(QUERIES.keys())
        )

        object_id = None

        #  ONLY FOR QUERY 14
        if query_name == "14. List all colors used for a given artifact ID.":

            artifact_ids = pd.read_sql("""
                SELECT DISTINCT objectid 
                FROM artifact_colors 
                WHERE objectid IS NOT NULL
                ORDER BY objectid
            """, engine)

            object_id = st.selectbox("Select Artifact ID", artifact_ids["objectid"])

        # RUN BUTTON FOR ALL QUERIES
        if st.button("Run Query"):

            if query_name == "14. List all colors used for a given artifact ID.":
                query = QUERIES[query_name].format(object_id)
            else:
                query = QUERIES[query_name]

            df = pd.read_sql(query, engine)

            if df.empty:
                st.warning("No data found")
            else:
                st.dataframe(df, use_container_width=True)

# ─────────────────────────────────────────────
# REPORT PAGE
# ─────────────────────────────────────────────
elif selected == "Report":
    show_report()