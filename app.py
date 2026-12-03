
from flask import Flask, jsonify, request
from flask_cors import CORS
from nba_api.stats.endpoints import LeagueDashPlayerStats

app = Flask(__name__)
CORS(app)

@app.route("/")
def home():
    return "NBA API backend is running!"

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


if __name__ == "__main__":
    app.run(debug=True, port=5000)
