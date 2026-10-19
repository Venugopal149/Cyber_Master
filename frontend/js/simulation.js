document.addEventListener("DOMContentLoaded", function () {

    const buttons = document.querySelectorAll(".start-btn");
    const messageBox = document.getElementById("messageBox");

    buttons.forEach(function (button) {

        button.addEventListener("click", function () {

            const simulationNumber = this.dataset.simulation;

            if (simulationNumber === "1") {

                window.location.href = "simulation-01.html";

            } else {

                showMessage(
                    "Simulation " +
                    simulationNumber +
                    " is currently being developed."
                );

            }

        });

    });


    function showMessage(message) {

        messageBox.textContent = message;

        messageBox.classList.add("show");

        setTimeout(function () {
            messageBox.classList.remove("show");
        }, 2500);

    }

});
