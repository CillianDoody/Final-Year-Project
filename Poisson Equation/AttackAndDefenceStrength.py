import csv
import math

CSV_FILE = "teams.csv"

teams = {}

# Read CSV
with open(CSV_FILE, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        teams[row["Team"]] = row

# Convert numeric fields
numericFields = [
    "Home Matches Played", "Home Goals For", "Home Goals Against",
    "Away Matches Played", "Away Goals For", "Away Goals Against"
]

for team in teams.values():
    for field in numericFields:
        team[field] = float(team[field])

# League totals
totalHomeGoalsFor = sum(t["Home Goals For"] for t in teams.values())
totalHomeGoalsAgainst = sum(t["Home Goals Against"] for t in teams.values())
totalHomeGames = sum(t["Home Matches Played"] for t in teams.values())

totalAwayGoalsFor = sum(t["Away Goals For"] for t in teams.values())
totalAwayGoalsAgainst = sum(t["Away Goals Against"] for t in teams.values())
totalAwayGames = sum(t["Away Matches Played"] for t in teams.values())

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

# --- User input ---
print("\nAvailable teams:")
for team in strengths:
    print(f"- {team}")
i=0
while i<1:
    homeTeam = input("\nEnter home team: ").strip()
    if homeTeam in strengths:
        i=1
    else:
        print("Team not found. Please enter a valid team name.")
i=0
while i<1:
    awayTeam = input("Enter away team: ").strip()
    if awayTeam == homeTeam:
        print("Away team must be different from home team. Please enter a valid team name.")
    elif awayTeam in strengths:
        i=1
    else:
        print("Team not found. Please enter a valid team name.")

if homeTeam not in strengths or awayTeam not in strengths:
    raise ValueError("One or both teams not found in dataset.")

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

# Expected Goals
print("\nEXPECTED GOALS (xG)")
print(f"{homeTeam} xG: {homeXG:.2f}")
print(f"{awayTeam} xG: {awayXG:.2f}")

# Scoreline probabilities > 1%
print("\nScoreline Probabilities:")
for (homeGoals, awayGoals), prob in sorted(probabilities.items()):
    if prob > 0.01:
        print(f"{homeTeam} {homeGoals} - {awayGoals} {awayTeam}: {100*prob:.2f}%")

# Outcome probabilities
print("\nMATCH OUTCOME PROBABILITIES")
print(homeTeam + f" Probability: {100*sum(prob for (homeGoals, awayGoals), prob in probabilities.items() if homeGoals > awayGoals):.2f}%")
print(f"Draw Probability: {100*sum(prob for (homeGoals, awayGoals), prob in probabilities.items() if homeGoals == awayGoals):.2f}%")
print(awayTeam + f" Probability: {100*sum(prob for (homeGoals, awayGoals), prob in probabilities.items() if homeGoals < awayGoals):.2f}%")