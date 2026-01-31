import streamlit as st
from PIL import Image
import pandas as pd
import altair as alt

st.set_page_config(
    page_title = 'COVID-19 Outcomes By Vaccination Status',
    layout = 'wide'

)

st.title('COVID-19 Outcomes By Vaccination Status')
st.markdown('Information')

df = pd.read_csv("./data/COVID-19_Outcomes_by_Vaccination_Status_-_Historical.csv")
df = df.drop_duplicates()

st.markdown("""
<style>
   h1 {
      font-size: 16px;
      text-align: center;
      text-transform: uppercase;
   }
   
</style>
""", unsafe_allow_html=True)


df['Outcome'] = (
    df['Outcome']
    .str.lower()
    .str.extract('(cases|hospitalizations|deaths)', expand=False)
    .str.capitalize()
)

def normalize_age_group(val):
    if pd.isna(val):
        return None

    v = str(val).lower()

    if 'under' in v or '0-17' in v:
        return '0–17'
    if '18' in v and '49' in v:
        return '18–49'
    if '50' in v and '64' in v:
        return '50–64'
    if '65' in v or 'over' in v or '+' in v:
        return '65+'

    return None

df['Age Group'] = df['Age Group'].apply(normalize_age_group)

df = df[
    [
        'Outcome',
        'Age Group',
        'Population Unvaccinated',
        'Population Vaccinated',
        'Population Boosted',
        'Unvaccinated Rate',
        'Vaccinated Rate',
        'Boosted Rate',

    ]
]

final_df = (
    df
    .groupby(['Outcome', 'Age Group'], as_index=False)
    .agg({
        'Population Unvaccinated': 'sum',
        'Population Vaccinated': 'sum',
        'Population Boosted': 'sum',
        'Unvaccinated Rate': 'sum',
        'Vaccinated Rate': 'sum',
        'Boosted Rate': 'sum'
    })
)

final_df = final_df.rename(columns={
    'Population Unvaccinated': 'Unvaccinated',
    'Population Vaccinated': 'Vaccinated',
    'Population Boosted': 'Boosted'
})


st.dataframe(final_df)

chart_df = final_df.melt(
    id_vars=['Outcome'],
    value_vars=['Unvaccinated', 'Vaccinated', 'Boosted'],
    var_name='Vaccination Status',
    value_name='Population'
)

# build chart
chart = (
    alt.Chart(chart_df)
    .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
    .encode(
        x=alt.X(
            'Outcome:N',
            title='COVID-19 Outcome',
            axis=alt.Axis(labelAngle=0)
        ),
        y=alt.Y(
            'sum(Population):Q',
            title='Population',
            axis=alt.Axis(format=',')
        ),
        color=alt.Color(
            'Vaccination Status:N',
            scale=alt.Scale(
                domain=['Unvaccinated', 'Vaccinated', 'Boosted'],
                range=['#d62728', '#1f77b4', '#2ca02c']
            ),
            legend=alt.Legend(title='Vaccination Status')
        ),
        tooltip=[
            'Vaccination Status:N',
            alt.Tooltip('sum(Population):Q', format=',')
        ]
    )
    .properties(
        width='container',
        height=450,
        title='Population by COVID-19 Outcome and Vaccination Status'
    )
)

st.altair_chart(chart, use_container_width=True)

Image = Image.open('./data/covid-symptoms.png')
st.image(Image, width = 500)