
from flask import Flask, jsonify, request
from flask_cors import CORS
from nba_api.stats.endpoints import LeagueDashPlayerStats, ScoreboardV2
from nba_api.stats.static import teams

app = Flask(__name__)
CORS(app)

@app.route("/")
def home():
    return "NBA API backend is running"

@app.route("/api/leaders")
def leaders():
    stat = request.args.get("stat", "PTS").upper()

    allowed_stats = ["PTS", "REB", "AST", "BLK"]

    if stat not in allowed_stats:
        return jsonify({"error": "Invalid statistic"}), 400

    try:
        stats = LeagueDashPlayerStats(
            season="2026-27",
            season_type_all_star="Regular Season",
            per_mode_detailed="PerGame",
            timeout=30
        )

        df = stats.get_data_frames()[0]
        df = df.sort_values(by=stat, ascending=False).head(10)

        players = df[
            ["PLAYER_NAME", "TEAM_ABBREVIATION", stat]
        ].to_dict(orient="records")

        return jsonify(players)

    except Exception as error:
        return jsonify({"error": str(error)}), 500

@app.route("/api/games")
def games():
    game_date = request.args.get("date")

    if not game_date:
        return jsonify({"error": "Please provide a date"}), 400

    try:
        scoreboard = ScoreboardV2(
            game_date=game_date,
            timeout=30
        )

        data_frames = scoreboard.get_data_frames()

        game_data = data_frames[0]
        line_score = data_frames[1]

        all_teams = teams.get_teams()
        team_names = {
            team["id"]: team["full_name"]
            for team in all_teams
        }

        games_list = []

        for _, game in game_data.iterrows():
            home_team_id = game["HOME_TEAM_ID"]
            away_team_id = game["VISITOR_TEAM_ID"]

            home_score = None
            away_score = None

            for _, team in line_score.iterrows():
                if team["TEAM_ID"] == home_team_id:
                    home_score = team["PTS"]
                elif team["TEAM_ID"] == away_team_id:
                    away_score = team["PTS"]

            games_list.append({
                "game_id": game["GAME_ID"],
                "home_team": team_names.get(home_team_id, "Unknown"),
                "away_team": team_names.get(away_team_id, "Unknown"),
                "home_score": home_score,
                "away_score": away_score,
                "home_logo": f"https://cdn.nba.com/logos/nba/{home_team_id}/global/L/logo.svg",
                "away_logo": f"https://cdn.nba.com/logos/nba/{away_team_id}/global/L/logo.svg",
                "status": game["GAME_STATUS_TEXT"]
            })

        return jsonify(games_list)

    except Exception as error:
        return jsonify({"error": str(error)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
