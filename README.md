# ABS_Challenges

## Description

The purpose of this project was to determine:

- Which players and teams are challenging the most pitches and how successful are these challenges?
- How many inches from the strike zone are these challenged pitches?'
- Are there any team-level trends in successful challenges over a season?
- Which players are challenging in the most high leverage situations?
                    

## Data
The data used for this analysis was downloaded from [taptochallenge.com](https://www.taptochallenge.com/) and includes MLB challenge data from the 2026 regular season, along with details about each pitch and game situation.

### App
Click [here](https://synthetic-hike-monitoring-jz-app.streamlit.app/) to view the app.

## Challenges
- The data only includes pitches that were challenged, so it does not show missed calls that players decided to not challenge.
- Comparisons between players can be misleading as there is wide variability in the number of pitches players challenge.  Comparisons should only be made between players with similar volume of challenges.
- The leverage metric is not an official MLB statistic. It originated in the sabermetrics community and has been rescaled here to 0-100.
