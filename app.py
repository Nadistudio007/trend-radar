import streamlit as st
import pandas as pd
from datetime import date, timedelta
from pathlib import Path

st.set_page_config(page_title="TikTok Trend Radar", page_icon="📈", layout="wide")
st.title("🌍 TikTok Trend Radar")
st.caption("Free trend discovery + your own 7-day tracker")
st.info("This free version uses TikTok's public discovery pages and your saved observations. It does not invent live metrics or scrape TikTok automatically.")

with st.sidebar:
    st.header("Explore")
    st.link_button("Open TikTok Creative Center", "https://ads.tiktok.com/creative/creativeCenter/trends")
    st.link_button("Open TikTok Music", "https://www.tiktok.com/music")
    st.caption("In Creative Center, choose a supported region and Last 7 days where available.")

st.markdown("### How to find trends")
st.markdown("""1. Open Creative Center.
2. Select a country/region.
3. Browse **Hashtag** and **Video** discovery.
4. Choose **Last 7 days** if available.
5. Save useful items in the **Save a trend** tab.""")
st.warning("Sound limitation: the public Creative Center Trends page does not provide a dependable public sound-ranking API/feed. Use TikTok Music discovery to inspect sounds, then save the sound and link yourself.")
st.link_button("Browse TikTok Music", "https://www.tiktok.com/music")

root=Path(__file__).parent
data=root/"data"
data.mkdir(exist_ok=True)
file=data/"trend_log.csv"
cols=["captured_on","region","type","trend_name","creator_or_artist","views_or_uses","growth_note","url","notes"]
def load():
    if file.exists():
        try:
            df=pd.read_csv(file)
            for c in cols:
                if c not in df: df[c]=""
            return df[cols]
        except Exception:
            st.error("Could not read trend_log.csv. Download a backup before replacing it.")
    return pd.DataFrame(columns=cols)
log=load()
t1,t2=st.tabs(["➕ Save a trend","📚 My last 7 days"])
with t1:
    with st.form("save",clear_on_submit=True):
        d=st.date_input("Date checked",date.today())
        region=st.selectbox("Region",["Worldwide","United States","United Kingdom","Canada","Australia","Brazil","Mexico","Indonesia","Saudi Arabia","UAE","Egypt","Other"])
        kind=st.selectbox("Type",["Video","Sound","Hashtag"])
        name=st.text_input("Trend name")
        creator=st.text_input("Creator / artist (optional)")
        metric=st.text_input("Views / uses (only if source shows it)")
        growth=st.text_input("Growth note (optional)")
        url=st.text_input("Public URL")
        notes=st.text_area("Notes (optional)")
        if st.form_submit_button("Save trend",type="primary"):
            if not name.strip():
                st.error("Enter a trend name.")
            else:
                row=pd.DataFrame([[d.isoformat(),region,kind,name.strip(),creator,metric,growth,url,notes]],columns=cols)
                pd.concat([log,row],ignore_index=True).to_csv(file,index=False)
                st.success("Saved. Open the tracker tab to see it.")
with t2:
    if log.empty:
        st.info("No saved trends yet. Find something in Creative Center or TikTok Music, then save it.")
    else:
        df=log.copy()
        df["captured_on"]=pd.to_datetime(df["captured_on"],errors="coerce").dt.date
        today=date.today()
        df=df[(df["captured_on"]>=today-timedelta(days=6))&(df["captured_on"]<=today)]
        st.metric("Saved records in last 7 days",len(df))
        st.dataframe(df.sort_values("captured_on",ascending=False),use_container_width=True,hide_index=True,column_config={"url":st.column_config.LinkColumn("Open link")})
        st.download_button("Download 7-day CSV",df.to_csv(index=False).encode(), "trend_radar_last_7_days.csv","text/csv")
st.caption("Coverage and data shown on TikTok's public pages can vary by country and login. Free hosted app storage may reset; download your CSV for backup.")
