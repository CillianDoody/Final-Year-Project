#Import Stuff I need
import pandas as pd
import math

#Import CSV File
matches = pd.read_csv("C:\\Users\\cilli\\Desktop\\final-year-project\\sprint 1\\poisson-distribution-v3.0\\premierLeagueResultsAndStats.csv")

teams = pd.unique(matches[["HomeTeam", "AwayTeam"]].values.ravel())

league = pd.DataFrame(index=teams, data={
    "Team": teams,
    "Matches Played": 0,
    "Wins": 0,
    "Draw": 0,
    "Losses": 0,
    "Goals For": 0,
    "Goals Against": 0,
    "Goal Difference": 0,
    "Points": 0
})

homeLeague = pd.DataFrame(index=teams, data={
    "Team": teams,
    "Home Matches Played": 0,
    "Home Wins": 0,
    "Home Draw": 0,
    "Home Losses": 0,
    "Home Goals For": 0,
    "Home Goals Against": 0,
    "Home Goal Difference": 0,
    "Home Points": 0,
    "Points": 0
})

awayLeague = pd.DataFrame(index=teams, data={
    "Team": teams,
    "Away Matches Played": 0,
    "Away Wins": 0,
    "Away Draw": 0,
    "Away Losses": 0,
    "Away Goals For": 0,
    "Away Goals Against": 0,
    "Away Goal Difference": 0,
    "Away Points": 0,
    "Points": 0
})

predictions = pd.DataFrame(columns=[
    "Matchday", 
    "Home Team", 
    "Away Team", 
    "Prediction", 
    "Draw Probability",
    "Home Win Probability",
    "Away Win Probability", 
    "Actual Result",
    "Prediction Result"])

# Process each match
def processMatch(row, table):
    home = row["HomeTeam"]
    away = row["AwayTeam"]
    hg = row["FTHG"]
    ag = row["FTAG"]

    # Matches played
    table.loc[home, "Matches Played"] += 1
    table.loc[away, "Matches Played"] += 1

    # Goals
    table.loc[home, "Goals For"] += hg
    table.loc[home, "Goals Against"] += ag
    table.loc[away, "Goals For"] += ag
    table.loc[away, "Goals Against"] += hg

    # Result
    if hg > ag:
        table.loc[home, "Wins"] += 1
        table.loc[away, "Losses"] += 1
        table.loc[home, "Points"] += 3
    elif hg < ag:
        table.loc[away, "Wins"] += 1
        table.loc[home, "Losses"] += 1
        table.loc[away, "Points"] += 3
    else:
        table.loc[home, "Draw"] += 1
        table.loc[away, "Draw"] += 1
        table.loc[home, "Points"] += 1
        table.loc[away, "Points"] += 1

    # Goal difference
    table["Goal Difference"] = table["Goals For"] - table["Goals Against"]

# Process each home match
def processHomeMatch(row, table):
    home = row["HomeTeam"]
    hg = row["FTHG"]
    ag = row["FTAG"]

    # Matches played
    table.loc[home, "Home Matches Played"] += 1

    # Goals
    table.loc[home, "Home Goals For"] += hg
    table.loc[home, "Home Goals Against"] += ag

    # Result
    if hg > ag:
        table.loc[home, "Home Wins"] += 1
        table.loc[home, "Home Points"] += 3
    elif hg < ag:
        table.loc[home, "Home Losses"] += 1
    else:
        table.loc[home, "Home Draw"] += 1
        table.loc[home, "Home Points"] += 1

    # Goal difference
    table["Home Goal Difference"] = table["Home Goals For"] - table["Home Goals Against"]

# Process each away match
def processAwayMatch(row, table):
    away = row["AwayTeam"]
    hg = row["FTHG"]
    ag = row["FTAG"]

    # Matches played
    table.loc[away, "Away Matches Played"] += 1

    # Goals
    table.loc[away, "Away Goals For"] += ag
    table.loc[away, "Away Goals Against"] += hg

    # Result
    if hg < ag:
        table.loc[away, "Away Wins"] += 1
        table.loc[away, "Away Points"] += 3
    elif hg > ag:
        table.loc[away, "Away Losses"] += 1
    else:
        table.loc[away, "Away Draw"] += 1
        table.loc[away, "Away Points"] += 1

    # Goal difference
    table["Away Goal Difference"] = table["Away Goals For"] - table["Away Goals Against"]

def predictMatch(row, homeLeagueTable, awayLeagueTable, nextMD):
    homeTeam = row["HomeTeam"]
    awayTeam = row["AwayTeam"]
    homeGoals = row["FTHG"]
    awayGoals = row["FTAG"]

    teams = {}

    for _, row in homeLeagueTable.iterrows():
        teams[row["Team"]] = {
        "Home Matches Played": row["Home Matches Played"],
        "Home Goals For": row["Home Goals For"],
        "Home Goals Against": row["Home Goals Against"],
    }
    for _, row in awayLeagueTable.iterrows():
        teams[row["Team"]].update({
        "Away Matches Played": row["Away Matches Played"],
        "Away Goals For": row["Away Goals For"],
        "Away Goals Against": row["Away Goals Against"],
    })

    #League totals
    totalHomeGoalsFor = homeLeagueTable["Home Goals For"].sum()
    totalHomeGoalsAgainst = homeLeagueTable["Home Goals Against"].sum()
    totalHomeGames = homeLeagueTable["Home Matches Played"].sum()

    totalAwayGoalsFor = awayLeagueTable["Away Goals For"].sum()
    totalAwayGoalsAgainst = awayLeagueTable["Away Goals Against"].sum()
    totalAwayGames = awayLeagueTable["Away Matches Played"].sum()

    # League averages
    avgHomeGoalsScored = totalHomeGoalsFor / totalHomeGames
    avgHomeGoalsConceded = totalHomeGoalsAgainst / totalHomeGames
    avgAwayGoalsScored = totalAwayGoalsFor / totalAwayGames
    avgAwayGoalsConceded = totalAwayGoalsAgainst / totalAwayGames

    # Average total goals per game (home + away)
    avgTotalGoalsPerGame = (
        (totalHomeGoalsFor + totalAwayGoalsFor)
        / (totalHomeGames + totalAwayGames)
    )

    # Calculate strengths
    strengths = {}
       
    for name, t in teams.items():
        strengths[name] = {
            "homeAttack": max((t["Home Goals For"] / t["Home Matches Played"]), 0.1) / avgHomeGoalsScored,
            "awayAttack": max((t["Away Goals For"] / t["Away Matches Played"]), 0.1) / avgAwayGoalsScored,
            "homeDefence": max((t["Home Goals Against"] / t["Home Matches Played"]), 0.1) / avgHomeGoalsConceded,
            "awayDefence": max((t["Away Goals Against"] / t["Away Matches Played"]), 0.1) / avgAwayGoalsConceded,
        }
    # xG calculations
    homeXG = (
        strengths[homeTeam]["homeAttack"] * strengths[awayTeam]["awayDefence"] * avgTotalGoalsPerGame
    )

    awayXG = (
        strengths[awayTeam]["awayAttack"] * strengths[homeTeam]["homeDefence"] * avgTotalGoalsPerGame
    )

    # Poisson distribution for probabilities
    def poisson(k, lambda_):
        return (lambda_**k * math.exp(-lambda_)) / math.factorial(k)

    def matchOutcomeProbabilities(homeXG, awayXG, maxGoals=99):
        probabilities = {}
        for homeGoals in range(maxGoals + 1):
            for awayGoals in range(maxGoals + 1):
                prob = poisson(homeGoals, homeXG) * poisson(awayGoals, awayXG)
                probabilities[(homeGoals, awayGoals)] = prob
        return probabilities

    probabilities = matchOutcomeProbabilities(homeXG, awayXG)

    homeWinProb = sum(prob for (hg, ag), prob in probabilities.items() if hg > ag)*100
    drawProb = sum(prob for (hg, ag), prob in probabilities.items() if hg == ag)*100
    awayWinProb = sum(prob for (hg, ag), prob in probabilities.items() if hg < ag)*100

    if homeWinProb >= 46.03572:
        prediction = "Home Win"
    elif awayWinProb >= 46.63287:
        prediction = "Away Win"
    else:
        prediction = "Draw"

    # Determine actual outcome
    if homeGoals > awayGoals:
        actualResult = "Home Win"
    elif homeGoals < awayGoals:
        actualResult = "Away Win"
    else:
        actualResult = "Draw"

    # Prediction correctness
    predictionResult = 1 if prediction == actualResult else 0

    # Add to predictions DataFrame
    predictions.loc[len(predictions)] = [
        nextMD, homeTeam, awayTeam, prediction, drawProb, homeWinProb, awayWinProb, actualResult, predictionResult
    ]

    # Save CSV
    predictions.to_csv("C:\\Users\\cilli\\Desktop\\final-year-project\\sprint 1\\poisson-distribution-v3.0\\wholeLeaguePredictions.csv", index=False)

#Loop that makes league table home table and away table
for matchday in sorted(matches["matchday"].unique()):

    mdMatches = matches[matches["matchday"] == matchday]

    for _, row in mdMatches.iterrows():
        processMatch(row, league)
        processHomeMatch(row, homeLeague)
        processAwayMatch(row, awayLeague)

    # Sort league table after each matchday
    leagueSorted = league.sort_values(
        by=["Points", "Goal Difference", "Goals For"],
        ascending=False
    ).reset_index()

    homeLeagueSorted = homeLeague.sort_values(
        by=["Points", "Home Goal Difference", "Home Goals For"],
        ascending=False
    ).reset_index()

    awayLeagueSorted = awayLeague.sort_values(
        by=["Points", "Away Goal Difference", "Away Goals For"],
        ascending=False
    ).reset_index()

    leagueSorted["Pos"] = leagueSorted.index + 1
    homeLeagueSorted["Pos"] = homeLeagueSorted.index + 1
    awayLeagueSorted["Pos"] = awayLeagueSorted.index + 1

    leagueSorted = leagueSorted[["Pos", "Team", "Matches Played", "Wins", "Draw", "Losses", "Goals For", "Goals Against", "Goal Difference", "Points"]]
    homeLeagueSorted = homeLeagueSorted[["Pos", "Team", "Home Matches Played", "Home Wins", "Home Draw", "Home Losses", "Home Goals For", "Home Goals Against", "Home Goal Difference", "Home Points"]]
    awayLeagueSorted = awayLeagueSorted[["Pos", "Team", "Away Matches Played", "Away Wins", "Away Draw", "Away Losses", "Away Goals For", "Away Goals Against", "Away Goal Difference", "Away Points"]]

    leagueSorted.to_csv("C:\\Users\\cilli\\Desktop\\final-year-project\\sprint 1\\poisson-distribution-v3.0\\LeagueTable.csv", index=False)
    homeLeagueSorted.to_csv("C:\\Users\\cilli\\Desktop\\final-year-project\\sprint 1\\poisson-distribution-v3.0\\HomeLeagueTable.csv", index=False)
    awayLeagueSorted.to_csv("C:\\Users\\cilli\\Desktop\\final-year-project\\sprint 1\\poisson-distribution-v3.0\\AwayLeagueTable.csv", index=False)

    if matchday >= 6:

        homeLeagueTable = pd.read_csv("C:\\Users\\cilli\\Desktop\\final-year-project\\sprint 1\\poisson-distribution-v3.0\\HomeLeagueTable.csv")
        awayLeagueTable = pd.read_csv("C:\\Users\\cilli\\Desktop\\final-year-project\\sprint 1\\poisson-distribution-v3.0\\AwayLeagueTable.csv")
        nextMD = matchday + 1

        if nextMD in matches["matchday"].unique():
            nextMDMatches = matches[matches["matchday"] == nextMD]

            for _, row in nextMDMatches.iterrows():
                predictMatch(row, homeLeagueTable, awayLeagueTable, nextMD)
                    