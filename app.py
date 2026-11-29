import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date, timedelta
from pathlib import Path

st.set_page_config(page_title="Trend Radar", page_icon="📈", layout="wide")

st.title("🌍 Trend Radar")
st.caption("Independent trend-research dashboard • Video and sound insights")

st.markdown(
    "Explore trend datasets you upload, filter by date and region, and compare video "
    "engagement and sound usage. This app is an independent analytics tool and is not "
    "affiliated with or endorsed by TikTok."
)
st.markdown(
    "[Terms of Service](./Terms_of_Service) · "
    "[Privacy Policy](./Privacy_Policy)"
)

DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)
VIDEO_COLUMNS = ["date", "region", "category", "creator", "caption", "hashtags",
                 "sound", "views", "likes", "comments", "shares", "url"]
SOUND_COLUMNS = ["date", "region", "sound", "artist", "videos_using_sound",
                 "views", "growth_pct", "url"]

def load_template(name, cols):
    path = DATA_DIR / name
    if path.exists():
        try:
            df = pd.read_csv(path)
            for c in cols:
                if c not in df.columns:
                    df[c] = None
            return df[cols]
        except Exception:
            pass
    return pd.DataFrame(columns=cols)

videos = load_template("videos.csv", VIDEO_COLUMNS)
sounds = load_template("sounds.csv", SOUND_COLUMNS)

with st.sidebar:
    st.header("Filters")
    today = date.today()
    start = st.date_input("From", today - timedelta(days=6))
    end = st.date_input("To", today)
    region = st.selectbox("Region", ["Worldwide", "United States", "United Kingdom",
                                     "Pakistan", "India", "Canada", "Australia"])
    st.divider()
    st.subheader("Import trend data")
    vu = st.file_uploader("Video CSV", type="csv", key="v")
    su = st.file_uploader("Sound CSV", type="csv", key="s")
    if vu:
        try:
            videos = pd.read_csv(vu)
            st.success("Video CSV loaded for this session.")
        except Exception as e:
            st.error(f"Could not read video CSV: {e}")
    if su:
        try:
            sounds = pd.read_csv(su)
            st.success("Sound CSV loaded for this session.")
        except Exception as e:
            st.error(f"Could not read sound CSV: {e}")

def filter_dates(df):
    if df.empty or "date" not in df:
        return df.copy()
    d = df.copy()
    d["date"] = pd.to_datetime(d["date"], errors="coerce").dt.date
    return d[(d["date"] >= start) & (d["date"] <= end)]

v, s = filter_dates(videos), filter_dates(sounds)
if region != "Worldwide":
    if "region" in v:
        v = v[v["region"].fillna("").str.casefold().isin([region.casefold(), "worldwide"])]
    if "region" in s:
        s = s[s["region"].fillna("").str.casefold().isin([region.casefold(), "worldwide"])]

a, b, c, d = st.columns(4)
a.metric("Video records", f"{len(v):,}")
b.metric("Sound records", f"{len(s):,}")
def total(df, col):
    return int(pd.to_numeric(df.get(col, pd.Series(dtype=float)), errors="coerce").fillna(0).sum())
c.metric("Video views", f"{total(v, 'views'):,}")
d.metric("Video likes", f"{total(v, 'likes'):,}")

tab1, tab2, tab3 = st.tabs(["📹 Videos", "🎵 Sounds", "📊 Analytics"])
with tab1:
    st.subheader("Video trend dataset")
    if v.empty:
        st.info("No records loaded. Upload a provider-exported videos CSV in the sidebar.")
    else:
        for col in ["views", "likes", "comments", "shares"]:
            if col in v: v[col] = pd.to_numeric(v[col], errors="coerce").fillna(0)
        rank = st.selectbox("Rank by", ["views", "likes", "shares", "comments"])
        v = v.sort_values(rank, ascending=False)
        st.dataframe(v, use_container_width=True, hide_index=True,
                     column_config={"url": st.column_config.LinkColumn("Video URL")})
        st.download_button("Download filtered videos", v.to_csv(index=False), "videos_filtered.csv")
with tab2:
    st.subheader("Sound trend dataset")
    if s.empty:
        st.info("No records loaded. Upload a provider-exported sounds CSV in the sidebar.")
    else:
        for col in ["videos_using_sound", "views", "growth_pct"]:
            if col in s: s[col] = pd.to_numeric(s[col], errors="coerce").fillna(0)
        rank = st.selectbox("Rank sounds by", ["videos_using_sound", "growth_pct", "views"])
        s = s.sort_values(rank, ascending=False)
        st.dataframe(s, use_container_width=True, hide_index=True,
                     column_config={"url": st.column_config.LinkColumn("Sound URL")})
        st.download_button("Download filtered sounds", s.to_csv(index=False), "sounds_filtered.csv")
with tab3:
    st.subheader("Trend analytics")
    if not v.empty and "date" in v and "views" in v:
        daily = v.groupby("date", as_index=False)["views"].sum()
        st.plotly_chart(px.line(daily, x="date", y="views", markers=True,
                                title="Video views by day"), use_container_width=True)
    if not s.empty and "sound" in s and "videos_using_sound" in s:
        top = s.sort_values("videos_using_sound", ascending=False).head(10)
        st.plotly_chart(px.bar(top, x="videos_using_sound", y="sound", orientation="h",
                               title="Most-used sounds in imported dataset"),
                        use_container_width=True)
    if v.empty and s.empty:
        st.info("Charts appear when you import real records.")

st.divider()
st.caption(
    "Data note: This version does not fetch TikTok data automatically. "
    "It analyzes CSV data supplied by you or an authorized data provider. "
    "Metrics and coverage depend on that source."
)
