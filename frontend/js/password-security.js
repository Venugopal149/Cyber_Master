/* =========================================================
   CYBER MASTER
   MODULE 04 - PASSWORD SECURITY ANALYZER
   ========================================================= */

document.addEventListener("DOMContentLoaded", function () {

    const passwordInput = document.getElementById("passwordInput");
    const togglePassword = document.getElementById("togglePassword");
    const analyzeButton = document.getElementById("analyzeButton");
    const clearButton = document.getElementById("clearButton");

    const strengthText = document.getElementById("strengthText");
    const strengthProgress = document.getElementById("strengthProgress");
    const scoreValue = document.getElementById("scoreValue");

    const analysisStatus = document.getElementById("analysisStatus");

    const suggestionsContainer =
        document.getElementById("suggestionsContainer");


    /* =====================================================
       PASSWORD VISIBILITY
       ===================================================== */

    togglePassword.addEventListener("click", function () {

        if (passwordInput.type === "password") {

            passwordInput.type = "text";

            togglePassword.textContent = "🙈";
            togglePassword.setAttribute(
                "aria-label",
                "Hide password"
            );

        } else {

            passwordInput.type = "password";

            togglePassword.textContent = "👁";
            togglePassword.setAttribute(
                "aria-label",
                "Show password"
            );
        }

    });


    /* =====================================================
       ANALYZE PASSWORD
       ===================================================== */

    analyzeButton.addEventListener("click", analyzePassword);


    /* =====================================================
       ENTER KEY
       ===================================================== */

    passwordInput.addEventListener("keydown", function (event) {

        if (event.key === "Enter") {
            analyzePassword();
        }

    });


    /* =====================================================
       CLEAR
       ===================================================== */

    clearButton.addEventListener("click", function () {

        passwordInput.value = "";

        resetResults();

        passwordInput.focus();

    });


    /* =====================================================
       MAIN ANALYSIS
       ===================================================== */

    async function analyzePassword() {

        const password = passwordInput.value;

        if (!password) {

            setStatus(
                "ENTER PASSWORD",
                "warning"
            );

            strengthText.textContent = "NOT ANALYZED";

            strengthText.style.color = "";

            return;
        }


        /* ---------------------------------------------
           Button loading state
           --------------------------------------------- */

        const originalText = analyzeButton.innerHTML;

        analyzeButton.disabled = true;

        analyzeButton.innerHTML =
            '<span class="button-icon">⟳</span>' +
            '<span>ANALYZING...</span>';


        setStatus(
            "ANALYZING",
            "online"
        );


        try {

            /*
             * Backend endpoint
             *
             * We try the Cyber Master password API first.
             */

            const response = await fetch(
                "http://127.0.0.1:5000/api/password-security/analyze",
                {
                    method: "POST",

                    headers: {
                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify({
                        password: password
                    })
                }
            );


            const data = await response.json();


            if (!response.ok) {

                throw new Error(
                    data.error ||
                    "Password analysis failed."
                );

            }


            /*
             * Backend may return:
             *
             * {
             *   success: true,
             *   result: {...}
             * }
             *
             * or directly:
             *
             * {
             *   score: ...
             * }
             */

            const result =
                data.result ||
                data.data ||
                data;


            displayResult(result);

        }

        catch (error) {

            console.error(
                "Password analyzer error:",
                error
            );


            /*
             * If the backend endpoint has not been
             * connected yet, perform the same analysis
             * locally so the frontend can still work.
             */

            const localResult =
                analyzeLocally(password);

            displayResult(localResult);

            setStatus(
                "LOCAL ANALYSIS",
                "warning"
            );

        }

        finally {

            analyzeButton.disabled = false;

            analyzeButton.innerHTML = originalText;

        }

    }


    /* =====================================================
       DISPLAY RESULT
       ===================================================== */

    function displayResult(result) {

        const score =
            Number(result.score) || 0;

        const strength =
            result.strength || "Unknown";


        scoreValue.textContent = score;

        strengthText.textContent = strength;


        /* ---------------------------------------------
           Strength percentage
           --------------------------------------------- */

        strengthProgress.style.width =
            Math.max(0, Math.min(score, 100)) + "%";


        /* ---------------------------------------------
           Strength color
           --------------------------------------------- */

        if (strength === "Very Weak") {

            strengthText.style.color = "#ff3864";

            strengthProgress.style.background =
                "#ff3864";

            setStatus(
                "HIGH RISK",
                "danger"
            );

        }

        else if (strength === "Weak") {

            strengthText.style.color = "#ff3864";

            strengthProgress.style.background =
                "#ff3864";

            setStatus(
                "WEAK",
                "danger"
            );

        }

        else if (strength === "Moderate") {

            strengthText.style.color = "#ffd43b";

            strengthProgress.style.background =
                "#ffd43b";

            setStatus(
                "MODERATE",
                "warning"
            );

        }

        else if (strength === "Strong") {

            strengthText.style.color = "#00eaff";

            strengthProgress.style.background =
                "#00eaff";

            setStatus(
                "SECURE",
                "online"
            );

        }

        else {

            strengthText.style.color = "#00ff88";

            strengthProgress.style.background =
                "#00ff88";

            setStatus(
                "VERY STRONG",
                "online"
            );

        }


        /* ---------------------------------------------
           Security checks
           --------------------------------------------- */

        updateCheck(
            "lengthCheck",
            "lengthMessage",
            result.length >= 12,
            result.length
                ? result.length + " characters"
                : "Too short"
        );


        updateCheck(
            "uppercaseCheck",
            "uppercaseMessage",
            result.has_uppercase,
            result.has_uppercase
                ? "Uppercase letters detected"
                : "No uppercase letters"
        );


        updateCheck(
            "lowercaseCheck",
            "lowercaseMessage",
            result.has_lowercase,
            result.has_lowercase
                ? "Lowercase letters detected"
                : "No lowercase letters"
        );


        updateCheck(
            "numberCheck",
            "numberMessage",
            result.has_digit,
            result.has_digit
                ? "Numbers detected"
                : "No numbers"
        );


        updateCheck(
            "specialCheck",
            "specialMessage",
            result.has_special,
            result.has_special
                ? "Special characters detected"
                : "No special characters"
        );


        /*
         * Common password is a negative condition.
         *
         * Therefore:
         * common_password = true  -> FAIL
         * common_password = false -> PASS
         */

        updateCheck(
            "commonCheck",
            "commonMessage",
            !result.common_password,
            result.common_password
                ? "Common password detected"
                : "No common password detected"
        );


        /* ---------------------------------------------
           Suggestions
           --------------------------------------------- */

        displaySuggestions(
            result.suggestions || [],
            result.recommendation || ""
        );

    }


    /* =====================================================
       UPDATE CHECK
       ===================================================== */

    function updateCheck(
        itemId,
        messageId,
        passed,
        message
    ) {

        const item =
            document.getElementById(itemId);

        const icon =
            item.querySelector(".check-icon");

        const messageElement =
            document.getElementById(messageId);


        item.classList.remove(
            "pass",
            "fail",
            "warning"
        );


        if (passed) {

            item.classList.add("pass");

            icon.textContent = "✓";

        } else {

            item.classList.add("fail");

            icon.textContent = "×";

        }


        messageElement.textContent = message;

    }


    /* =====================================================
       SUGGESTIONS
       ===================================================== */

    function displaySuggestions(
        suggestions,
        recommendation
    ) {

        suggestionsContainer.innerHTML = "";


        if (!suggestions.length) {

            const perfect =
                document.createElement("div");

            perfect.className = "suggestion-item";

            perfect.innerHTML = `
                <span class="suggestion-icon">✓</span>

                <p>
                    No major weaknesses were detected.
                    Continue using strong and unique passwords.
                </p>
            `;

            suggestionsContainer.appendChild(
                perfect
            );

        }

        else {

            suggestions.forEach(function (suggestion) {

                const item =
                    document.createElement("div");

                item.className =
                    "suggestion-item";

                item.innerHTML = `
                    <span class="suggestion-icon">⚠</span>

                    <p>${escapeHTML(suggestion)}</p>
                `;

                suggestionsContainer.appendChild(item);

            });

        }


        if (recommendation) {

            const recommendationBox =
                document.createElement("div");

            recommendationBox.className =
                "recommendation";

            recommendationBox.innerHTML = `
                <div class="recommendation-title">
                    SECURITY RECOMMENDATION
                </div>

                <p>
                    ${escapeHTML(recommendation)}
                </p>
            `;

            suggestionsContainer.appendChild(
                recommendationBox
            );

        }

    }


    /* =====================================================
       LOCAL FALLBACK ANALYZER
       ===================================================== */

    function analyzeLocally(password) {

        const length =
            password.length;

        const hasLowercase =
            /[a-z]/.test(password);

        const hasUppercase =
            /[A-Z]/.test(password);

        const hasDigit =
            /\d/.test(password);

        const hasSpecial =
            /[^a-zA-Z0-9]/.test(password);


        const commonPasswords = [
            "password",
            "password123",
            "123456",
            "12345678",
            "123456789",
            "1234567890",
            "qwerty",
            "qwerty123",
            "admin",
            "admin123",
            "letmein",
            "welcome",
            "welcome123",
            "abc123",
            "iloveyou",
            "monkey",
            "dragon",
            "football",
            "login"
        ];


        const commonPassword =
            commonPasswords.includes(
                password.toLowerCase()
            );


        const sequential =
            checkSequential(password);

        const repeated =
            /(.)\1{3,}/.test(password);


        let score = 0;

        const suggestions = [];


        /* Length */

        if (length >= 12) {
            score += 25;
        }

        else if (length >= 10) {
            score += 20;
        }

        else if (length >= 8) {
            score += 15;
        }

        else if (length >= 6) {
            score += 8;
        }

        else {
            suggestions.push(
                "Use a longer password."
            );
        }


        /* Character diversity */

        if (hasLowercase) {
            score += 15;
        }

        else {
            suggestions.push(
                "Add lowercase letters."
            );
        }


        if (hasUppercase) {
            score += 15;
        }

        else {
            suggestions.push(
                "Add uppercase letters."
            );
        }


        if (hasDigit) {
            score += 15;
        }

        else {
            suggestions.push(
                "Add numbers."
            );
        }


        if (hasSpecial) {
            score += 15;
        }

        else {
            suggestions.push(
                "Add special characters such as !, @, # or $."
            );
        }


        /* Common */

        if (commonPassword) {

            score -= 40;

            suggestions.push(
                "Avoid common passwords."
            );

        }


        /* Sequential */

        if (sequential) {

            score -= 15;

            suggestions.push(
                "Avoid sequential characters such as 1234 or abcd."
            );

        }


        /* Repeated */

        if (repeated) {

            score -= 10;

            suggestions.push(
                "Avoid repeating the same character multiple times."
            );

        }


        score =
            Math.max(
                0,
                Math.min(score, 100)
            );


        let strength;


        if (commonPassword) {
            strength = "Very Weak";
        }

        else if (score < 30) {
            strength = "Very Weak";
        }

        else if (score < 50) {
            strength = "Weak";
        }

        else if (score < 70) {
            strength = "Moderate";
        }

        else if (score < 85) {
            strength = "Strong";
        }

        else {
            strength = "Very Strong";
        }


        let recommendation;


        if (score >= 85) {

            recommendation =
                "Excellent password strength.";

        }

        else if (score >= 70) {

            recommendation =
                "Good password. A few improvements can make it stronger.";

        }

        else if (score >= 50) {

            recommendation =
                "Moderate password. Consider improving its length and complexity.";

        }

        else {

            recommendation =
                "Weak password. Create a longer and more complex password.";

        }


        return {

            length: length,

            score: score,

            strength: strength,

            entropy: 0,

            has_lowercase: hasLowercase,

            has_uppercase: hasUppercase,

            has_digit: hasDigit,

            has_special: hasSpecial,

            common_password: commonPassword,

            sequential_pattern: sequential,

            repeated_characters: repeated,

            suggestions: suggestions,

            recommendation: recommendation

        };

    }


    /* =====================================================
       SEQUENTIAL CHECK
       ===================================================== */

    function checkSequential(password) {

        const value =
            password.toLowerCase();


        const sequences = [

            "0123456789",

            "1234567890",

            "abcdefghijklmnopqrstuvwxyz",

            "zyxwvutsrqponmlkjihgfedcba",

            "qwertyuiop",

            "asdfghjkl",

            "zxcvbnm"

        ];


        for (const sequence of sequences) {

            for (let length = 4; length <= 5; length++) {

                for (
                    let i = 0;
                    i <= sequence.length - length;
                    i++
                ) {

                    const pattern =
                        sequence.substring(
                            i,
                            i + length
                        );


                    if (value.includes(pattern)) {
                        return true;
                    }

                }

            }

        }


        return false;

    }


    /* =====================================================
       STATUS
       ===================================================== */

    function setStatus(
        text,
        type
    ) {

        analysisStatus.textContent =
            text;

        analysisStatus.className =
            "analysis-status";


        if (type) {
            analysisStatus.classList.add(type);
        }

    }


    /* =====================================================
       RESET
       ===================================================== */

    function resetResults() {

        scoreValue.textContent = "0";

        strengthText.textContent =
            "NOT ANALYZED";

        strengthText.style.color = "";

        strengthProgress.style.width =
            "0%";

        strengthProgress.style.background =
            "";


        setStatus(
            "WAITING",
            ""
        );


        const checks = document.querySelectorAll(
            ".check-item"
        );


        checks.forEach(function (item) {

            item.classList.remove(
                "pass",
                "fail",
                "warning"
            );

            const icon =
                item.querySelector(".check-icon");

            icon.textContent = "○";

        });


        document.getElementById(
            "lengthMessage"
        ).textContent =
            "Waiting for analysis";


        document.getElementById(
            "uppercaseMessage"
        ).textContent =
            "Waiting for analysis";


        document.getElementById(
            "lowercaseMessage"
        ).textContent =
            "Waiting for analysis";


        document.getElementById(
            "numberMessage"
        ).textContent =
            "Waiting for analysis";


        document.getElementById(
            "specialMessage"
        ).textContent =
            "Waiting for analysis";


        document.getElementById(
            "commonMessage"
        ).textContent =
            "Waiting for analysis";


        suggestionsContainer.innerHTML = `

            <div class="empty-state">

                <div class="empty-icon">
                    🔍
                </div>

                <p>
                    Analyze a password to receive
                    security recommendations.
                </p>

            </div>

        `;

    }


    /* =====================================================
       HTML ESCAPE
       ===================================================== */

    function escapeHTML(value) {

        return String(value)
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#039;");

    }

});