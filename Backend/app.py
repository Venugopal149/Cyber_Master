from dashboard import get_dashboard_data

print("Cyber Master backend started")

try:
    dashboard_data = get_dashboard_data()

    print("\nCyber Master Dashboard Data")
    print("---------------------------")
    print("Total Users :", dashboard_data["total_users"])
    print("Admin Users :", dashboard_data["admin_users"])
    print("Normal Users:", dashboard_data["normal_users"])

except Exception as error:
    print("Dashboard error:", error)