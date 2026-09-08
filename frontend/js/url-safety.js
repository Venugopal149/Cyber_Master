/* =========================================================
   CYBER MASTER - URL SAFETY SCANNER
   ========================================================= */

document.addEventListener("DOMContentLoaded", () => {

    const urlInput =
        document.getElementById("urlInput");

    const scanButton =
        document.getElementById("scanButton");

    const clearButton =
        document.getElementById("clearButton");

    const statusText =
        document.getElementById("statusText");

    const riskScore =
        document.getElementById("riskScore");

    const riskProgress =
        document.getElementById("riskProgress");

    const riskLabel =
        document.getElementById("riskLabel");

    const findings =
        document.getElementById("findings");

    const httpsCheck =
        document.getElementById("httpsCheck");

    const httpsText =
        document.getElementById("httpsText");

    const domainCheck =
        document.getElementById("domainCheck");

    const domainText =
        document.getElementById("domainText");

    const patternCheck =
        document.getElementById("patternCheck");

    const patternText =
        document.getElementById("patternText");

    const lengthCheck =
        document.getElementById("lengthCheck");

    const lengthText =
        document.getElementById("lengthText");


    // =====================================================
    // SCAN BUTTON
    // =====================================================

    scanButton.addEventListener("click", () => {

        const rawUrl =
            urlInput.value.trim();

        if (!rawUrl) {

            showInputError(
                "Please enter a URL."
            );

            return;
        }


        scanUrl(rawUrl);

    });


    // =====================================================
    // ENTER KEY
    // =====================================================

    urlInput.addEventListener("keydown", (event) => {

        if (event.key === "Enter") {

            scanButton.click();

        }

    });


    // =====================================================
    // CLEAR BUTTON
    // =====================================================

    clearButton.addEventListener("click", () => {

        resetScanner();

    });


    // =====================================================
    // SCAN URL
    // =====================================================

    function scanUrl(rawUrl) {

        statusText.textContent =
            "ANALYZING URL...";

        riskLabel.textContent =
            "SCANNING";

        findings.innerHTML = `
            <div class="empty-finding">
                <span>◈</span>
                <p>Analyzing URL security characteristics...</p>
            </div>
        `;


        setTimeout(() => {

            const result =
                analyzeUrl(rawUrl);

            displayResult(result);

        }, 500);

    }


    // =====================================================
    // URL ANALYSIS
    // =====================================================

    function analyzeUrl(rawUrl) {

        let url;

        let validUrl = true;

        try {

            let preparedUrl =
                rawUrl;

            if (
                !preparedUrl.match(
                    /^[a-zA-Z][a-zA-Z\d+\-.]*:\/\//
                )
            ) {

                preparedUrl =
                    "https://" + preparedUrl;

            }

            url =
                new URL(preparedUrl);

        } catch (error) {

            validUrl = false;

        }


        if (!validUrl) {

            return {
                valid: false,
                score: 100,
                label: "INVALID URL",
                https: false,
                domain: false,
                suspicious: true,
                longUrl: false,
                findings: [
                    {
                        title: "Invalid URL",
                        message:
                            "The entered value does not appear to be a valid website address."
                    }
                ]
            };

        }


        const hostname =
            url.hostname.toLowerCase();

        const fullUrl =
            url.href;

        let score = 0;

        const resultFindings = [];


        // =================================================
        // HTTPS
        // =================================================

        const usesHttps =
            url.protocol === "https:";

        if (!usesHttps) {

            score += 25;

            resultFindings.push({
                title: "HTTPS Not Detected",
                message:
                    "The URL does not use HTTPS. Treat the connection with caution."
            });

        }


        // =================================================
        // DOMAIN
        // =================================================

        const domainValid =
            isValidDomain(hostname);

        if (!domainValid) {

            score += 25;

            resultFindings.push({
                title: "Unusual Domain Format",
                message:
                    "The hostname has an unusual structure and should be checked carefully."
            });

        }


        // =================================================
        // SUSPICIOUS PATTERNS
        // =================================================

        const suspiciousPatterns =
            detectSuspiciousPatterns(
                hostname,
                fullUrl
            );

        if (suspiciousPatterns.length > 0) {

            score +=
                Math.min(
                    suspiciousPatterns.length * 15,
                    45
                );

            suspiciousPatterns.forEach(pattern => {

                resultFindings.push({
                    title: "Suspicious Pattern",
                    message: pattern
                });

            });

        }


        // =================================================
        // URL LENGTH
        // =================================================

        const isLongUrl =
            fullUrl.length > 120;

        if (isLongUrl) {

            score += 10;

            resultFindings.push({
                title: "Long URL",
                message:
                    "The URL is unusually long. Inspect its parameters and destination carefully."
            });

        }


        // Keep score within 0-100
        score =
            Math.max(
                0,
                Math.min(
                    score,
                    100
                )
            );


        // =================================================
        // RISK LEVEL
        // =================================================

        let label;

        if (score >= 70) {

            label = "HIGH RISK";

        } else if (score >= 40) {

            label = "SUSPICIOUS";

        } else {

            label = "LOW RISK";

        }


        // =================================================
        // SAFE RESULT
        // =================================================

        if (resultFindings.length === 0) {

            resultFindings.push({
                title: "No Obvious Warning Signs",
                message:
                    "No obvious suspicious characteristics were detected by this basic analysis."
            });

        }


        return {

            valid: true,

            score: score,

            label: label,

            https: usesHttps,

            domain: domainValid,

            suspicious:
                suspiciousPatterns.length > 0,

            longUrl:
                isLongUrl,

            findings:
                resultFindings

        };

    }


    // =====================================================
    // DOMAIN VALIDATION
    // =====================================================

    function isValidDomain(hostname) {

        if (!hostname) {

            return false;

        }


        if (
            hostname === "localhost" ||
            /^[\d.]+$/.test(hostname)
        ) {

            return false;

        }


        const domainPattern =
            /^(?=.{1,253}$)([a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,}$/;


        return domainPattern.test(
            hostname
        );

    }


    // =====================================================
    // SUSPICIOUS PATTERN DETECTION
    // =====================================================

    function detectSuspiciousPatterns(
        hostname,
        fullUrl
    ) {

        const warnings = [];


        // Very long hostname
        if (hostname.length > 60) {

            warnings.push(
                "The hostname is unusually long."
            );

        }


        // Excessive subdomains
        const subdomainCount =
            hostname.split(".").length - 2;

        if (subdomainCount >= 3) {

            warnings.push(
                "The URL contains multiple subdomain levels."
            );

        }


        // IP address
        if (
            /^\d{1,3}(\.\d{1,3}){3}$/.test(
                hostname
            )
        ) {

            warnings.push(
                "The URL uses an IP address instead of a normal domain name."
            );

        }


        // @ symbol
        if (fullUrl.includes("@")) {

            warnings.push(
                "The URL contains an @ symbol, which can sometimes be used in deceptive URLs."
            );

        }


        // Suspicious keywords
        const suspiciousWords = [
            "login",
            "verify",
            "verification",
            "account",
            "secure",
            "update",
            "password",
            "signin",
            "confirm"
        ];


        const lowerUrl =
            fullUrl.toLowerCase();


        let keywordFound = false;


        suspiciousWords.forEach(word => {

            if (
                lowerUrl.includes(word)
            ) {

                keywordFound = true;

            }

        });


        if (keywordFound) {

            warnings.push(
                "The URL contains security-sensitive keywords such as login, verify or account."
            );

        }


        // Punycode
        if (
            hostname.includes(
                "xn--"
            )
        ) {

            warnings.push(
                "The domain contains punycode characters. Verify the domain carefully."
            );

        }


        // Excessive hyphens
        const hyphenCount =
            (
                hostname.match(
                    /-/g
                ) || []
            ).length;

        if (hyphenCount >= 4) {

            warnings.push(
                "The domain contains an unusually high number of hyphens."
            );

        }


        // Excessive query parameters
        const queryCount =
            (
                fullUrl.match(
                    /[?&]/g
                ) || []
            ).length;

        if (queryCount >= 8) {

            warnings.push(
                "The URL contains many query parameters."
            );

        }


        return [
            ...new Set(warnings)
        ];

    }


    // =====================================================
    // DISPLAY RESULT
    // =====================================================

    function displayResult(result) {

        if (!result.valid) {

            statusText.textContent =
                "INVALID URL";

        } else {

            statusText.textContent =
                "SCAN COMPLETE";

        }


        riskScore.textContent =
            `${result.score} / 100`;

        riskProgress.style.width =
            `${result.score}%`;

        riskLabel.textContent =
            result.label;


        // HTTPS
        if (result.https) {

            httpsCheck.textContent =
                "✓";

            httpsText.textContent =
                "HTTPS detected";

        } else {

            httpsCheck.textContent =
                "!";

            httpsText.textContent =
                "HTTPS not detected";

        }


        // DOMAIN
        if (result.domain) {

            domainCheck.textContent =
                "✓";

            domainText.textContent =
                "Valid domain format";

        } else {

            domainCheck.textContent =
                "!";

            domainText.textContent =
                "Check domain structure";

        }


        // PATTERNS
        if (result.suspicious) {

            patternCheck.textContent =
                "!";

            patternText.textContent =
                "Suspicious patterns found";

        } else {

            patternCheck.textContent =
                "✓";

            patternText.textContent =
                "No obvious patterns found";

        }


        // LENGTH
        if (result.longUrl) {

            lengthCheck.textContent =
                "!";

            lengthText.textContent =
                "Long URL detected";

        } else {

            lengthCheck.textContent =
                "✓";

            lengthText.textContent =
                "Normal URL length";

        }


        displayFindings(
            result.findings
        );

    }


    // =====================================================
    // FINDINGS
    // =====================================================

    function displayFindings(
        resultFindings
    ) {

        findings.innerHTML = "";


        resultFindings.forEach(
            finding => {

                const item =
                    document.createElement(
                        "div"
                    );

                item.className =
                    "finding-item";


                const title =
                    document.createElement(
                        "strong"
                    );

                title.textContent =
                    finding.title;


                const message =
                    document.createElement(
                        "p"
                    );

                message.textContent =
                    finding.message;


                item.appendChild(title);

                item.appendChild(message);

                findings.appendChild(item);

            }
        );

    }


    // =====================================================
    // INPUT ERROR
    // =====================================================

    function showInputError(
        message
    ) {

        statusText.textContent =
            "INPUT REQUIRED";

        riskScore.textContent =
            "0 / 100";

        riskProgress.style.width =
            "0%";

        riskLabel.textContent =
            "WAITING FOR URL";


        findings.innerHTML = `
            <div class="finding-item">
                <strong>URL Required</strong>
                <p>${escapeHtml(message)}</p>
            </div>
        `;

    }


    // =====================================================
    // RESET
    // =====================================================

    function resetScanner() {

        urlInput.value = "";

        statusText.textContent =
            "WAITING FOR URL";

        riskScore.textContent =
            "0 / 100";

        riskProgress.style.width =
            "0%";

        riskLabel.textContent =
            "NOT ANALYZED";


        httpsCheck.textContent =
            "—";

        httpsText.textContent =
            "Not checked";


        domainCheck.textContent =
            "—";

        domainText.textContent =
            "Not checked";


        patternCheck.textContent =
            "—";

        patternText.textContent =
            "Not checked";


        lengthCheck.textContent =
            "—";

        lengthText.textContent =
            "Not checked";


        findings.innerHTML = `
            <div class="empty-finding">
                <span>◈</span>
                <p>
                    Enter a URL and start the scanner
                    to view security findings.
                </p>
            </div>
        `;

    }


    // =====================================================
    // HTML ESCAPE
    // =====================================================

    function escapeHtml(value) {

        return String(value)
            .replace(
                /&/g,
                "&amp;"
            )
            .replace(
                /</g,
                "&lt;"
            )
            .replace(
                />/g,
                "&gt;"
            )
            .replace(
                /"/g,
                "&quot;"
            )
            .replace(
                /'/g,
                "&#039;"
            );

    }

});