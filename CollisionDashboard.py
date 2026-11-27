import streamlit as st
import pandas as pd
import numpy as np
import pydeck as pdk
import plotly.express as px

st.title("Motor Vehicle Collisions in NYC")
st.markdown("This is a Streamlit Dashboard that can be used "
            "to analyze motor vehicle collisions")
st.info("NYC Collision datasets between 2013 and 2020 are used to analyze for this app")


@st.cache_data
def load_data(nrows):
    data = pd.read_csv("MotorVehicleCollisionsCrashes.csv", nrows=nrows)
    data['date/time'] = pd.to_datetime(data['CRASH_DATE'] + ' ' + data['CRASH_TIME'])
    data.drop(columns=['CRASH_DATE', 'CRASH_TIME'], inplace=True)
    data.dropna(subset=['LATITUDE', 'LONGITUDE'], inplace=True)
    data.rename(lambda x: str(x).lower(), axis='columns', inplace=True)
    return data


data = load_data(100000)
original_data = data

st.header("Where are the most people injured in NYC")
injured_people = st.slider("Number of persons injured in Vehicle Collisions", 0, 19)
st.map(data.query("injured_persons >= @injured_people")[["latitude", "longitude"]].dropna(how="any"))

st.header("How many collisions occurred in a given time of day?")
hour = st.slider("Hour to look at", 0, 23)
data = data[data['date/time'].dt.hour == hour]

st.markdown("Vehicle collisions between %i:00 and %i:00" % (hour, (hour + 1) % 24))
midpoint = (np.average(data['latitude']), np.average(data['longitude']))
st.pydeck_chart(pdk.Deck(
    map_style=None,
    initial_view_state={
        "latitude": midpoint[0],
        "longitude": midpoint[1],
        "zoom": 11,
        "pitch": 50,
    },
    layers=[
        pdk.Layer(
            "HexagonLayer",
            data=data[['date/time', 'latitude', 'longitude']],
            get_position=['longitude', 'latitude'],
            radius=100,
            extruded=True,
            pickable=True,
            elevation_scale=4,
            elevation_range=[0, 1000],
        ),
    ]
))

st.subheader("Breakdown by minute between %i:00 and %i:00" % (hour, (hour + 1) % 24))
filtered = data[
    (data['date/time'].dt.hour >= hour) & (data['date/time'].dt.hour < (hour + 1))
]
hist = np.histogram(filtered['date/time'].dt.minute, bins=60, range=(0, 60))[0]
chart_data = pd.DataFrame({'minute': range(60), 'crashes': hist})
fig = px.bar(chart_data, x='minute', y='crashes', hover_data=['minute', 'crashes'], height=400)
st.plotly_chart(fig, use_container_width=True)

st.header("Top 5 streets by affected type")
select = st.selectbox('Affected type of people', ['Pedestrians', 'Cyclists', 'Motorists'])

col_map = {
    'Pedestrians': 'injured_pedestrians',
    'Cyclists': 'injured_cyclists',
    'Motorists': 'injured_motorists',
}
col = col_map[select]
st.write(
    original_data.query(f"{col} >= 1")[["on_street_name", col]]
    .sort_values(by=[col], ascending=False)
    .dropna(how='any')[:5]
)

if st.checkbox("Show Raw Data", False):
    st.subheader('Raw Data')
    st.write(data)
