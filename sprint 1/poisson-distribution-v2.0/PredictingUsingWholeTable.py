#Import Stuff I need
import pandas as pd
import math

#Import CSV File
matches = pd.read_csv("premierLeagueResultsAndStats.csv")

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
    "Prediction Probability", 
    "Actual Result",
    "Prediction Result"])

# Process each match
def processMatch(row, table):
    if row["FTR"] == "H" or row["FTR"] == "A" or row["FTR"] == "D":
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
    if row["FTR"] == "H" or row["FTR"] == "A" or row["FTR"] == "D":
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
    if row["FTR"] == "H" or row["FTR"] == "A" or row["FTR"] == "D":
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

def predictMatch(row, homeLeagueTable, awayLeagueTable, nextMD, actualResult):
    homeTeam = row["HomeTeam"]
    awayTeam = row["AwayTeam"]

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

    print(f"\nPredicting match: {homeTeam} vs {awayTeam}")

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
            "homeAttack": (t["Home Goals For"] / t["Home Matches Played"]) / avgHomeGoalsScored,
            "awayAttack": (t["Away Goals For"] / t["Away Matches Played"]) / avgAwayGoalsScored,
            "homeDefence": (t["Home Goals Against"] / t["Home Matches Played"]) / avgHomeGoalsConceded,
            "awayDefence": (t["Away Goals Against"] / t["Away Matches Played"]) / avgAwayGoalsConceded,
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

    print(f"Predicted probability:")

    if homeWinProb < 40 and awayWinProb < 40 or drawProb > homeWinProb and drawProb > awayWinProb:
        print(f"Predicted Outcome: draw.")
        print(f"Probability: {drawProb:.2f}%")
        
        matchday = nextMD
        home=homeTeam
        away=awayTeam
        prediction = "Draw"
        predictionProb = drawProb
        if actualResult == 'D':
            predictionResult = 1
        else:
            predictionResult = 0

        predictions.loc[len(predictions)] = [matchday, home, away, prediction, predictionProb, actualResult, predictionResult]
        predictions.to_csv("wholeLeaguePredictions.csv", index=False)

    
    elif homeWinProb > drawProb and homeWinProb > awayWinProb:
        print(f"Predicted outcome: {homeTeam} win")
        print(f"Probability: {homeWinProb:.2f}%")

        matchday = nextMD
        home=homeTeam
        away=awayTeam
        prediction = "Home Win"
        predictionProb = homeWinProb
        if actualResult == 'H':
            predictionResult = 1
        else:            
            predictionResult = 0
        predictions.loc[len(predictions)] = [matchday, home, away, prediction, predictionProb, actualResult, predictionResult]
        predictions.to_csv("wholeLeaguePredictions.csv", index=False)

    elif awayWinProb > drawProb and awayWinProb > homeWinProb:
        print(f"Predicted outcome: {awayTeam} win")
        print(f"Probability: {awayWinProb:.2f}%")

        matchday = nextMD
        home=homeTeam
        away=awayTeam
        prediction = "Away Win"
        predictionProb = awayWinProb
        if actualResult == 'A':
            predictionResult = 1
        else:
            predictionResult = 0
        predictions.loc[len(predictions)] = [matchday, home, away, prediction, predictionProb, actualResult, predictionResult]
        predictions.to_csv("wholeLeaguePredictions.csv", index=False)
    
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

    leagueSorted.to_csv("LeagueTable.csv", index=False)
    homeLeagueSorted.to_csv("HomeLeagueTable.csv", index=False)
    awayLeagueSorted.to_csv("AwayLeagueTable.csv", index=False)

    if matchday >= 6:

        homeLeagueTable = pd.read_csv("HomeLeagueTable.csv")
        awayLeagueTable = pd.read_csv("AwayLeagueTable.csv")
        nextMD = matchday + 1

        if nextMD in matches["matchday"].unique():
            print(f"\n--- Predicting Matchday {nextMD} ---")
            nextMDMatches = matches[matches["matchday"] == nextMD]

            for _, row in nextMDMatches.iterrows():
                predictMatch(row, homeLeagueTable, awayLeagueTable, nextMD, row['FTR'])
                    