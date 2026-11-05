// =========================================================
// CYBER MASTER - AUTHENTICATION
// =========================================================

const API_BASE = window.location.protocol === "file:" ? "http://127.0.0.1:5000" : window.location.origin;

// =========================================================
// SAVE LOGGED-IN USER
// =========================================================

function saveLoggedInUser(user) {
    if (!user || !user.id) {
        console.error("Invalid user data:", user);
        return false;
    }

    localStorage.setItem("user", JSON.stringify({
        id: user.id,
        username: user.username || "",
        email: user.email || "",
        role: user.role || "user"
    }));

    console.log("Logged-in user saved:", user.id);

    return true;
}

// =========================================================
// GET LOGGED-IN USER
// =========================================================

function getLoggedInUser() {
    const storedUser = localStorage.getItem("user");

    if (!storedUser) {
        return null;
    }

    try {
        const user = JSON.parse(storedUser);

        if (user && user.id) {
            return user;
        }
    } catch (error) {
        console.error("Invalid user data in localStorage:", error);
    }

    return null;
}

// =========================================================
// LOGIN
// =========================================================

async function loginUser(email, password) {

    try {
        const response = await fetch(
            `${API_BASE}/api/auth/login`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    email: email,
                    password: password
                })
            }
        );

        const data = await response.json();

        if (!response.ok || !data.success) {
            return {
                success: false,
                error: data.error || "Login failed."
            };
        }

        // -------------------------------------------------
        // IMPORTANT:
        // Backend returns:
        // data.user.id
        // -------------------------------------------------

        const saved = saveLoggedInUser(data.user);

        if (!saved) {
            return {
                success: false,
                error: "Login succeeded but user information could not be saved."
            };
        }

        if (data.user.role !== "admin") {
            sessionStorage.setItem('cyberMasterWelcomePending', '1');
        } else {
            sessionStorage.removeItem('cyberMasterWelcomePending');
        }

        return {
            success: true,
            user: data.user,
            message: data.message || "Login successful."
        };

    } catch (error) {

        console.error("Login connection error:", error);

        return {
            success: false,
            error: "Cannot connect to Cyber Master server."
        };
    }
}

// =========================================================
// LOGOUT
// =========================================================

function logoutUser() {
    localStorage.removeItem("user");

    // Also remove old possible keys
    localStorage.removeItem("currentUser");
    localStorage.removeItem("loggedInUser");

    window.location.href = "login.html";
}

// =========================================================
// REQUIRE LOGIN
// =========================================================

function requireLogin() {

    const user = getLoggedInUser();

    if (!user) {
        window.location.href = "login.html";
        return null;
    }

    return user;
}

// =========================================================
// GET USER ID
// =========================================================

function getUserId() {

    const user = getLoggedInUser();

    if (!user) {
        return null;
    }

    return user.id;
}

// =========================================================
// LOGIN FORM CONNECTION
// =========================================================

document.addEventListener("DOMContentLoaded", () => {

    const loginForm = document.getElementById("loginForm");

    if (!loginForm) {
        return;
    }

    loginForm.addEventListener("submit", async (event) => {

        event.preventDefault();

        const emailInput = document.getElementById("email");
        const passwordInput = document.getElementById("password");

        if (!emailInput || !passwordInput) {
            console.error("Login form fields not found.");
            return;
        }

        const email = emailInput.value.trim().toLowerCase();
        const password = passwordInput.value;

        if (!email || !password) {
            alert("Please enter email and password.");
            return;
        }

        const result = await loginUser(email, password);

        if (!result.success) {
            alert(result.error);
            return;
        }

        console.log("Login successful.");
        console.log("User ID:", result.user.id);

        // Redirect after successful login
        window.location.href = result.user.role === "admin" ? "/admin/admin.html" : "/dashboard.html";
    });
});

// =========================================================
// MAKE FUNCTIONS AVAILABLE TO OTHER JS FILES
// =========================================================

window.CyberMasterAuth = {
    saveLoggedInUser,
    getLoggedInUser,
    loginUser,
    logoutUser,
    requireLogin,
    getUserId
};
