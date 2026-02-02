"""
Output schema for merged CSV: column order and name mappings.
"""

# Column order and names in the merged output
TEMPLATE_HEADERS = [
    "Day",
    "MonthName",
    "Year",
    "Quarter",
    "Date (For Trendline)",
    "Market",
    "Media Platform",
    "Brand",
    "Date",
    "Headline",
    "URL",
    "Hit Sentence",
    "Source",
    "Influencer",
    "Country",
    "Reach",
    "Engagement",
    "AVE",
    "Sentiment",
    "Input Name",
    "Keywords",
    "Media Type",
]

# Map source CSV column names -> output column names (only where they differ)
CSV_TO_TEMPLATE = {
    "Month": "MonthName",
    "brand": "Brand",
    "Earned/Owned": "Media Type",
}

# Columns to keep as numeric
NUMERIC_COLUMNS = {"Day", "Year", "Reach", "Engagement", "AVE"}
