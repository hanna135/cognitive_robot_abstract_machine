"""
The trigger definitions of the thesis, chapter *Theoretical Model*, written out so the
task triggers can be checked against them.
"""

from __future__ import annotations

import datetime
from dataclasses import dataclass

# %% meal times


@dataclass(kw_only=True)
class ThesisMealTimes:
    """
    The meal times the table tasks are triggered by: 9-10 am, 1-2 pm and 7-8 pm.
    """

    meal_hours: tuple[int, ...] = (9, 13, 19)
    """
    The hours of the day a meal is eaten in.
    """

    def time_of_day(self, *, hour: int, minute: int) -> datetime.datetime:
        """
        :param hour: The hour of the day.
        :param minute: The minute of the hour.
        :return: That time on an arbitrary day.
        """
        return datetime.datetime(year=2026, month=5, day=6, hour=hour, minute=minute)

    def times_within_meals(self) -> list[datetime.datetime]:
        """
        :return: The first and the last minute of every meal.
        """
        return [
            self.time_of_day(hour=hour, minute=minute)
            for hour in self.meal_hours
            for minute in (0, 59)
        ]

    def times_outside_meals(self) -> list[datetime.datetime]:
        """
        :return: The last minute before and the first minute after every meal.
        """
        return [
            *(self.time_of_day(hour=hour - 1, minute=59) for hour in self.meal_hours),
            *(self.time_of_day(hour=hour + 1, minute=0) for hour in self.meal_hours),
        ]
