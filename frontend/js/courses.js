/* =========================================================
   CYBER MASTER - COURSES JAVASCRIPT
   ========================================================= */

document.addEventListener("DOMContentLoaded", function () {

    console.log("Cyber Master Courses loaded");


    /* =====================================================
       ELEMENTS
       ===================================================== */

    const searchInput = document.getElementById("courseSearch");
    const filterButtons = document.querySelectorAll(".filter-btn");
    const courseCards = document.querySelectorAll(".course-card");
    const noResults = document.getElementById("noResults");
    const menuBtn = document.getElementById("menuBtn");
    const navLinks = document.querySelector(".nav-links");


    /* =====================================================
       CURRENT FILTER
       ===================================================== */

    let currentFilter = "all";


    /* =====================================================
       MOBILE MENU
       ===================================================== */

    if (menuBtn) {

        menuBtn.addEventListener("click", function () {

            navLinks.classList.toggle("show");

        });

    }


    /* =====================================================
       FILTER BUTTONS
       ===================================================== */

    filterButtons.forEach(function (button) {

        button.addEventListener("click", function () {

            filterButtons.forEach(function (btn) {
                btn.classList.remove("active");
            });

            button.classList.add("active");

            currentFilter = button.dataset.filter;

            filterCourses();

        });

    });


    /* =====================================================
       SEARCH
       ===================================================== */

    if (searchInput) {

        searchInput.addEventListener("input", function () {

            filterCourses();

        });

    }


    /* =====================================================
       FILTER COURSES
       ===================================================== */

    function filterCourses() {

        const searchText =
            searchInput.value
                .toLowerCase()
                .trim();

        let visibleCourses = 0;


        courseCards.forEach(function (card) {

            const title =
                card.dataset.title.toLowerCase();

            const level =
                card.dataset.level.toLowerCase();


            const matchesSearch =
                title.includes(searchText);


            const matchesFilter =
                currentFilter === "all" ||
                level === currentFilter;


            if (matchesSearch && matchesFilter) {

                card.style.display = "flex";

                visibleCourses++;

            } else {

                card.style.display = "none";

            }

        });


        if (visibleCourses === 0) {

            noResults.style.display = "block";

        } else {

            noResults.style.display = "none";

        }

    }


    /* =====================================================
       OPEN COURSE BUTTONS
       ===================================================== */

    const courseButtons =
        document.querySelectorAll(".open-course");


    courseButtons.forEach(function (button) {

        button.addEventListener("click", function () {

            const lessonNumber =
                button.dataset.lesson;


            console.log(
                "Opening lesson:",
                lessonNumber
            );


            /*
             * Lesson 1 already exists.
             *
             * Lessons 2-10 will be connected
             * after we build them.
             */

            if (lessonNumber === "1") {

                window.location.href =
                    "lessoon/lesson1/lesson1.html";

                return;

            }


            /*
             * Temporary message for lessons
             * that are not built yet.
             */

            showMessage(
                "Lesson " +
                lessonNumber +
                " is currently being developed."
            );

        });

    });


    /* =====================================================
       MESSAGE
       ===================================================== */

    function showMessage(message) {

        const existing =
            document.querySelector(".course-message");


        if (existing) {
            existing.remove();
        }


        const box =
            document.createElement("div");


        box.className = "course-message";


        box.innerHTML = `
            <div class="message-icon">⚡</div>

            <div>
                <strong>CYBER MASTER</strong>
                <p>${message}</p>
            </div>

            <button class="message-close">×</button>
        `;


        document.body.appendChild(box);


        const closeButton =
            box.querySelector(".message-close");


        closeButton.addEventListener(
            "click",
            function () {

                box.remove();

            }
        );


        setTimeout(function () {

            if (box.parentElement) {
                box.remove();
            }

        }, 3500);

    }


    /* =====================================================
       LOAD SAVED PROGRESS
       ===================================================== */

    loadProgress();


    function loadProgress() {

        /*
         * For now progress is stored locally.
         *
         * Later we will connect this to:
         *
         * Flask API
         * MySQL
         * User account
         * Progress module
         */

        courseCards.forEach(function (card) {

            const lesson =
                card.querySelector(".open-course")
                    .dataset.lesson;


            const savedProgress =
                localStorage.getItem(
                    "cyberMasterLesson" + lesson
                );


            if (savedProgress !== null) {

                updateProgress(
                    card,
                    Number(savedProgress)
                );

            }

        });

    }


    /* =====================================================
       UPDATE PROGRESS
       ===================================================== */

    function updateProgress(card, progress) {

        const progressText =
            card.querySelector(
                ".progress-text span:last-child"
            );


        const progressFill =
            card.querySelector(
                ".progress-fill"
            );


        if (progressText) {

            progressText.textContent =
                progress + "%";

        }


        if (progressFill) {

            progressFill.style.width =
                progress + "%";

        }

    }


    /* =====================================================
       DEMO FUNCTION
       ===================================================== */

    /*
     * This function can later be called by
     * lesson pages when a lesson is completed.
     *
     * Example:
     *
     * saveLessonProgress(1, 100);
     */

    window.saveLessonProgress =
        function (lessonNumber, progress) {

            localStorage.setItem(
                "cyberMasterLesson" + lessonNumber,
                progress
            );

        };


    /* =====================================================
       INITIAL FILTER
       ===================================================== */

    filterCourses();

});