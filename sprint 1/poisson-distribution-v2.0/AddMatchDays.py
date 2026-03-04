import pandas as pd
# Load your data
df = pd.read_csv("E0.csv")

# Convert date column to datetime
df["Date"] = pd.to_datetime(df["Date"], dayfirst=True)

# Sort by date (and time if you have it)
df = df.sort_values(by=["Date"]).reset_index(drop=True)

# Number of matches per matchday
MATCHES_PER_MATCHDAY = 10

# Create matchday column
df["matchday"] = (df.index // MATCHES_PER_MATCHDAY) + 1

# Save updated CSV
df.to_csv("premierLeagueResultsAndStats.csv", index=False)

# Load the updated CSV
df = pd.read_csv("premierLeagueResultsAndStats.csv")

df["Date"] = pd.to_datetime(df["Date"])
df = df.sort_values(by="Date").reset_index(drop=True)

MATCHES_PER_MATCHDAY = 10
df["matchday"] = (df.index // MATCHES_PER_MATCHDAY) + 1

# Reorder columns
cols = df.columns.tolist()

cols.insert(cols.index("Date"), cols.pop(cols.index("matchday")))

df = df[cols]

df.to_csv("premierLeagueResultsAndStats.csv", index=False)