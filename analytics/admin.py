from django.contrib import admin
from unfold.admin import ModelAdmin, TabularInline, StackedInline

from .models import (
    Season, Competition,
    Team, TeamSeason,
    Player, PlayerTeamSeason,
    Game, GameTeamStats, PlayerGameStats, ShotEvent,
    Lineup, LineupPlayer, LineupStats,
    PracticeSession, PracticeAttendance,
    Drill, PracticeDrill, PlayerDrillPerformance,
    Injury,
)


# ─────────────────────────────────────────
#  INLINES
# ─────────────────────────────────────────

class CompetitionInline(TabularInline):
    model = Competition
    extra = 0
    fields = ("name", "competition_type")


class TeamSeasonInline(TabularInline):
    model = TeamSeason
    extra = 0
    fields = ("season", "wins", "losses")


class PlayerInline(TabularInline):
    model = Player
    extra = 0
    fields = ("first_name", "last_name", "position", "jersey_number")
    show_change_link = True


class PlayerGameStatsInline(TabularInline):
    model = PlayerGameStats
    extra = 0
    fields = (
        "player", "minutes_played",
        "points", "assists", "off_rebounds", "def_rebounds",
        "steals", "blocks", "turnovers",
        "three_pm", "three_pa", "ftm", "fta",
    )
    show_change_link = True


class GameTeamStatsInline(TabularInline):
    model = GameTeamStats
    extra = 0
    fields = ("team", "offensive_rating", "defensive_rating", "pace", "turnovers", "rebounds", "assists")


class LineupPlayerInline(TabularInline):
    model = LineupPlayer
    extra = 0
    fields = ("player",)


class LineupInline(TabularInline):
    model = Lineup
    extra = 0
    fields = ("team", "is_starter")
    show_change_link = True


class ShotEventInline(TabularInline):
    model = ShotEvent
    extra = 0
    fields = ("zone", "made", "quarter")


class PracticeAttendanceInline(TabularInline):
    model = PracticeAttendance
    extra = 0
    fields = ("player", "attended", "load", "performance_rating", "ft_made", "ft_attempted")


class PracticeDrillInline(TabularInline):
    model = PracticeDrill
    extra = 0
    fields = ("drill", "duration_minutes", "performance_score")


class InjuryInline(TabularInline):
    model = Injury
    extra = 0
    fields = ("description", "severity", "date_injured", "expected_return", "date_returned")


# ─────────────────────────────────────────
#  CORE
# ─────────────────────────────────────────

@admin.register(Season)
class SeasonAdmin(ModelAdmin):
    list_display = ("name", "year")
    search_fields = ("name",)
    ordering = ("-year",)
    inlines = [CompetitionInline]


@admin.register(Competition)
class CompetitionAdmin(ModelAdmin):
    list_display = ("name", "season", "competition_type")
    list_filter = ("competition_type", "season")
    search_fields = ("name",)


@admin.register(Team)
class TeamAdmin(ModelAdmin):
    list_display = ("name", "abbreviation", "city", "home_court")
    search_fields = ("name", "city", "abbreviation")
    inlines = [TeamSeasonInline, PlayerInline]


@admin.register(TeamSeason)
class TeamSeasonAdmin(ModelAdmin):
    list_display = ("team", "season", "wins", "losses")
    list_filter = ("season",)
    search_fields = ("team__name",)


@admin.register(Player)
class PlayerAdmin(ModelAdmin):
    list_display = ("last_name", "first_name", "position", "jersey_number", "team")
    list_filter = ("position", "team")
    search_fields = ("first_name", "last_name")
    fieldsets = (
        ("Identity", {
            "fields": ("first_name", "last_name", "position", "jersey_number", "team", "date_of_birth", "nationality")
        }),
        ("Physical Profile", {
            "fields": ("height_cm", "weight_kg", "wingspan_cm"),
            "classes": ("collapse",),
        }),
        ("Athletic Profile", {
            "fields": ("sprint_time_sec", "vertical_cm"),
            "classes": ("collapse",),
        }),
    )
    inlines = [InjuryInline]


@admin.register(PlayerTeamSeason)
class PlayerTeamSeasonAdmin(ModelAdmin):
    list_display = ("player", "team", "season", "is_active")
    list_filter = ("season", "is_active")
    search_fields = ("player__first_name", "player__last_name")


# ─────────────────────────────────────────
#  GAMES
# ─────────────────────────────────────────

@admin.register(Game)
class GameAdmin(ModelAdmin):
    list_display = ("__str__", "date", "competition", "phase", "home_score", "away_score")
    list_filter = ("competition", "phase")
    search_fields = ("home_team__name", "away_team__name")
    date_hierarchy = "date"
    inlines = [GameTeamStatsInline, PlayerGameStatsInline, LineupInline]


@admin.register(GameTeamStats)
class GameTeamStatsAdmin(ModelAdmin):
    list_display = ("team", "game", "offensive_rating", "defensive_rating", "pace")
    list_filter = ("team",)
    search_fields = ("team__name",)


@admin.register(PlayerGameStats)
class PlayerGameStatsAdmin(ModelAdmin):
    list_display = (
        "player", "game",
        "points", "assists", "off_rebounds", "def_rebounds",
        "steals", "blocks", "turnovers",
    )
    list_filter = ("game__competition",)
    search_fields = ("player__first_name", "player__last_name")
    inlines = [ShotEventInline]


@admin.register(ShotEvent)
class ShotEventAdmin(ModelAdmin):
    list_display = ("stat", "zone", "made", "quarter")
    list_filter = ("zone", "made")


@admin.register(Lineup)
class LineupAdmin(ModelAdmin):
    list_display = ("__str__", "is_starter")
    list_filter = ("is_starter", "team")
    inlines = [LineupPlayerInline]


# ─────────────────────────────────────────
#  PRACTICE
# ─────────────────────────────────────────

@admin.register(PracticeSession)
class PracticeSessionAdmin(ModelAdmin):
    list_display = ("team", "date", "season")
    list_filter = ("team", "season")
    search_fields = ("team__name",)
    date_hierarchy = "date"
    inlines = [PracticeAttendanceInline, PracticeDrillInline]


@admin.register(PracticeAttendance)
class PracticeAttendanceAdmin(ModelAdmin):
    list_display = ("player", "practice", "attended", "load", "performance_rating")
    list_filter = ("attended",)
    search_fields = ("player__first_name", "player__last_name")


@admin.register(Drill)
class DrillAdmin(ModelAdmin):
    list_display = ("name", "category", "coach_created")
    list_filter = ("category", "coach_created")
    search_fields = ("name",)


@admin.register(PracticeDrill)
class PracticeDrillAdmin(ModelAdmin):
    list_display = ("drill", "practice", "duration_minutes", "performance_score")
    search_fields = ("drill__name",)


@admin.register(PlayerDrillPerformance)
class PlayerDrillPerformanceAdmin(ModelAdmin):
    list_display = ("player", "practice_drill", "score")
    search_fields = ("player__first_name", "player__last_name")


# ─────────────────────────────────────────
#  MEDICAL
# ─────────────────────────────────────────

@admin.register(Injury)
class InjuryAdmin(ModelAdmin):
    list_display = ("player", "description", "severity", "date_injured", "expected_return", "date_returned")
    list_filter = ("severity",)
    search_fields = ("player__first_name", "player__last_name", "description")
