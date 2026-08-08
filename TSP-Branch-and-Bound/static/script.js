async function solveTSP() {

    const matrix =
        document.getElementById("matrix").value.trim();

    const error =
        document.getElementById("error");

    const result =
        document.getElementById("result");

    error.textContent = "";
    result.classList.add("hidden");

    if (matrix === "") {

        error.textContent =
            "Please enter a cost matrix.";

        return;
    }

    try {

        const response = await fetch("/solve", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                matrix: matrix
            })

        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error);
        }

        document.getElementById("cities")
            .textContent = data.cities;

        document.getElementById("path")
            .textContent =
            data.path.join(" → ");

        document.getElementById("cost")
            .textContent = data.cost;

        document.getElementById("explanation")
            .textContent =
            "The Branch and Bound algorithm explores possible tours " +
            "and eliminates branches that cannot produce a better " +
            "solution. The displayed path is the optimal tour starting " +
            "and ending at City 1.";

        result.classList.remove("hidden");

    }
    catch (err) {

        error.textContent =
            err.message || "Something went wrong.";

    }
}