/* =========================================================
   CYBER MASTER - FILE SECURITY ANALYZER
   SHA-256 FILE HASHING
   ========================================================= */

document.addEventListener("DOMContentLoaded", () => {

    // -----------------------------------------------------
    // ELEMENTS
    // -----------------------------------------------------

    const fileInput = document.getElementById("fileInput");
    const selectFileButton = document.getElementById("selectFileButton");
    const dropZone = document.getElementById("dropZone");

    const selectedFile = document.getElementById("selectedFile");

    const fileName = document.getElementById("fileName");
    const fileSize = document.getElementById("fileSize");
    const fileType = document.getElementById("fileType");

    const hashButton = document.getElementById("hashButton");

    const statusText = document.getElementById("statusText");
    const hashValue = document.getElementById("hashValue");

    const copyHashButton = document.getElementById("copyHashButton");

    const officialHashInput =
        document.getElementById("officialHashInput");

    const compareHashButton =
        document.getElementById("compareHashButton");

    const integrityStatus =
        document.getElementById("integrityStatus");

    const integrityMessage =
        document.getElementById("integrityMessage");


    // -----------------------------------------------------
    // VARIABLES
    // -----------------------------------------------------

    let currentFile = null;
    let currentHash = "";


    // -----------------------------------------------------
    // SELECT FILE BUTTON
    // -----------------------------------------------------

    selectFileButton.addEventListener("click", (event) => {

        event.stopPropagation();

        fileInput.click();

    });


    // -----------------------------------------------------
    // DROP ZONE CLICK
    // -----------------------------------------------------

    dropZone.addEventListener("click", () => {

        fileInput.click();

    });


    // -----------------------------------------------------
    // FILE INPUT
    // -----------------------------------------------------

    fileInput.addEventListener("change", (event) => {

        const file = event.target.files[0];

        if (file) {

            handleFile(file);

        }

    });


    // -----------------------------------------------------
    // DRAG OVER
    // -----------------------------------------------------

    dropZone.addEventListener("dragover", (event) => {

        event.preventDefault();

        dropZone.classList.add("drag-active");

    });


    // -----------------------------------------------------
    // DRAG LEAVE
    // -----------------------------------------------------

    dropZone.addEventListener("dragleave", () => {

        dropZone.classList.remove("drag-active");

    });


    // -----------------------------------------------------
    // DROP FILE
    // -----------------------------------------------------

    dropZone.addEventListener("drop", (event) => {

        event.preventDefault();

        dropZone.classList.remove("drag-active");

        const file = event.dataTransfer.files[0];

        if (file) {

            handleFile(file);

        }

    });


    // -----------------------------------------------------
    // HANDLE FILE
    // -----------------------------------------------------

    function handleFile(file) {

        currentFile = file;

        currentHash = "";

        selectedFile.textContent =
            file.name;

        fileName.textContent =
            file.name;

        fileSize.textContent =
            formatFileSize(file.size);

        fileType.textContent =
            file.type || "Unknown";

        hashButton.disabled = false;

        copyHashButton.disabled = true;

        compareHashButton.disabled = true;

        hashValue.textContent =
            "Ready for SHA-256 analysis...";

        statusText.textContent =
            "FILE READY";

        integrityStatus.textContent =
            "READY FOR ANALYSIS";

        integrityMessage.textContent =
            "Click CALCULATE SHA-256 to generate the file hash.";

    }


    // -----------------------------------------------------
    // CALCULATE SHA-256
    // -----------------------------------------------------

    hashButton.addEventListener("click", async () => {

        if (!currentFile) {

            statusText.textContent =
                "NO FILE SELECTED";

            return;

        }


        try {

            hashButton.disabled = true;

            statusText.textContent =
                "ANALYZING FILE...";

            integrityStatus.textContent =
                "CALCULATING";

            integrityMessage.textContent =
                "Generating SHA-256 cryptographic hash...";

            hashValue.textContent =
                "Processing...";


            // Read file
            const buffer =
                await currentFile.arrayBuffer();


            // Use browser Web Crypto API
            const hashBuffer =
                await crypto.subtle.digest(
                    "SHA-256",
                    buffer
                );


            // Convert hash to hexadecimal
            const hashArray =
                Array.from(
                    new Uint8Array(hashBuffer)
                );


            const hashHex =
                hashArray
                    .map(
                        byte =>
                            byte
                                .toString(16)
                                .padStart(2, "0")
                    )
                    .join("");


            currentHash = hashHex;


            // -------------------------------------------------
            // DISPLAY RESULT
            // -------------------------------------------------

            hashValue.textContent =
                currentHash;

            statusText.textContent =
                "ANALYSIS COMPLETE";

            integrityStatus.textContent =
                "HASH GENERATED";

            integrityMessage.textContent =
                "SHA-256 hash generated successfully. Save this hash if you need to verify the file later.";

            copyHashButton.disabled = false;

            compareHashButton.disabled =
                !officialHashInput.value.trim();


        } catch (error) {

            console.error(
                "SHA-256 error:",
                error
            );

            statusText.textContent =
                "ANALYSIS FAILED";

            integrityStatus.textContent =
                "ERROR";

            integrityMessage.textContent =
                "Unable to calculate the SHA-256 hash.";

            hashValue.textContent =
                "Hash generation failed.";

        } finally {

            hashButton.disabled = false;

        }

    });


    // -----------------------------------------------------
    // COMPARE WITH OFFICIAL SHA-256 HASH
    // -----------------------------------------------------

    officialHashInput.addEventListener("input", () => {

        compareHashButton.disabled =
            !currentHash || !officialHashInput.value.trim();

    });

    compareHashButton.addEventListener("click", () => {

        const officialHash = officialHashInput.value
            .replace(/\s/g, "")
            .toLowerCase();

        if (!/^[a-f0-9]{64}$/.test(officialHash)) {

            integrityStatus.textContent =
                "INVALID OFFICIAL HASH";

            integrityMessage.textContent =
                "Paste a valid 64-character SHA-256 hash from the official download source.";

            return;

        }

        if (officialHash === currentHash) {

            integrityStatus.textContent =
                "VERIFIED - HASHES MATCH";

            integrityMessage.textContent =
                "The selected file matches the official SHA-256 hash.";

        } else {

            integrityStatus.textContent =
                "WARNING - HASH MISMATCH";

            integrityMessage.textContent =
                "The hashes do not match. Do not use the file until you confirm its source.";

        }

    });


    // -----------------------------------------------------
    // COPY HASH
    // -----------------------------------------------------

    copyHashButton.addEventListener("click", async () => {

        if (!currentHash) {

            return;

        }


        try {

            await navigator.clipboard.writeText(
                currentHash
            );

            copyHashButton.textContent =
                "COPIED";

            setTimeout(() => {

                copyHashButton.textContent =
                    "COPY";

            }, 1500);


        } catch (error) {

            console.error(
                "Copy error:",
                error
            );

            copyHashButton.textContent =
                "FAILED";

            setTimeout(() => {

                copyHashButton.textContent =
                    "COPY";

            }, 1500);

        }

    });


    // -----------------------------------------------------
    // FORMAT FILE SIZE
    // -----------------------------------------------------

    function formatFileSize(bytes) {

        if (bytes === 0) {

            return "0 Bytes";

        }


        const units = [
            "Bytes",
            "KB",
            "MB",
            "GB",
            "TB"
        ];


        const index =
            Math.floor(
                Math.log(bytes) /
                Math.log(1024)
            );


        const size =
            bytes /
            Math.pow(1024, index);


        return (
            size.toFixed(2) +
            " " +
            units[index]
        );

    }


    // -----------------------------------------------------
    // INITIAL STATUS
    // -----------------------------------------------------

    statusText.textContent =
        "WAITING FOR FILE";

    integrityStatus.textContent =
        "NOT ANALYZED";

});
