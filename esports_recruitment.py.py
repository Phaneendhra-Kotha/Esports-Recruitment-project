import csv
import json
import os

DATA_FILE = "players.json"
EXPORT_FILE = "players_export.csv"
STATUSES = ["Available", "Shortlisted", "Recruited", "Rejected"]


def load_players():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r") as f:
        return json.load(f)


def save_players(players):
    with open(DATA_FILE, "w") as f:
        json.dump(players, f, indent=4)


def next_id(players):
    return max((p["id"] for p in players), default=0) + 1


def calculate_score(kda, win_rate, experience):
    """Score out of 100: KDA (40%), win rate (40%), experience (20%)."""
    kda_points = min(kda, 5) / 5 * 40          
    win_points = win_rate / 100 * 40           
    exp_points = min(experience, 5) / 5 * 20   
    return round(kda_points + win_points + exp_points, 1)


def ask_float(prompt, low, high):
    while True:
        try:
            value = float(input(prompt))
            if low <= value <= high:
                return value
            print(f"  Enter a number between {low} and {high}.")
        except ValueError:
            print("  Please enter a valid number.")


def ask_text(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("  This field cannot be empty.")


def print_table(players):
    if not players:
        print("\nNo players found.")
        return
    print(f"\n{'ID':<4}{'Name':<15}{'Game':<14}{'Role':<12}{'Score':<8}{'Status'}")
    print("-" * 62)
    for p in players:
        print(f"{p['id']:<4}{p['name']:<15}{p['game']:<14}{p['role']:<12}"
              f"{p['score']:<8}{p['status']}")


def add_player(players):
    print("\n--- Add New Player ---")
    name = ask_text("Player name (gamer tag): ")
    game = ask_text("Game (e.g. Valorant, CS2): ")
    role = ask_text("Role (e.g. Duelist, AWPer): ")
    kda = ask_float("KDA ratio (0-10): ", 0, 10)
    win_rate = ask_float("Win rate % (0-100): ", 0, 100)
    experience = ask_float("Years of experience (0-20): ", 0, 20)

    players.append({
        "id": next_id(players),
        "name": name,
        "game": game,
        "role": role,
        "kda": kda,
        "win_rate": win_rate,
        "experience": experience,
        "score": calculate_score(kda, win_rate, experience),
        "status": "Available",
    })
    save_players(players)
    print(f"Player '{name}' added successfully!")


def search_players(players):
    print("\n--- Search Players ---")
    keyword = ask_text("Search by name, game or role: ").lower()
    results = [p for p in players
               if keyword in p["name"].lower()
               or keyword in p["game"].lower()
               or keyword in p["role"].lower()]
    print_table(results)


def top_players(players):
    print("\n--- Top Players ---")
    game = input("Filter by game (leave blank for all): ").strip().lower()
    pool = [p for p in players if not game or game in p["game"].lower()]
    ranked = sorted(pool, key=lambda p: p["score"], reverse=True)[:5]
    print_table(ranked)


def update_status(players):
    print_table(players)
    if not players:
        return
    try:
        pid = int(input("\nEnter player ID: "))
    except ValueError:
        print("Invalid ID.")
        return
    player = next((p for p in players if p["id"] == pid), None)
    if not player:
        print("Player not found.")
        return

    for i, s in enumerate(STATUSES, 1):
        print(f"  {i}. {s}")
    choice = input("Choose new status: ")
    if choice.isdigit() and 1 <= int(choice) <= len(STATUSES):
        player["status"] = STATUSES[int(choice) - 1]
        save_players(players)
        print(f"{player['name']} is now '{player['status']}'.")
    else:
        print("Invalid choice.")


def delete_player(players):
    print_table(players)
    if not players:
        return
    try:
        pid = int(input("\nEnter player ID to delete: "))
    except ValueError:
        print("Invalid ID.")
        return
    for p in players:
        if p["id"] == pid:
            players.remove(p)
            save_players(players)
            print(f"Deleted {p['name']}.")
            return
    print("Player not found.")


def show_by_status(players):
    print("\nStatuses:", ", ".join(STATUSES))
    status = ask_text("Show players with status: ").capitalize()
    print_table([p for p in players if p["status"] == status])


def export_to_csv(players):
    print("\n--- Export to CSV ---")
    print("Statuses:", ", ".join(STATUSES))
    status = input("Export only this status (leave blank for all): ").strip().capitalize()
    selected = [p for p in players if not status or p["status"] == status]

    if not selected:
        print("No players to export.")
        return

    fields = ["id", "name", "game", "role", "kda", "win_rate",
              "experience", "score", "status"]
    with open(EXPORT_FILE, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(selected)
    print(f"Exported {len(selected)} player(s) to {EXPORT_FILE}. Open it in Excel.")


def main():
    players = load_players()
    while True:
        print("\n===== ESPORTS RECRUITMENT SYSTEM =====")
        print("1. Add player")
        print("2. View all players")
        print("3. Search players")
        print("4. Top players (by score)")
        print("5. Update recruitment status")
        print("6. View players by status")
        print("7. Delete player")
        print("8. Export players to CSV")
        print("9. Exit")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            add_player(players)
        elif choice == "2":
            print_table(players)
        elif choice == "3":
            search_players(players)
        elif choice == "4":
            top_players(players)
        elif choice == "5":
            update_status(players)
        elif choice == "6":
            show_by_status(players)
        elif choice == "7":
            delete_player(players)
        elif choice == "8":
            export_to_csv(players)
        elif choice == "9":
            print("Goodbye!")
            break
        else:
            print("Invalid option, try again.")


if __name__ == "__main__":
    main()
