from flask import Flask, render_template, request, jsonify

app = Flask(__name__)


def tsp_branch_and_bound(graph):
    n = len(graph)

    if n == 1:
        return [0, 0], 0

    # Find the first and second minimum edges
    def first_min(i):
        minimum = float("inf")

        for j in range(n):
            if i != j and graph[i][j] < minimum:
                minimum = graph[i][j]

        return minimum

    def second_min(i):
        first = float("inf")
        second = float("inf")

        for j in range(n):

            if i == j:
                continue

            weight = graph[i][j]

            if weight <= first:
                second = first
                first = weight

            elif weight < second:
                second = weight

        return second

    # Initial lower bound
    bound = 0

    for i in range(n):
        bound += first_min(i) + second_min(i)

    bound = bound / 2

    best_cost = float("inf")
    best_path = []

    visited = [False] * n
    current_path = [-1] * (n + 1)

    visited[0] = True
    current_path[0] = 0

    def branch_bound(current_bound, current_weight, level):

        nonlocal best_cost, best_path

        if level == n:

            last = current_path[level - 1]

            if graph[last][0] > 0:

                total_cost = (
                    current_weight + graph[last][0]
                )

                if total_cost < best_cost:

                    best_cost = total_cost

                    best_path = (
                        current_path[:n] + [0]
                    )

            return

        for next_city in range(n):

            if (
                not visited[next_city]
                and graph[current_path[level - 1]][next_city] > 0
            ):

                previous = current_path[level - 1]

                new_weight = (
                    current_weight
                    + graph[previous][next_city]
                )

                if level == 1:

                    new_bound = (
                        current_bound
                        - (
                            first_min(previous)
                            + first_min(next_city)
                        ) / 2
                    )

                else:

                    new_bound = (
                        current_bound
                        - (
                            second_min(previous)
                            + first_min(next_city)
                        ) / 2
                    )

                if new_bound + new_weight < best_cost:

                    current_path[level] = next_city
                    visited[next_city] = True

                    branch_bound(
                        new_bound,
                        new_weight,
                        level + 1
                    )

                    visited[next_city] = False
                    current_path[level] = -1

    branch_bound(bound, 0, 1)

    return best_path, best_cost


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/solve", methods=["POST"])
def solve():

    try:

        data = request.get_json()

        matrix_text = data["matrix"].strip()

        rows = matrix_text.splitlines()

        graph = []

        for row in rows:

            values = [
                int(value)
                for value in row.split()
            ]

            graph.append(values)

        n = len(graph)

        if n < 2:
            return jsonify({
                "error": "Enter at least 2 cities."
            }), 400

        if any(len(row) != n for row in graph):

            return jsonify({
                "error": "The cost matrix must be square."
            }), 400

        if any(
            graph[i][i] != 0
            for i in range(n)
        ):

            return jsonify({
                "error": "Diagonal values must be 0."
            }), 400

        if any(
            graph[i][j] < 0
            for i in range(n)
            for j in range(n)
        ):

            return jsonify({
                "error": "Distances cannot be negative."
            }), 400

        path, cost = tsp_branch_and_bound(graph)

        if not path:

            return jsonify({
                "error": "No valid tour found."
            }), 400

        return jsonify({

            "cities": n,

            "path": [
                city + 1
                for city in path
            ],

            "cost": cost

        })

    except (ValueError, KeyError, TypeError):

        return jsonify({
            "error": "Please enter a valid cost matrix."
        }), 400


if __name__ == "__main__":
    app.run(debug=True)