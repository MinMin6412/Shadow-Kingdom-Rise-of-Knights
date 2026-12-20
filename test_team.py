from core.team_manager import TeamManager


team_manager = TeamManager()


# Test 1: Create main hero

team_manager.set_main_hero(
    "Kim",
    "warrior"
)


# Test 2: Add companions

team_manager.add_companion(
    "Guardian",
    "tanker"
)

team_manager.add_companion(
    "Luna",
    "mage"
)


# Test 3: Display player team

print("\n=== PLAYER TEAM ===")

for member in team_manager.player_team:

    print(
        member["name"],
        "-",
        member["class_type"].upper()
    )


# Test 4: Generate enemy team

team_manager.generate_enemy_team()

print("\n=== ENEMY TEAM ===")

for member in team_manager.enemy_team:

    print(
        member["name"],
        "-",
        member["class_type"].upper()
    )


# Test 5: Automated checks

assert len(team_manager.player_team) == 3

assert len(team_manager.enemy_team) == 3

assert team_manager.is_team_ready()

assert not team_manager.add_companion(
    "Extra Hero",
    "assassin"
)

assert not team_manager.remove_companion(0)


print("\nTEAM FORMATION TEST PASSED!")