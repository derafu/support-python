"""Tests for ``dates``."""

from datetime import date, datetime

import pytest

from derafu_support import dates

# days between January 1 and March 1, 2026 (31 + 28)
DAYS_JANUARY_TO_MARCH_2026 = 59


@pytest.mark.parametrize(
    ('period', 'previous', 'following'),
    [
        (202611, 202610, 202612),
        (202601, 202512, 202602),
        (202612, 202611, 202701),
        (2026, 2025, 2027),
    ],
)
def test_previous_and_next_period(
    period: int, previous: int, following: int
) -> None:
    """Periods roll over the year in January and December."""
    assert dates.period_previous(period) == previous
    assert dates.period_next(period) == following


def test_current_period() -> None:
    """The current period is today's year and month."""
    today = datetime.now().astimezone().date()
    assert dates.period_current() == today.year * 100 + today.month
    assert dates.period_previous() == dates.period_previous(
        today.year * 100 + today.month
    )
    assert dates.period_next() == dates.period_next(
        today.year * 100 + today.month
    )


def test_period_range() -> None:
    """The range includes both ends and crosses the year."""
    assert dates.period_range(202611, 202602 + 100) == [
        202611,
        202612,
        202701,
        202702,
    ]
    assert dates.period_range(202612, 202611) == []


def test_first_and_last_day() -> None:
    """First and last day of the month, including a leap February."""
    assert dates.period_first_day(202402) == '2024-02-01'
    assert dates.period_last_day(202402) == '2024-02-29'
    assert dates.period_last_day(202612) == '2026-12-31'


@pytest.mark.parametrize(
    ('period', 'valid'),
    [
        (202611, True),
        ('202612', True),
        (202613, False),
        (2026, True),
        (1999, False),
        ('abc', False),
        (20261, False),
    ],
)
def test_valid_period(period: int | str, *, valid: bool) -> None:
    """Only years and periods with year and month in range are valid."""
    assert dates.period_valid(period) is valid


@pytest.mark.parametrize(
    ('date_text', 'normalized'),
    [
        ('31/12/2026', '2026-12-31'),
        ('01/02/2026 10:30', '2026-02-01 10:30'),
        ('01/02/2026 10:30:15', '2026-02-01 10:30:15'),
    ],
)
def test_normalize_date(date_text: str, normalized: str) -> None:
    """DD/MM/YYYY dates (with or without time) become YYYY-MM-DD."""
    assert dates.date_normalize(date_text) == normalized


def test_normalize_date_with_formats() -> None:
    """The input and output formats can be given."""
    assert dates.date_normalize('31/12/2026', '%d/%m/%Y', '%Y%m%d') == (
        '20261231'
    )
    with pytest.raises(TypeError):
        dates.date_normalize('31/12/2026', '%d/%m/%Y')
    with pytest.raises(ValueError, match='does not match'):
        dates.date_normalize('2026-12-31', '%d/%m/%Y')


def test_add_and_count_days() -> None:
    """Adding days and counting days between dates."""
    assert dates.date_add_days(1, '2024-02-28') == '2024-02-29'
    assert dates.date_add_days(-1, '2026-01-01') == '2025-12-31'
    assert dates.date_count_days('2026-03-01', '2026-01-01') == (
        DAYS_JANUARY_TO_MARCH_2026
    )
    assert dates.date_count_days(date(2026, 1, 1), '2026-01-02 10:00') == 1
    today = datetime.now().astimezone().date()
    assert dates.date_add_days(0) == today.isoformat()
    assert dates.date_count_days(today.isoformat()) == 0


def test_months() -> None:
    """Conversion between month name, index and number."""
    assert dates.month_from_string('Marzo') == '03'
    assert dates.month_from_string('other') == 'other'
    assert dates.month_from_index(0) == 'enero'
    assert dates.month_from_index(13) == 'febrero'
    assert dates.month_from_number('12') == 'diciembre'
