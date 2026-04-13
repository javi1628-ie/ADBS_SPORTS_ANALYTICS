from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


# ─────────────────────────────────────────
#  CORE ENTITIES
# ─────────────────────────────────────────

class Season(models.Model):
    year = models.PositiveIntegerField(unique=True)
    name = models.CharField(max_length=50)  # e.g. "2024-25 NBA Season"

    def __str__(self):
        return self.name

    class Meta:
        ordering = ["-year"]


class Competition(models.Model):
    """A league or tournament within a season (e.g. NBA Regular Season, Playoffs)."""
    COMPETITION_TYPES = [
        ("league", "League"),
        ("playoff", "Playoff"),
        ("cup", "Cup"),
        ("friendly", "Friendly"),
    ]
    season = models.ForeignKey(Season, on_delete=models.CASCADE, related_name="competitions")
    name = models.CharField(max_length=100)
    competition_type = models.CharField(max_length=20, choices=COMPETITION_TYPES)

    def __str__(self):
        return f"{self.name} ({self.season})"

    class Meta:
        ordering = ["season", "name"]


class Team(models.Model):
    name = models.CharField(max_length=100)
    abbreviation = models.CharField(max_length=5, blank=True)
    home_court = models.CharField(max_length=100, blank=True)
    city = models.CharField(max_length=100, blank=True)
    logo_url = models.URLField(blank=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ["name"]


class TeamSeason(models.Model):
    """Links a Team to a Season (many-to-many with attributes)."""
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name="team_seasons")
    season = models.ForeignKey(Season, on_delete=models.CASCADE, related_name="team_seasons")
    wins = models.PositiveIntegerField(default=0)
    losses = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.team} — {self.season}"

    class Meta:
        unique_together = ("team", "season")


class Player(models.Model):
    POSITIONS = [
        ("PG", "Point Guard"),
        ("SG", "Shooting Guard"),
        ("SF", "Small Forward"),
        ("PF", "Power Forward"),
        ("C",  "Center"),
    ]
    team = models.ForeignKey(Team, on_delete=models.SET_NULL, null=True, related_name="players")
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    position = models.CharField(max_length=2, choices=POSITIONS)
    jersey_number = models.PositiveIntegerField(null=True, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    nationality = models.CharField(max_length=50, blank=True)

    # Physical profile
    height_cm = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True)
    weight_kg = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True)
    wingspan_cm = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True)

    # Athletic profile
    sprint_time_sec = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    vertical_cm = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.position})"

    class Meta:
        ordering = ["last_name", "first_name"]


class PlayerTeamSeason(models.Model):
    """Tracks a player's membership in a team for a given season."""
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="player_team_seasons")
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name="player_team_seasons")
    season = models.ForeignKey(Season, on_delete=models.CASCADE, related_name="player_team_seasons")
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.player} | {self.team} | {self.season}"

    class Meta:
        unique_together = ("player", "team", "season")


# ─────────────────────────────────────────
#  GAME ENTITIES
# ─────────────────────────────────────────

class Game(models.Model):
    competition = models.ForeignKey(Competition, on_delete=models.CASCADE, related_name="games")
    home_team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name="home_games")
    away_team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name="away_games")
    date = models.DateField()
    venue = models.CharField(max_length=100, blank=True)
    phase = models.CharField(max_length=50, blank=True)  # e.g. "Round 1", "Quarterfinal"
    home_score = models.PositiveIntegerField(null=True, blank=True)
    away_score = models.PositiveIntegerField(null=True, blank=True)

    def __str__(self):
        return f"{self.home_team} vs {self.away_team} ({self.date})"

    class Meta:
        ordering = ["-date"]


class GameTeamStats(models.Model):
    """Aggregate team-level stats per game (offensive/defensive ratings, pace, etc.)."""
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="team_stats")
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name="game_stats")
    offensive_rating = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    defensive_rating = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    pace = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    turnovers = models.PositiveIntegerField(default=0)
    rebounds = models.PositiveIntegerField(default=0)
    assists = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.team} stats @ {self.game}"

    class Meta:
        unique_together = ("game", "team")


class PlayerGameStats(models.Model):
    """Individual player stats for a single game — one row per player per game."""
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="game_stats")
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="player_stats")
    minutes_played = models.PositiveIntegerField(default=0)

    # Scoring
    points = models.PositiveIntegerField(default=0)
    three_pm = models.PositiveIntegerField(default=0, verbose_name="3-Pointers Made")
    three_pa = models.PositiveIntegerField(default=0, verbose_name="3-Pointers Attempted")
    ftm = models.PositiveIntegerField(default=0, verbose_name="Free Throws Made")
    fta = models.PositiveIntegerField(default=0, verbose_name="Free Throws Attempted")

    # Other stats
    off_rebounds = models.PositiveIntegerField(default=0, verbose_name="Offensive Rebounds")
    def_rebounds = models.PositiveIntegerField(default=0, verbose_name="Defensive Rebounds")
    assists = models.PositiveIntegerField(default=0)
    steals = models.PositiveIntegerField(default=0)
    blocks = models.PositiveIntegerField(default=0)
    turnovers = models.PositiveIntegerField(default=0)
    fouls = models.PositiveIntegerField(default=0)

    @property
    def total_rebounds(self):
        return self.off_rebounds + self.def_rebounds

    @property
    def is_triple_double(self):
        """Computed — never stored. Points, rebounds, and assists all >= 10."""
        return (
            self.points >= 10
            and self.total_rebounds >= 10
            and self.assists >= 10
        )

    def __str__(self):
        return f"{self.player} @ {self.game}"

    class Meta:
        unique_together = ("player", "game")
        verbose_name = "Player Game Stats"
        verbose_name_plural = "Player Game Stats"


class ShotEvent(models.Model):
    """Individual shot attempts with zone information (advanced metric)."""
    ZONES = [
        ("paint", "Paint"),
        ("mid_range", "Mid Range"),
        ("left_corner_3", "Left Corner 3"),
        ("right_corner_3", "Right Corner 3"),
        ("above_break_3", "Above the Break 3"),
        ("backcourt", "Backcourt"),
    ]
    stat = models.ForeignKey(PlayerGameStats, on_delete=models.CASCADE, related_name="shots")
    zone = models.CharField(max_length=30, choices=ZONES)
    made = models.BooleanField()
    quarter = models.PositiveIntegerField(
        null=True, blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(4)]
    )

    def __str__(self):
        result = "Made" if self.made else "Missed"
        return f"{result} {self.zone} — {self.stat}"


# ─────────────────────────────────────────
#  LINEUP ENTITIES
# ─────────────────────────────────────────

class Lineup(models.Model):
    """A 5-man lineup used in a specific game."""
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="lineups")
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name="lineups")
    is_starter = models.BooleanField(default=False)

    def __str__(self):
        return f"Lineup — {self.team} @ {self.game}"


class LineupPlayer(models.Model):
    """Junction: which players are in a given lineup."""
    lineup = models.ForeignKey(Lineup, on_delete=models.CASCADE, related_name="lineup_players")
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="lineup_players")

    def __str__(self):
        return f"{self.player} in {self.lineup}"

    class Meta:
        unique_together = ("lineup", "player")


class LineupStats(models.Model):
    """Aggregate stats for a lineup unit (net rating, points scored, etc.)."""
    lineup = models.OneToOneField(Lineup, on_delete=models.CASCADE, related_name="stats")
    minutes = models.DecimalField(max_digits=5, decimal_places=1, default=0)
    points_scored = models.PositiveIntegerField(default=0)
    points_allowed = models.PositiveIntegerField(default=0)
    net_rating = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)

    def __str__(self):
        return f"Stats for {self.lineup}"


# ─────────────────────────────────────────
#  PRACTICE ENTITIES
# ─────────────────────────────────────────

class PracticeSession(models.Model):
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name="practices")
    season = models.ForeignKey(Season, on_delete=models.CASCADE, related_name="practices")
    date = models.DateField()
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"Practice — {self.team} on {self.date}"

    class Meta:
        ordering = ["-date"]


class PracticeAttendance(models.Model):
    """Tracks whether each player attended a session and their load/performance."""
    practice = models.ForeignKey(PracticeSession, on_delete=models.CASCADE, related_name="attendance")
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="practice_attendance")
    attended = models.BooleanField(default=True)
    load = models.PositiveIntegerField(
        null=True, blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(10)],
        help_text="Subjective load rating 1–10"
    )
    performance_rating = models.PositiveIntegerField(
        null=True, blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(10)],
        help_text="Coach rating of player performance 1–10"
    )
    # FT tracking for practice vs game comparison
    ft_made = models.PositiveIntegerField(default=0)
    ft_attempted = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.player} @ {self.practice}"

    class Meta:
        unique_together = ("practice", "player")
        verbose_name = "Practice Attendance"


class Drill(models.Model):
    """Catalogue of drills coaches can assign to a session."""
    CATEGORIES = [
        ("shooting", "Shooting"),
        ("defense", "Defense"),
        ("conditioning", "Conditioning"),
        ("ball_handling", "Ball Handling"),
        ("playbook", "Playbook"),
        ("scrimmage", "Scrimmage"),
    ]
    name = models.CharField(max_length=100, unique=True)
    category = models.CharField(max_length=30, choices=CATEGORIES)
    description = models.TextField(blank=True)
    coach_created = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.name} ({self.category})"

    class Meta:
        ordering = ["category", "name"]


class PracticeDrill(models.Model):
    """Junction: which drills ran in a session, with drill-level performance score."""
    practice = models.ForeignKey(PracticeSession, on_delete=models.CASCADE, related_name="practice_drills")
    drill = models.ForeignKey(Drill, on_delete=models.CASCADE, related_name="practice_drills")
    duration_minutes = models.PositiveIntegerField(null=True, blank=True)
    performance_score = models.DecimalField(
        max_digits=4, decimal_places=2, null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(10)],
        help_text="Team performance score for this drill, 0–10"
    )

    def __str__(self):
        return f"{self.drill} @ {self.practice}"

    class Meta:
        unique_together = ("practice", "drill")


class PlayerDrillPerformance(models.Model):
    """Individual player performance on a specific drill in a session."""
    practice_drill = models.ForeignKey(PracticeDrill, on_delete=models.CASCADE, related_name="player_performances")
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="drill_performances")
    score = models.DecimalField(
        max_digits=4, decimal_places=2, null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(10)]
    )
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"{self.player} — {self.practice_drill}"

    class Meta:
        unique_together = ("practice_drill", "player")


# ─────────────────────────────────────────
#  INJURY TRACKING
# ─────────────────────────────────────────

class Injury(models.Model):
    SEVERITY = [
        ("minor", "Minor"),
        ("moderate", "Moderate"),
        ("severe", "Severe"),
    ]
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="injuries")
    description = models.CharField(max_length=200)
    severity = models.CharField(max_length=10, choices=SEVERITY)
    date_injured = models.DateField()
    expected_return = models.DateField(null=True, blank=True)
    date_returned = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)

    @property
    def is_active(self):
        return self.date_returned is None

    def __str__(self):
        return f"{self.player} — {self.description} ({self.date_injured})"

    class Meta:
        ordering = ["-date_injured"]
        verbose_name_plural = "Injuries"
