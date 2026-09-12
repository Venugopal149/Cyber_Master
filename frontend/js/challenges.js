document.addEventListener("DOMContentLoaded", function () {

    const buttons = document.querySelectorAll(".challenge-btn");

    const scoreElement = document.getElementById("score");

    const completedElement =
        document.getElementById("completed");

    const messageBox =
        document.getElementById("messageBox");


    let score =
        parseInt(localStorage.getItem("cyberMasterChallengeScore")) || 0;

    let completed =
        parseInt(localStorage.getItem("cyberMasterChallengesCompleted")) || 0;


    scoreElement.textContent = score;

    completedElement.textContent = completed;


    buttons.forEach(function (button) {

        button.addEventListener("click", function () {

            const challengeNumber =
                this.dataset.challenge;


            if (challengeNumber === "1") {

                showMessage(
                    "Challenge 01 will be available soon."
                );

            } else {

                showMessage(
                    "Challenge " +
                    challengeNumber +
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