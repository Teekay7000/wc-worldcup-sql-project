CREATE TABLE wc_matches_clean AS 
SELECT home_team, away_team, score,
       home_manager, away_manager,
	   home_captain, away_captain,
	   attendance, venue, round,
	   date, host, year
FROM wc_matches;

SELECT * FROM wc_matches_clean
WHERE LOWER(round) = 'final'
ORDER BY date;

SELECT home_team AS team,
       COUNT(*) AS home_games,
       SUM(home_score) AS home_goals
FROM wc_matches
GROUP BY home_team;

SELECT
    away_team AS team,
    COUNT(*) AS away_games,
    SUM(away_score) AS away_goals
FROM wc_matches
GROUP BY away_team;

SELECT
    h.team,
    h.home_games,
    h.home_goals,
    a.away_games,
    a.away_goals
FROM (
    SELECT
        home_team AS team,
        COUNT(*) AS home_games,
        SUM(home_score) AS home_goals
    FROM wc_matches
    GROUP BY home_team
) h
INNER JOIN (
    SELECT
        away_team AS team,
        COUNT(*) AS away_games,
        SUM(away_score) AS away_goals
    FROM wc_matches
    GROUP BY away_team
) a
ON h.team = a.team;

