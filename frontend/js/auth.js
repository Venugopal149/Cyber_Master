<<<<<<< Updated upstream
javascript
// =========================================================
// CYBER MASTER - AUTHENTICATION
// =========================================================

const API_BASE = "http://127.0.0.1:5000";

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
=======
// ==========================================
// CYBER MASTER - AUTHENTICATION
// ==========================================

document.addEventListener("DOMContentLoaded", function () {
>>>>>>> Stashed changes

    const loginForm = document.getElementById("loginForm");

    if (!loginForm) {
<<<<<<< Updated upstream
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
        window.location.href = "dashboard.html";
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
```
=======
        console.log("Login form not found.");
        return;
    }

    const emailInput = document.getElementById("email");
    const passwordInput = document.getElementById("password");

    const showPassword = document.getElementById("showPassword");

    const userRole = document.getElementById("userRole");
    const adminRole = document.getElementById("adminRole");

    // Default role
    let selectedRole = "user";

    // ==========================================
    // USER ROLE
    // ==========================================

    if (userRole) {
        userRole.addEventListener("click", function () {

            selectedRole = "user";

            userRole.classList.add("active");

            if (adminRole) {
                adminRole.classList.remove("active");
            }

            console.log("Selected role: USER");
        });
    }

    // ==========================================
    // ADMIN ROLE
    // ==========================================

    if (adminRole) {
        adminRole.addEventListener("click", function () {

            selectedRole = "admin";

            adminRole.classList.add("active");

            if (userRole) {
                userRole.classList.remove("active");
            }

            console.log("Selected role: ADMIN");
        });
    }

    // ==========================================
    // SHOW / HIDE PASSWORD
    // ==========================================

    if (showPassword && passwordInput) {

        showPassword.addEventListener("change", function () {

            if (showPassword.checked) {
                passwordInput.type = "text";
            } else {
                passwordInput.type = "password";
            }

        });
    }

    // ==========================================
    // LOGIN FORM
    // ==========================================

    loginForm.addEventListener("submit", async function (event) {

        event.preventDefault();

        const email = emailInput.value.trim();
        const password = passwordInput.value;

        // ======================================
        // VALIDATION
        // ======================================

        if (email === "") {
            alert("Please enter your email.");
            return;
        }

        if (password === "") {
            alert("Please enter your password.");
            return;
        }

        console.log("Login started");
        console.log("Email:", email);
        console.log("Role:", selectedRole);

        // ======================================
        // LOGIN BUTTON
        // ======================================

        const loginButton =
            loginForm.querySelector('button[type="submit"]');

        if (loginButton) {
            loginButton.disabled = true;
            loginButton.innerText = "CONNECTING...";
        }

        try {

            // ==================================
            // CONNECT TO FLASK BACKEND
            // ==================================

            const response = await fetch(
                "http://127.0.0.1:5000/api/login",
                {
                    method: "POST",

                    headers: {
                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify({
                        email: email,
                        password: password,
                        role: selectedRole
                    })
                }
            );

            // ==================================
            // READ SERVER RESPONSE
            // ==================================

            const data = await response.json();

            console.log("Server response:", data);

            // ==================================
            // SUCCESS
            // ==================================

            if (response.ok && data.success) {

                alert("Login successful!");

                // Save user information
                localStorage.setItem(
                    "cyberMasterUser",
                    JSON.stringify(data.user || {
                        email: email,
                        role: selectedRole
                    })
                );

                localStorage.setItem(
                    "cyberMasterLoggedIn",
                    "true"
                );

                localStorage.setItem(
                    "cyberMasterRole",
                    selectedRole
                );

                // Go to dashboard
                window.location.href = "dashboard.html";

            } else {

                // ==================================
                // LOGIN FAILED
                // ==================================

                alert(
                    data.message ||
                    data.error ||
                    "Invalid email, password, or role."
                );

                if (loginButton) {
                    loginButton.disabled = false;
                    loginButton.innerText = "LOGIN";
                }
            }

        } catch (error) {

            // ==================================
            // SERVER CONNECTION ERROR
            // ==================================

            console.error("Login error:", error);

            alert(
                "Cannot connect to Cyber Master server.\n\n" +
                "Please make sure the Flask backend is running."
            );

            if (loginButton) {
                loginButton.disabled = false;
                loginButton.innerText = "LOGIN";
            }
        }

    });

});
>>>>>>> Stashed changes
