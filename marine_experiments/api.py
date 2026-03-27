"""An API for handling marine experiments."""

from datetime import datetime

from flask import Flask, jsonify, request
from psycopg2 import sql

from database_functions import get_db_connection


app = Flask(__name__)

"""
For testing reasons; please ALWAYS use this connection. 

- Do not make another connection in your code
- Do not close this connection

If you do not understand this instructions; as a coach to explain
"""
conn = get_db_connection("marine_experiments")


@app.get("/")
def home():
    """Returns an informational message."""
    return jsonify({
        "designation": "Project Armada",
        "resource": "JSON-based API",
        "status": "Classified"
    })


@app.get("/experiment")
def get_experiments():
    """Returns all experiments."""
    exp_type = request.args.get("type")
    score_over = request.args.get("score_over")

    if exp_type is not None:
        exp_type = exp_type.lower()
        if exp_type not in ["intelligence", "obedience", "aggression"]:
            return {"error": "Invalid experiment type"}, 400

    if score_over is not None:
        if not score_over.isdigit() or not 0 <= int(score_over) <= 100:
            return {"error": "score_over must be an integer between 0 and 10"}, 400

    cursor = conn.cursor()

    query = """
    SELECT  e.experiment_id, TO_CHAR(e.experiment_date, 'YYYY-MM-DD') as experiment_date
    FROM experiment e
    JOIN experiment_type et 
    ON e.experiment_type_id = et.experiment_type_id
    """

    values = []
    conditions = []

    if exp_type is not None:
        conditions.append("LOWER(et.experiment_type) = %s")
        values.append(exp_type)

    if score_over is not None:
        conditions.append("ROUND((e.score / et.max_score) * 100, 2) > %s")
        values.append(score_over)

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    cursor.execute(query, values)

    experiments = cursor.fetchall()

    return experiments, 200


if __name__ == "__main__":
    app.config["DEBUG"] = True
    app.config["TESTING"] = True

    app.run(port=8000, debug=True)

    conn.close()
