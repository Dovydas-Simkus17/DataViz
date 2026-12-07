import plotly.express as px
#%%
from plotly.subplots import make_subplots
import plotly.graph_objects as go
def makeTreemap(df):

    fig = px.treemap(df, path=[px.Constant("all"), 'Category', 'Item'], values='Gross Sales')

    fig.update_layout(margin = dict(t=50, l=25, r=25, b=25))
    return fig

def makeTimeSeries(weatherDf,dailyDf,chosenItems):

    fig = make_subplots(
        rows=3, cols=1, shared_xaxes=True, vertical_spacing=0.07,
        row_heights=[0.4, 0.3, 0.3],
        subplot_titles=("Total Gross Sales", "Weather", "Gross Sales by item"),
    )
    # Panel 1: overall daily profit (trace 0)
    fig.add_trace(go.Scatter(x=dailyDf["Date"], y=dailyDf["sales"], mode="lines",
                             name="Daily Gross Sales"), row=1, col=1)

    # Panel 2: weather, one visible at a time (traces 1 and 2)
    fig.add_trace(go.Scatter(x=dailyDf["Date"], y=dailyDf["tempC"],
                             name="Temperature (°C)"), row=2, col=1)
    fig.add_trace(go.Bar(x=dailyDf["Date"], y=dailyDf["precipMM"],
                         name="Precipitation (mm)", visible=False), row=2, col=1)

    # Panel 3: one bar trace per item (traces 3...)
    for k, item in enumerate(chosenItems):
        s = weatherDf[weatherDf["Item"] == item].groupby("Date")["Gross Sales"].sum()
        fig.add_trace(go.Bar(x=s.index, y=s.values, name=item, visible=(k == 0)),
                      row=3, col=1)

    item_idx = list(range(3, 3 + len(chosenItems)))

    fig.update_layout(
        height=850, hovermode="x unified", showlegend=False, title="Weather and Sales Relation",
        updatemenus=[
            dict(  # weather picker
                type="dropdown", x=0.6, y=1.12, xanchor="left", showactive=True,
                buttons=[
                    dict(label="Temperature",   method="restyle",
                         args=[{"visible": [True, False]}, [1, 2]]),
                    dict(label="Precipitation", method="restyle",
                         args=[{"visible": [False, True]}, [1, 2]]),
                ]),
            dict(  # item picker
                type="dropdown", x=0.7, y=1.12, xanchor="left", showactive=True,
                buttons=[dict(label=item, method="restyle",
                              args=[{"visible": [i == k for i in range(len(chosenItems))]},
                                    item_idx])
                         for k, item in enumerate(chosenItems)]),
        ],
    )
    fig.update_yaxes(title_text="Gross Sales (£)", row=1, col=1)
    fig.update_yaxes(title_text="Weather",    row=2, col=1)
    fig.update_yaxes(title_text="Gross Sales (£)", row=3, col=1)
    fig.update_xaxes(rangeslider_visible=True, row=3, col=1)   # drag to pick date range

    return fig

def makeHeatMap(df,column,value):
    pivot = df.pivot_table(index="NameDay", columns=column, values=value, aggfunc="sum",
                                            observed=True)
    day_order = ["Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]

    pivot = pivot.reindex([d for d in day_order if d in pivot.index])
    fig = px.imshow(pivot, aspect="auto", color_continuous_scale="RdPu", text_auto=".0f")
    fig.update_xaxes(side="top")
    return fig

def group_weather(desc):
    d = str(desc).lower()
    if any(w in d for w in ("snow", "sleet", "ice","blizzard")):    return "Snow"
    if any(w in d for w in ("rain", "drizzle", "shower")): return "Rain"
    if any(w in d for w in ("fog", "mist")):             return "Fog"
    if any(w in d for w in ("sunny", "clear")):          return "Sunny"
    if any(w in d for w in ("cloud", "overcast")):       return "Cloudy"
    return "Other"