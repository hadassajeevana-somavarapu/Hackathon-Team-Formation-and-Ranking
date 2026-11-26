# Hackathon Team Formation and Ranking
# Validates team compositions and sizes, aggregates round-wise scores,
# computes overall team scores, and resolves ties using predefined rules.

MIN_TEAM_SIZE = 2
MAX_TEAM_SIZE = 4


def validate_teams(teams, student_scores, min_size=MIN_TEAM_SIZE, max_size=MAX_TEAM_SIZE):
    """
    teams: dict mapping team_name -> list of student names/IDs
    student_scores: dict mapping student_name -> list of individual assessment/qualifier scores
    Validates team size bounds, non-empty names, known students, and no duplicate members.
    """
    if not (1 <= min_size <= max_size):
        raise ValueError("Invalid team size bounds: min_size must be >= 1 and <= max_size.")

    seen_members = set()
    validated_teams = {}

    for raw_team_name, members in teams.items():
        team_name = raw_team_name.strip().title()
        if not team_name:
            raise ValueError("Team name cannot be empty.")
        if team_name in validated_teams:
            raise ValueError(f"Duplicate team name '{team_name}'.")

        cleaned_members = []
        for m in members:
            member_name = m.strip().title()
            if not member_name:
                raise ValueError(f"Team '{team_name}' contains an empty member name.")
            if member_name not in student_scores:
                raise ValueError(f"Member '{member_name}' in team '{team_name}' has no recorded student scores.")
            if member_name in seen_members:
                raise ValueError(f"Duplicate student assignment: '{member_name}' belongs to multiple teams.")
            seen_members.add(member_name)
            cleaned_members.append(member_name)

        if not (min_size <= len(cleaned_members) <= max_size):
            raise ValueError(
                f"Team '{team_name}' has {len(cleaned_members)} members; "
                f"allowed team size is {min_size} to {max_size}."
            )

        validated_teams[team_name] = cleaned_members

    return validated_teams


def rank_hackathon_teams(
    teams,
    student_scores,
    round_scores,
    min_size=MIN_TEAM_SIZE,
    max_size=MAX_TEAM_SIZE,
):
    """
    round_scores: dict mapping team_name -> list of round scores (e.g., [Round 1, Round 2, Final])
    Tie-break order (after Total Score descending):
      1. Final / last round score (descending)
      2. Average individual member score (descending)
      3. Team size (ascending - smaller team wins tie)
      4. Team name (ascending - alphabetical fallback)
    """
    valid_teams = validate_teams(teams, student_scores, min_size=min_size, max_size=max_size)
    normalized_rounds = {k.strip().title(): [float(x) for x in v] for k, v in round_scores.items()}

    team_summaries = []
    for team_name, members in valid_teams.items():
        if team_name not in normalized_rounds or not normalized_rounds[team_name]:
            raise ValueError(f"Round scores missing for team '{team_name}'.")

        rounds = normalized_rounds[team_name]
        if any(r < 0 for r in rounds):
            raise ValueError(f"Team '{team_name}' cannot have negative round scores.")

        member_avgs = [
            (sum(student_scores[m]) / len(student_scores[m])) if student_scores[m] else 0.0
            for m in members
        ]
        avg_member_score = sum(member_avgs) / len(member_avgs)
        total_round_score = sum(rounds)
        final_round_score = rounds[-1]

        team_summaries.append({
            "team_name": team_name,
            "members": members,
            "team_size": len(members),
            "avg_member_score": avg_member_score,
            "rounds": rounds,
            "final_round_score": final_round_score,
            "total_score": total_round_score,
        })

    ranked = sorted(
        team_summaries,
        key=lambda t: (
            -t["total_score"],
            -t["final_round_score"],
            -t["avg_member_score"],
            t["team_size"],
            t["team_name"],
        ),
    )

    for idx, entry in enumerate(ranked, start=1):
        entry["rank"] = idx

    return ranked


def print_hackathon_leaderboard(ranked_teams):
    print("\n" + "=" * 86)
    print("HACKATHON TEAM STANDINGS & TIE-BREAKER SUMMARY")
    print("=" * 86)
    print(
        f"{'Rank':<4} | {'Team':<18} | {'Size':>4} | {'AvgInd':>6} | "
        f"{'FinalRd':>7} | {'Total':>7} | {'Members'}"
    )
    print("-" * 86)

    for t in ranked_teams:
        members_str = ", ".join(t["members"])
        rounds_str = ", ".join(f"{r:.1f}" for r in t["rounds"])
        print(
            f"{t['rank']:<4} | {t['team_name']:<18} | {t['team_size']:>4} | "
            f"{t['avg_member_score']:>6.2f} | {t['final_round_score']:>7.2f} | "
            f"{t['total_score']:>7.2f} | {members_str}"
        )
        print(f"       Rounds: [{rounds_str}]")

    print("=" * 86)


def main():
    print("Hackathon Team Formation and Ranking System")
    min_size = int(input(f"Enter minimum team size (default {MIN_TEAM_SIZE}): ") or MIN_TEAM_SIZE)
    max_size = int(input(f"Enter maximum team size (default {MAX_TEAM_SIZE}): ") or MAX_TEAM_SIZE)

    num_students = int(input("\nEnter total number of participating students: "))
    num_qualifiers = int(input("Enter number of individual pre-hackathon scores per student: "))

    student_scores = {}
    for i in range(1, num_students + 1):
        name = input(f"\nStudent #{i} name: ").strip().title()
        scores = []
        for q in range(1, num_qualifiers + 1):
            s = float(input(f"  Score #{q} for {name}: "))
            scores.append(s)
        student_scores[name] = scores

    num_teams = int(input("\nEnter number of teams formed: "))
    num_rounds = int(input("Enter number of hackathon rounds: "))

    teams = {}
    round_scores = {}
    for t in range(1, num_teams + 1):
        print(f"\n--- Team #{t} ---")
        t_name = input("Team name: ").strip()
        size = int(input(f"Number of members in {t_name}: "))
        members = []
        for m in range(1, size + 1):
            m_name = input(f"  Member #{m} name: ").strip()
            members.append(m_name)

        r_scores = []
        for r in range(1, num_rounds + 1):
            r_val = float(input(f"  Round {r} score for {t_name}: "))
            r_scores.append(r_val)

        teams[t_name] = members
        round_scores[t_name] = r_scores

    try:
        ranked_teams = rank_hackathon_teams(
            teams=teams,
            student_scores=student_scores,
            round_scores=round_scores,
            min_size=min_size,
            max_size=max_size,
        )
        print_hackathon_leaderboard(ranked_teams)
    except ValueError as err:
        print(f"\nValidation Error: {err}")


if __name__ == "__main__":
    main()
