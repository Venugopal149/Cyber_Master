import random
from datetime import datetime


def run_simulation():
    events = [
        "User login activity detected",
        "Password verification completed",
        "Suspicious activity detected",
        "Security check completed",
        "System activity monitored",
        "Potential threat identified",
        "Security response activated",
        "System security verified"
    ]

    event = random.choice(events)

    if "Suspicious" in event or "threat" in event.lower():
        status = "WARNING"
    else:
        status = "SAFE"

    return {
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "event": event,
        "status": status
    }


if __name__ == "__main__":
    print("Cyber Master Security Simulation")
    print("--------------------------------")

    for i in range(5):
        result = run_simulation()

        print("Time   :", result["time"])
        print("Event  :", result["event"])
        print("Status :", result["status"])
        print()