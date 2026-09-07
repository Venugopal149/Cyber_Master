/* =========================================================
   CYBER MASTER - CERTIFICATE
   ========================================================= */


/* ---------------------------------------------------------
   STUDENT NAME
   --------------------------------------------------------- */

function loadStudentName() {

    const possibleNames = [
        "username",
        "userName",
        "name",
        "user_name",
        "loggedInUser"
    ];

    let studentName = null;

    for (const key of possibleNames) {

        const value = localStorage.getItem(key);

        if (!value) {
            continue;
        }

        try {

            const parsed = JSON.parse(value);

            if (typeof parsed === "string") {
                studentName = parsed;
            }
            else if (parsed && parsed.username) {
                studentName = parsed.username;
            }
            else if (parsed && parsed.name) {
                studentName = parsed.name;
            }

        } catch {

            studentName = value;
        }

        if (studentName) {
            break;
        }
    }


    if (studentName) {
        document.getElementById("studentName").textContent =
            studentName.toUpperCase();
    }
}


/* ---------------------------------------------------------
   DATE
   --------------------------------------------------------- */

function loadCompletionDate() {

    const dateElement =
        document.getElementById("completionDate");

    const savedDate =
        localStorage.getItem("cyberMasterCompletionDate");

    if (savedDate) {

        dateElement.textContent =
            savedDate;

        return;
    }


    const today = new Date();

    const formattedDate =
        today.toLocaleDateString("en-US", {
            year: "numeric",
            month: "long",
            day: "numeric"
        });

    dateElement.textContent =
        formattedDate;
}


/* ---------------------------------------------------------
   CERTIFICATE ID
   --------------------------------------------------------- */

function generateCertificateId() {

    let certificateId =
        localStorage.getItem("cyberMasterCertificateId");


    if (!certificateId) {

        const year =
            new Date().getFullYear();

        const randomNumber =
            Math.floor(100000 + Math.random() * 900000);

        certificateId =
            `CM-${year}-${randomNumber}`;

        localStorage.setItem(
            "cyberMasterCertificateId",
            certificateId
        );
    }


    document.getElementById("certificateId")
        .textContent = certificateId;
}


/* ---------------------------------------------------------
   MODULES AND SCORE
   --------------------------------------------------------- */

function loadCertificateData() {

    const modules =
        localStorage.getItem(
            "cyberMasterModulesCompleted"
        );

    const score =
        localStorage.getItem(
            "cyberMasterSecurityScore"
        );


    document.getElementById(
        "modulesCompleted"
    ).textContent = modules || "20";


    document.getElementById(
        "securityScore"
    ).textContent = score || "87";
}


/* ---------------------------------------------------------
   DOWNLOAD
   --------------------------------------------------------- */

function downloadCertificate() {

    window.print();
}


/* ---------------------------------------------------------
   VERIFY
   --------------------------------------------------------- */

function verifyCertificate() {

    const certificateId =
        document.getElementById(
            "certificateId"
        ).textContent;


    const status =
        document.getElementById(
            "certificateStatus"
        );


    status.textContent =
        "✓ Certificate ID " +
        certificateId +
        " is ready for verification.";
}


/* ---------------------------------------------------------
   BUTTONS
   --------------------------------------------------------- */

document.addEventListener(
    "DOMContentLoaded",
    function () {

        loadStudentName();

        loadCompletionDate();

        generateCertificateId();

        loadCertificateData();


        document.getElementById(
            "downloadBtn"
        ).addEventListener(
            "click",
            downloadCertificate
        );


        document.getElementById(
            "verifyBtn"
        ).addEventListener(
            "click",
            verifyCertificate
        );

    }
);