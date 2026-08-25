document.addEventListener("DOMContentLoaded", () => {

    /* =========================
       MOUSE FOLLOW GLOW
    ========================= */

    const glow = document.querySelector(".cursor-glow");

    document.addEventListener("mousemove", (event) => {

        if (!glow) return;

        glow.style.left = event.clientX + "px";
        glow.style.top = event.clientY + "px";

    });


    /* =========================
       CLICK GLOW
    ========================= */

    document.addEventListener("click", (event) => {

        const target = event.target.closest(
            "button, .nav-item, .quick-card, .simulation-card, .primary-btn"
        );

        if (!target) return;

        target.classList.remove("clicked");

        void target.offsetWidth;

        target.classList.add("clicked");

        setTimeout(() => {
            target.classList.remove("clicked");
        }, 350);

    });


    /* =========================
       MOBILE SIDEBAR
    ========================= */

    const mobileMenu = document.getElementById("mobileMenu");
    const sidebar = document.querySelector(".sidebar");

    if (mobileMenu && sidebar) {

        mobileMenu.addEventListener("click", () => {
            sidebar.classList.toggle("open");
        });

    }


    /* =========================
       USER INFORMATION
    ========================= */

    let username = localStorage.getItem("username");

    if (!username) {
        username = "Cyber User";
    }

    const sidebarUsername =
        document.getElementById("sidebarUsername");

    const topUsername =
        document.getElementById("topUsername");

    const topAvatar =
        document.getElementById("topAvatar");

    if (sidebarUsername) {
        sidebarUsername.textContent = username;
    }

    if (topUsername) {
        topUsername.textContent = username;
    }

    if (topAvatar && username.length > 0) {
        topAvatar.textContent =
            username.charAt(0).toUpperCase();
    }


    /* =========================
       CONTINUE LESSON
    ========================= */

    const continueLesson =
        document.getElementById("continueLesson");

    if (continueLesson) {

        continueLesson.addEventListener("click", () => {

            window.location.href = "lessons.html";

        });

    }


    /* =========================
       LOGOUT
    ========================= */

    const logoutBtn =
        document.getElementById("logoutBtn");

    if (logoutBtn) {

        logoutBtn.addEventListener("click", () => {

            localStorage.removeItem("username");
            localStorage.removeItem("user");
            localStorage.removeItem("token");

            window.location.href = "login.html";

        });

    }


    /* =========================
       SIMULATION BUTTONS
    ========================= */

    const simulationCards =
        document.querySelectorAll(".simulation-card");

    simulationCards.forEach((card) => {

        card.addEventListener("click", () => {

            window.location.href =
                "challenges.html";

        });

    });


    /* =========================
       NAVIGATION ACTIVE STATE
    ========================= */

    const navItems =
        document.querySelectorAll(".nav-item");

    navItems.forEach((item) => {

        item.addEventListener("click", () => {

            navItems.forEach((nav) => {
                nav.classList.remove("active");
            });

            item.classList.add("active");

        });

    });


    /* =========================
       DASHBOARD API
       
       We will connect this to
       your Python backend later.
    ========================= */

    async function loadDashboardData() {

        try {

            const response =
                await fetch("http://127.0.0.1:5000/api/dashboard");

            if (!response.ok) {
                throw new Error("Dashboard API unavailable");
            }

            const data = await response.json();

            if (data.security_score !== undefined) {
                const score =
                    document.getElementById("securityScore");

                if (score) {
                    score.textContent =
                        data.security_score;
                }
            }

            if (data.lessons_completed !== undefined) {
                const lessons =
                    document.getElementById("lessonsCompleted");

                if (lessons) {
                    lessons.textContent =
                        data.lessons_completed;
                }
            }

            if (data.simulations_completed !== undefined) {
                const simulations =
                    document.getElementById(
                        "simulationsCompleted"
                    );

                if (simulations) {
                    simulations.textContent =
                        data.simulations_completed;
                }
            }

            if (data.achievements !== undefined) {
                const achievements =
                    document.getElementById("achievements");

                if (achievements) {
                    achievements.textContent =
                        data.achievements;
                }
            }

        } catch (error) {

            console.log(
                "Dashboard API not connected yet:",
                error.message
            );

        }

    }

    loadDashboardData();

});