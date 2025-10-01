import streamlit as st
import pandas as pd
import plotly.express as px
import folium
from streamlit_folium import st_folium
import os
from datetime import datetime

# Ensure data folder exists
os.makedirs("data", exist_ok=True)
csv_file = "data/issues.csv"

# Initialize CSV if not exists
if not os.path.exists(csv_file):
    df_init = pd.DataFrame(columns=["Issue", "Location", "Latitude", "Longitude", "Status", "Date"])
    df_init.to_csv(csv_file, index=False)

# Load Data
def load_data():
    df = pd.read_csv(csv_file)
    # Fix NaN issues
    df["Latitude"] = df["Latitude"].fillna(23.36)
    df["Longitude"] = df["Longitude"].fillna(85.33)
    df["Status"] = df["Status"].fillna("Submitted")
    return df

def save_data(df):
    df.to_csv(csv_file, index=False)

# ---------------- Streamlit App ----------------
st.set_page_config(page_title="Civic Issue Tracker", layout="wide")
st.title("🚀 Jharkhand Civic Issue Tracker")

menu = st.sidebar.radio("📌 Navigation", ["Report Issue", "Dashboard", "Manage Issues"])

# ---------------- Report Issue ----------------
if menu == "Report Issue":
    st.subheader("📝 Report a Civic Issue")
    issue = st.text_input("Describe the Issue")
    location = st.text_input("Location (Area/Street)")
    lat = st.text_input("Latitude (optional)")
    lon = st.text_input("Longitude (optional)")

    if st.button("Submit Issue"):
        if issue and location:
            try:
                lat_val = float(lat) if lat else None
                lon_val = float(lon) if lon else None
            except:
                st.error("⚠ Please enter valid Latitude/Longitude")
                lat_val, lon_val = None, None

            new_issue = {
                "Issue": issue,
                "Location": location,
                "Latitude": lat_val,
                "Longitude": lon_val,
                "Status": "Submitted",
                "Date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            df = load_data()
            df = pd.concat([df, pd.DataFrame([new_issue])], ignore_index=True)
            save_data(df)
            st.success("✅ Issue Submitted Successfully!")
        else:
            st.error("⚠ Please enter at least Issue and Location")

# ---------------- Dashboard ----------------
elif menu == "Dashboard":
    st.subheader("📊 Civic Issues Dashboard")
    df = load_data()

    if df.empty:
        st.info("No issues reported yet.")
    else:
        col1, col2 = st.columns(2)

        with col1:
            status_count = df["Status"].value_counts().reset_index()
            status_count.columns = ["Status", "Count"]
            fig1 = px.bar(status_count, x="Status", y="Count", color="Status", title="Issue Status Overview")
            st.plotly_chart(fig1, use_container_width=True)

        with col2:
            issues_over_time = df.groupby(df["Date"].str[:10]).size().reset_index(name="Count")
            fig2 = px.line(issues_over_time, x="Date", y="Count", markers=True, title="Issues Reported Over Time")
            st.plotly_chart(fig2, use_container_width=True)

        # Map
        st.subheader("🗺️ Issue Locations Map")
        m = folium.Map(location=[23.61, 85.27], zoom_start=6)
        for _, row in df.dropna(subset=["Latitude", "Longitude"]).iterrows():
            folium.Marker(
                [row["Latitude"], row["Longitude"]],
                popup=f"{row['Issue']} ({row['Status']}) - {row['Location']}"
            ).add_to(m)
        st_folium(m, width=700, height=500)

# ---------------- Manage Issues ----------------
elif menu == "Manage Issues":
    st.subheader("⚙️ Manage Reported Issues")
    df = load_data()

    if df.empty:
        st.info("No issues to manage.")
    else:
        st.dataframe(df)

        idx = st.number_input("Enter Issue Index to Update", min_value=0, max_value=len(df)-1, step=1)
        new_status = st.selectbox("Update Status", ["Submitted", "In Progress", "Resolved"])
        if st.button("Update Status"):
            df.at[idx, "Status"] = new_status
            save_data(df)
            st.success("✅ Status Updated Successfully!")
