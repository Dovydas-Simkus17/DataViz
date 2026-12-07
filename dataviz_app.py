import streamlit as st
import pandas as pd
from dataviz_charts import *
from pywaffle import Waffle
import matplotlib.pyplot as plt
import numpy as np
# use the full page width
st.set_page_config(layout="wide")

# Header / Intro
with open("dataviz_style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


# Imports
sweetsAndSips2 = pd.read_csv('./ShopWithoutCustomer.csv', encoding='utf-8-sig')
fraserburghWeather = pd.read_csv("./weather_data_1hr.csv", encoding='latin-1')
fraserburghWeather['Date'] = pd.to_datetime(fraserburghWeather.date)
fraserburghWeather["Time"] = pd.to_datetime(fraserburghWeather["time"].astype(str).str.zfill(4), format="%H%M").dt.strftime("%H:%M")

# Cleaning
categories = sweetsAndSips2[["Category", "Item","Gross Sales"]]
categoriesClean = categories[categories['Category'].notna()]
categoriesClean.reset_index()
categoriesClean['Gross Sales'] = categoriesClean['Gross Sales'].replace({'[\\£,]', '',"[\\Â]"},"", regex=True).astype(float)

bestDF = sweetsAndSips2[["Date","Time","Category","Item","Qty","Price Point Name","Modifiers Applied","Product Sales","Net Sales","Gross Sales","Count"]]

fraserburghWeather['Date'] =  fraserburghWeather["Date"].dt.strftime('%d/%m/%Y')
fraserburghWeather = fraserburghWeather.drop("date",axis =1)
column_to_move = fraserburghWeather.pop("Date")
fraserburghWeather.insert(0, "Date", column_to_move)
fraserburghWeather = fraserburghWeather.drop("time",axis =1)
column_to_move = fraserburghWeather.pop("Time")
fraserburghWeather.insert(0, "Time", column_to_move)
newWeather = fraserburghWeather[["Date","Time","tempC","weatherIconUrl","weatherDesc","precipMM"]]

bestDF["Time"] =  pd.to_datetime(bestDF.Time).dt.round("h").dt.strftime("%H:%M")

weatherShopData = bestDF.merge(newWeather, how='inner', left_on=['Date',"Time"], right_on=['Date',"Time"])

weatherShopData = weatherShopData[weatherShopData["Category"].notna()]
weatherShopData["Gross Sales"] = weatherShopData['Gross Sales'].replace('[\\£,]', '', regex=True).astype(float)
weatherShopData["Date"] = pd.to_datetime(weatherShopData["Date"], dayfirst=True)

items = sorted(weatherShopData["Item"].unique())
wd = newWeather.copy()
wd["Date"] = pd.to_datetime(wd["Date"], dayfirst=True)
wd["tempC"] = pd.to_numeric(wd["tempC"], errors="coerce")
wd["precipMM"] = pd.to_numeric(wd["precipMM"], errors="coerce")

weather_daily = wd.groupby("Date").agg(tempC=("tempC", "mean"),
                                       precipMM=("precipMM", "sum"))

daily_sales = weatherShopData.groupby("Date")["Gross Sales"].sum()
daily = (daily_sales.rename("sales").to_frame()
         .join(weather_daily, how="left"))
testing = pd.to_datetime(weatherShopData.Date).dt.strftime("%A")
weatherShopData.insert(1,"NameDay",testing)

# Make all the graphs

TotalTempItemFig = makeTimeSeries(weatherShopData,daily.reset_index(),items)

DayCountFig = makeHeatMap(weatherShopData,"Time", "Count")
DayCountFig.update_layout(title="Transactions Through The Day")
DaySaleFig = makeHeatMap(weatherShopData,"Time", "Gross Sales")
DaySaleFig.update_layout(title="Sales Through The Day")

survivor1 = 100 * 0.934
lost1 = 100 - survivor1
survivor2 = 100 * 0.713
lost2 = 100 - survivor2
survivor3 = 100 * 0.530
lost3 = 100 - survivor3
survivor4 = 100 * 0.440
lost4 = 100 - survivor4
survivor5 = 100 * 0.376
lost5 = 100 - survivor5
waffle1 = plt.figure(
    FigureClass=Waffle,
    rows=10, columns=10,
    values={"Survived": survivor2,"Sweets & Sips":1,  "Lost": lost2},
    colors=["#AA336A","#F2B701", "#7F8C8D"],
    title={"label": "Lifespan of Businesses in UK: Year 1", "loc": "left"},
    legend={"loc": "upper left", "bbox_to_anchor": (0, -0.05), "ncol": 3, "framealpha": 0},
    icons=["store","store","store-slash"],
)
waffle2 = plt.figure(
    FigureClass=Waffle,
    rows=10, columns=10,
    values={"Survived": survivor2,"Sweets & Sips":1,  "Lost": lost2},
    colors=["#AA336A","#F2B701", "#7F8C8D"],
    title={"label": "Lifespan of Businesses in UK: Year 2", "loc": "left"},
    legend={"loc": "upper left", "bbox_to_anchor": (0, -0.05), "ncol": 3, "framealpha": 0},
    icons=["store","store","store-slash"],
)
waffle3 = plt.figure(
    FigureClass=Waffle,
    rows=10, columns=10,
    values={"Survived": survivor3, "Lost": lost3},
    colors=["#AA336A", "#7F8C8D"],
    title={"label": "Lifespan of Businesses in UK: Year 3", "loc": "left"},
    legend={"loc": "upper left", "bbox_to_anchor": (0, -0.05), "ncol": 3, "framealpha": 0},
    icons=["store","store-slash"],
)
waffle4 = plt.figure(
    FigureClass=Waffle,
    rows=10, columns=10,
    values={"Survived": survivor4, "Lost": lost5},
    colors=["#AA336A", "#7F8C8D"],
    title={"label": "Lifespan of Businesses in UK: Year 4", "loc": "left"},
    legend={"loc": "upper left", "bbox_to_anchor": (0, -0.05), "ncol": 3, "framealpha": 0},
    icons=["store","store-slash"],
)
waffle5 = plt.figure(
    FigureClass=Waffle,
    rows=10, columns=10,
    values={"Survived": survivor5, "Lost": lost5},
    colors=["#AA336A", "#7F8C8D"],
    title={"label": "Lifespan of Businesses in UK: Year 5", "loc": "left"},
    legend={"loc": "upper left", "bbox_to_anchor": (0, -0.05), "ncol": 3, "framealpha": 0},
    icons=["store","store-slash"],
)

figBurst = px.sunburst(weatherShopData, path=[px.Constant("all"),"NameDay", 'Category', 'Item'], values='Count', maxdepth=3)

figBurst.update_traces(sort=False,rotation=0,uirevision="clockwise")
figBurst.update_layout(title="Most Popular Items Per Day")
bestDF["Date"] = pd.to_datetime(bestDF["Date"], dayfirst=True)
bestDF["Gross Sales"] = bestDF['Gross Sales'].replace('[\\£,]', '', regex=True).astype(float)


weatherShopData["weatherGroup"] = weatherShopData["weatherDesc"].apply(group_weather)

football = pd.read_csv("./SC0.csv")
football["Date"] = pd.to_datetime(football["Date"], dayfirst=True)
football["Time"] = pd.to_datetime(football.Time).dt.round("h").dt.strftime("%H:%M")

smallFootball = football[["Date","Time","HomeTeam","AwayTeam","FTHG","FTAG","FTR"]]# All Takings
bestDF["Date"] = pd.to_datetime(bestDF["Date"])
daily = bestDF.groupby("Date")["Gross Sales"].sum().rename("takings").reset_index()

# Aberdeen Game Results
football["Date"] = pd.to_datetime(football["Date"], dayfirst=True)
ab = football[(football["HomeTeam"] == "Aberdeen") | (football["AwayTeam"] == "Aberdeen")].copy()
ab["Venue"] = np.where(ab["HomeTeam"] == "Aberdeen", "Home", "Away")
ab["Result"] = np.select(
    [ab["FTR"] == "D",
     (ab["FTR"] == "H") == (ab["Venue"] == "Home")],
    ["Draw", "Win"], default="Loss")

daily = daily.merge(ab[["Date", "Venue", "Result"]], on="Date", how="left")
daily["Aberdeen played"] = np.where(daily["Venue"].notna(), "Match day", "No match")
daily["Weekday"] = daily["Date"].dt.day_name()

# Figure
sat = daily[daily["Weekday"] == "Saturday"]
summary = sat.groupby("Aberdeen played")["takings"].agg(["mean", "count"]).reset_index()
figFootball = px.bar(summary, x="Aberdeen played", y="mean", text="count",
             color="Aberdeen played",
             color_discrete_map={"Match day": "#FF93CF", "No match": "#CC8084"},
             labels={"mean": "Average takings (£)", "Aberdeen played": ""},
             title="Average Saturday takings: Aberdeen match days vs other Saturdays")
figFootball.update_traces(texttemplate="%{text} days", textposition="outside")


# One row per day: total sales, plus that day's weather
daily = (weatherShopData.groupby(weatherShopData["Date"].dt.date)
         .agg(sales=("Gross Sales", "sum"),
              weather=("weatherGroup", "first"),
              icon=("weatherIconUrl", "first"))
         .reset_index())

# One row per weather type
by_weather = (daily.groupby("weather")
              .agg(avg_sales=("sales", "mean"),
                   days=("sales", "size"),
                   icon=("icon", "first"))
              .reset_index()
              .sort_values("avg_sales", ascending=False))

overall = daily["sales"].mean()

findNATime = bestDF
findNATime["Date"] = pd.to_datetime(findNATime["Date"], dayfirst=True)
na_monthly = (findNATime
              .assign(missing=findNATime["Category"].isna())
              .resample("MS", on="Date")["missing"]
              .agg(["sum", "mean"]))          # count and share of rows missing

na_monthly["pct"] = na_monthly["mean"] * 100

figMissing = go.Figure(go.Bar(x=na_monthly.index, y=na_monthly["pct"],
                       customdata=na_monthly["sum"],
                       hovertemplate="%{x|%b %Y}<br>%{y:.1f}% missing (%{customdata} rows)<extra></extra>"))
figMissing.update_layout(title="Missing Category values by month",
                  xaxis_title="Month", yaxis_title="% of rows missing", height=400)
figMissing.update_traces(marker_color="#FF93CF")

# 1. ONS index (monthly rows only)
col = "IoS: 56: Food and beverage service activities: Index-1dp"
ios = pd.read_csv("./ios1.csv", encoding="utf-8-sig", usecols=["Title", col])
ios = ios[ios["Title"].str.match(r"^\d{4} [A-Z]{3}$")].copy()
ios["Month"] = pd.to_datetime(ios["Title"], format="%Y %b")
ons = ios.set_index("Month")[col].astype(float).rename("ONS index")


# Monthly Gross Sales

shop = (bestDF.resample("MS", on="Date")["Gross Sales"].sum().rename("Shop sales"))


# 3. Same months only, then rebase both to 100
both = pd.concat([shop, ons], axis=1, join="inner")
both = both.iloc[1:-1]                      # drop partial first/last months
rebased = both / both.mean() * 100

figIOS = px.line(rebased, labels={"value": "Index (first month = 100)", "Month": ""},
              title="Shop sales vs UK food & beverage services index",
              range_y=[((3*rebased["Shop sales"].min() - 120) / 2), 120])

 # Total Sales and Count
categorySummed = (bestDF.groupby(bestDF["Category"])
         .agg(sales=("Gross Sales", "sum"),
              category=("Category", "first"))
         .reset_index()
         .sort_values("sales", ascending=False))

figCategorySale = px.bar(categorySummed[categorySummed["category"] != "add"], x="category",y="sales")
figCategorySale.update_layout(title="Highest Grossing")
figCategorySale.update_traces(marker_color="#FF93CF")
categorySummed = (bestDF.groupby(bestDF["Category"])
         .agg(count=("Count", "sum"),
              category=("Category", "first"))
         .reset_index()
         .sort_values("count", ascending=False))

figCategoryCount = px.bar(categorySummed[categorySummed["category"] != "add"], x="category",y="count")
figCategoryCount.update_layout(title="Most Sold")
figCategoryCount.update_traces(marker_color="#FF93CF")

# Give all charts the same height so the grid lines up
for f in (TotalTempItemFig,DayCountFig,DaySaleFig,figBurst,figMissing,figIOS,figFootball,figCategoryCount,figCategorySale):
    f.update_layout(height=500, margin=dict(l=10, r=10, t=40, b=10))
    # f.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")

# MAIN SITE
with st.container(key="parchment"):
    st.html("<div class='container'>"
            "<h1 class='inkTitle'>What's more Sweet than Data? <br>A Sweets & Sips Analysis</h1>"
            "</div>")
    # Waffle Charts
    topWaffle = st.columns(5)
    topWaffle[0].pyplot(waffle1)
    topWaffle[1].pyplot(waffle2)
    topWaffle[2].pyplot(waffle3)
    topWaffle[3].pyplot(waffle4)
    topWaffle[4].pyplot(waffle5)
    waffleDesc = st.columns(1)
    with waffleDesc[0]:
        st.subheader("Figure comes from ONS: business demography UK 2025 ")
        st.write("The first 2 years decide whether a business is more than just the initial funding and investment. "
                 "Sweets & Sips represent the 73% that survive those years, perhaps we can get some insights into what more we can improve on by getting into the sales of the past year.")

    # Heatmap of Week
    heatMapColumn = st.columns(2)

    heatMapColumn[0].plotly_chart(DaySaleFig, key="chart8")
    heatMapColumn[1].plotly_chart(DayCountFig, key="chart7")
    heatMapColumnDesc = st.columns(1)
    with heatMapColumnDesc[0]:
        st.write("Starting with the working week. We can see that nearer the end of the week, when people are getting ready for the weekend or planned to have an afternoon tea,"
                 "we get the not only the most amount of sales but also transactions as people are buying sweet treats to come back home to or enjoying an afternoon tea with friends and family."
                 "This also shows how even if we are having a busy day in the middle of the week, we don't get as much sales from it, due to the items being much more cheaper than an afternoon teas where customers tend to come early and leave near the end of the day.")

    # SunBurst for category
    sunBurstColumn = st.columns(2)
    sunBurstColumn[0].plotly_chart(figBurst, key="chartBurst")

    with sunBurstColumn[1]:
        st.write("Here you can view what items were the most bought for each day")

    # Very Interactive Graph
    TotalTempItemColumn = st.columns(1)
    TotalTempItemColumn[0].plotly_chart(TotalTempItemFig, key="chart6")
    TotalTempItemColumnDesc = st.columns(1)
    with TotalTempItemColumnDesc[0]:
        st.write("This can be used to evaluate what items get sold on high grossing days and if hot or rainy days could be correlated to it.")

    HighestGrossingCategoriesColumn = st.columns(3)
    HighestGrossingCategoriesColumn[0].plotly_chart(figCategoryCount)
    with HighestGrossingCategoriesColumn[1]:
        st.write("""Overall each category is pulling their weight quite evenly, with Sweets being sold alot, but still gets beaten by the menu items in sales. 
                 Kids menu is very low due to most time the business still sells regular food items to kids and they often buy sweets, with the kids menu only containing 
                 kid portions of the foods we have. We can also see that afternoon teas are quite worthwhile to work on with them having the biggest difference in amount sold and 
                 grossing sales.""")
    HighestGrossingCategoriesColumn[2].plotly_chart(figCategorySale)
    # Weather stats
    with st.container(key="weather-section"):
        st.subheader("How weather affects sales")
        cols = st.columns(len(by_weather))
        for col, row in zip(cols, by_weather.itertuples()):
            with col:
                st.image(row.icon, width=64)
                st.metric(
                    label=row.weather,
                    value=f"£{row.avg_sales:,.0f}",
                    delta=f"{row.avg_sales / overall - 1:+.0%} vs average",
                )
                st.caption(f"based on {row.days} days")

    # Missing Categories
    missingDataColumn = st.columns(2)
    missingDataColumn[1].plotly_chart(figMissing, key="chartMissing")
    with missingDataColumn[0]:
        st.write("What we are seeing here is how many transactions contained items that where not categorized in the system, like coffee or sweets."
                 " This is mostly from the item Custom Amount, which was used by the front of till workers to speed up the process of getting the totals of the customer order since they would count the amount and just put the amount in the machine.")
        st.write("The problem has been addressed by the business after this period.")

    # Football Bar chart
    footballColumn = st.columns(2)
    footballColumn[0].plotly_chart(figFootball, key="chartFootball")
    with footballColumn[1]:
        st.write("For the past year, there was only one day that a Aberdeen match took place while we were open. It was a Saturday and was below average day for earnings due to people going to support Aberdeen.")

    # IOS Trend
    TrendIOSColumn = st.columns(1)
    TrendIOSColumn[0].plotly_chart(figIOS, key="chartIos")
    TrendIOSColumnDesc = st.columns(1)
    with TrendIOSColumnDesc[0]:
        st.write("Overall compared the average index for the sector, the business is doing quite well on average.")
