# password_security.py

import re
import math


COMMON_PASSWORDS = {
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
    "login",
}


def calculate_entropy(password):
    """
    Estimate password entropy in bits.
    This is an estimate based on the character pool.
    """

    if not password:
        return 0.0

    pool_size = 0

    if re.search(r"[a-z]", password):
        pool_size += 26

    if re.search(r"[A-Z]", password):
        pool_size += 26

    if re.search(r"\d", password):
        pool_size += 10

    if re.search(r"[^a-zA-Z0-9]", password):
        pool_size += 32

    if pool_size == 0:
        return 0.0

    entropy = len(password) * math.log2(pool_size)

    return round(entropy, 2)


def check_common_password(password):
    """
    Check whether the password is in the common-password list.
    """

    return password.lower() in COMMON_PASSWORDS


def check_sequential_characters(password):
    """
    Detect simple sequential patterns such as:
    1234, 4567, abcd, qwer
    """

    password_lower = password.lower()

    sequences = [
        "0123456789",
        "1234567890",
        "abcdefghijklmnopqrstuvwxyz",
        "zyxwvutsrqponmlkjihgfedcba",
        "qwertyuiop",
        "asdfghjkl",
        "zxcvbnm",
    ]

    for sequence in sequences:
        for length in range(4, 6):
            for i in range(len(sequence) - length + 1):
                pattern = sequence[i:i + length]

                if pattern in password_lower:
                    return True

    return False


def check_repeated_characters(password):
    """
    Detect repeated characters such as:
    aaaa, 1111, ****
    """

    return bool(re.search(r"(.)\1{3,}", password))


def analyze_password(password):
    """
    Analyze password strength.

    Returns a dictionary that can later be used
    directly by the Cyber Master frontend/API.
    """

    if password is None:
        password = ""

    if not isinstance(password, str):
        password = str(password)

    length = len(password)

    has_lowercase = bool(re.search(r"[a-z]", password))
    has_uppercase = bool(re.search(r"[A-Z]", password))
    has_digit = bool(re.search(r"\d", password))
    has_special = bool(re.search(r"[^a-zA-Z0-9]", password))

    common_password = check_common_password(password)
    sequential = check_sequential_characters(password)
    repeated = check_repeated_characters(password)

    score = 0
    suggestions = []

    # -------------------------------------------------
    # Length score
    # -------------------------------------------------

    if length >= 12:
        score += 25
    elif length >= 10:
        score += 20
    elif length >= 8:
        score += 15
    elif length >= 6:
        score += 8
    else:
        score += 0
        suggestions.append("Use a longer password.")

    # -------------------------------------------------
    # Character diversity
    # -------------------------------------------------

    if has_lowercase:
        score += 15
    else:
        suggestions.append("Add lowercase letters.")

    if has_uppercase:
        score += 15
    else:
        suggestions.append("Add uppercase letters.")

    if has_digit:
        score += 15
    else:
        suggestions.append("Add numbers.")

    if has_special:
        score += 15
    else:
        suggestions.append("Add special characters such as !, @, # or $.")

    # -------------------------------------------------
    # Common password penalty
    # -------------------------------------------------

    if common_password:
        score -= 40
        suggestions.append("Avoid common passwords.")

    # -------------------------------------------------
    # Sequential pattern penalty
    # -------------------------------------------------

    if sequential:
        score -= 15
        suggestions.append("Avoid sequential characters such as 1234 or abcd.")

    # -------------------------------------------------
    # Repeated character penalty
    # -------------------------------------------------

    if repeated:
        score -= 10
        suggestions.append("Avoid repeating the same character multiple times.")

    # -------------------------------------------------
    # Keep score between 0 and 100
    # -------------------------------------------------

    score = max(0, min(score, 100))

    # -------------------------------------------------
    # Strength classification
    # -------------------------------------------------

    if common_password:
        strength = "Very Weak"
    elif score < 30:
        strength = "Very Weak"
    elif score < 50:
        strength = "Weak"
    elif score < 70:
        strength = "Moderate"
    elif score < 85:
        strength = "Strong"
    else:
        strength = "Very Strong"

    # -------------------------------------------------
    # Entropy
    # -------------------------------------------------

    entropy = calculate_entropy(password)

    # -------------------------------------------------
    # Final recommendation
    # -------------------------------------------------

    if score >= 85:
        recommendation = "Excellent password strength."
    elif score >= 70:
        recommendation = "Good password. A few improvements can make it stronger."
    elif score >= 50:
        recommendation = "Moderate password. Consider improving its length and complexity."
    else:
        recommendation = "Weak password. Create a longer and more complex password."

    return {
        "length": length,
        "score": score,
        "strength": strength,
        "entropy": entropy,
        "has_lowercase": has_lowercase,
        "has_uppercase": has_uppercase,
        "has_digit": has_digit,
        "has_special": has_special,
        "common_password": common_password,
        "sequential_pattern": sequential,
        "repeated_characters": repeated,
        "suggestions": suggestions,
        "recommendation": recommendation,
    }


def print_analysis(result):
    """
    Display analysis in a readable terminal format.
    """

    print("\nCyber Master - Password Security Analyzer")
    print("-----------------------------------------")

    print("Password Length :", result["length"])
    print("Security Score  :", result["score"], "/ 100")
    print("Strength        :", result["strength"])
    print("Entropy         :", result["entropy"], "bits")

    print("\nCharacter Analysis")
    print("------------------")
    print("Lowercase       :", result["has_lowercase"])
    print("Uppercase       :", result["has_uppercase"])
    print("Numbers         :", result["has_digit"])
    print("Special chars   :", result["has_special"])

    print("\nPattern Analysis")
    print("----------------")
    print("Common password :", result["common_password"])
    print("Sequential      :", result["sequential_pattern"])
    print("Repeated chars  :", result["repeated_characters"])

    print("\nRecommendation")
    print("--------------")
    print(result["recommendation"])

    if result["suggestions"]:
        print("\nSuggestions")
        print("-----------")

        for suggestion in result["suggestions"]:
            print("- " + suggestion)


# -----------------------------------------------------
# Test section
# -----------------------------------------------------

if __name__ == "__main__":

    print("Cyber Master Password Security Analyzer")
    print("---------------------------------------")

    password = input("Enter a password to analyze: ")

    result = analyze_password(password)

    print_analysis(result)