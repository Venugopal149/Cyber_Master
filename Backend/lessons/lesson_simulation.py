SIMULATIONS = {
    1: {
        "title": "Phishing Awareness",
        "question": "You receive an urgent email asking you to click a link to prevent your account from being closed. What should you do?",
        "options": [
            "Click the link immediately",
            "Reply with your password",
            "Visit the official website directly and verify the message",
            "Forward the email to everyone"
        ],
        "correct_answer": 2
    },

    2: {
        "title": "Password Security",
        "question": "Which is the safest password practice?",
        "options": [
            "Use the same password everywhere",
            "Use a strong, unique password for each account",
            "Use your birthday as a password",
            "Share your password with friends"
        ],
        "correct_answer": 1
    },

    3: {
        "title": "Social Engineering Awareness",
        "question": "Someone claiming to be a support employee asks for your password. What should you do?",
        "options": [
            "Give them the password",
            "Ask them to verify their identity through an official channel",
            "Send your password by email",
            "Ignore all security procedures"
        ],
        "correct_answer": 1
    },

    4: {
        "title": "Malware Awareness",
        "question": "What is a safe response to a suspicious file attachment?",
        "options": [
            "Open it immediately",
            "Download it on every device",
            "Avoid opening it and verify the source",
            "Send it to friends"
        ],
        "correct_answer": 2
    },

    5: {
        "title": "Network Security",
        "question": "What is a good practice when using public Wi-Fi?",
        "options": [
            "Share sensitive information freely",
            "Use trusted connections and avoid sensitive activity on unknown networks",
            "Disable all security settings",
            "Share your account credentials"
        ],
        "correct_answer": 1
    },

    6: {
        "title": "Web Security",
        "question": "What should you check before entering sensitive information on a website?",
        "options": [
            "Only the website color",
            "The website address and whether the connection is secure",
            "The number of images",
            "The font style"
        ],
        "correct_answer": 1
    },

    7: {
        "title": "Cryptography",
        "question": "What is encryption mainly used for?",
        "options": [
            "Making information unreadable to unauthorized people",
            "Deleting all files",
            "Increasing screen brightness",
            "Removing passwords"
        ],
        "correct_answer": 0
    },

    8: {
        "title": "Data Privacy",
        "question": "Which is a good data privacy practice?",
        "options": [
            "Share personal information publicly",
            "Give personal information to unknown websites",
            "Only share necessary information with trusted services",
            "Post passwords online"
        ],
        "correct_answer": 2
    },

    9: {
        "title": "Incident Response",
        "question": "What should you do when you notice a possible security incident?",
        "options": [
            "Ignore it",
            "Report it through the appropriate security process",
            "Delete all evidence immediately",
            "Share the incident publicly"
        ],
        "correct_answer": 1
    },

    10: {
        "title": "Cybersecurity Best Practices",
        "question": "Which combination represents good cybersecurity habits?",
        "options": [
            "Strong passwords, updates, MFA, and caution with links",
            "One password for every account",
            "Ignoring software updates",
            "Sharing account credentials"
        ],
        "correct_answer": 0
    }
}


def get_simulation(lesson_id):
    return SIMULATIONS.get(lesson_id)


def check_answer(lesson_id, answer):
    simulation = get_simulation(lesson_id)

    if not simulation:
        return {
            "success": False,
            "message": "Simulation not found"
        }

    try:
        answer = int(answer)
    except (TypeError, ValueError):
        return {
            "success": False,
            "message": "Invalid answer"
        }

    correct = answer == simulation["correct_answer"]

    return {
        "success": True,
        "correct": correct,
        "score": 100 if correct else 0,
        "message": "Correct answer!" if correct else "Incorrect answer. Try again."
    }