from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from knowledgehub.common.errors import Invalid
from knowledgehub.modules.dashboard.repositories.statistics import StatisticsRepository
from knowledgehub.modules.knowledge_base.services.access import AccessService

_ZONE = ZoneInfo("Asia/Ho_Chi_Minh")
# days asked for -> the width of one point on the charts
_BUCKETS = {7: "day", 30: "day", 90: "week", 365: "month"}


class StatisticsService:
    def __init__(self, repository: StatisticsRepository, access: AccessService) -> None:
        self._repository = repository
        self._access = access

    async def overview(self, org_id, user_id, days: int) -> dict:
        if days not in _BUCKETS:
            raise Invalid("Khoảng thời gian không hợp lệ")
        kb_ids = await self._access.readable_kb_ids(org_id, user_id)
        unit = _BUCKETS[days]
        end = datetime.now(_ZONE)
        dates = _dates(end.date(), days, unit)
        start = datetime.combine(dates[0], time(), _ZONE)
        before = start - (end - start)

        current = await self._repository.period(org_id, kb_ids, start, end)
        previous = await self._repository.period(org_id, kb_ids, before, start)
        documents, total_bytes = await self._repository.totals(kb_ids)
        totals = {name: {"value": current[name], "previous": previous[name]} for name in current}
        totals["documents"] = documents
        totals["total_bytes"] = total_bytes

        added = await self._repository.documents_over_time(kb_ids, start, unit)
        asked = await self._repository.questions_over_time(org_id, start, end, unit)
        series = [{"date": day, "documents": added.get(day, 0), "questions": asked.get(day, 0)} for day in dates]

        result = await self._repository.breakdowns(org_id, kb_ids, start, end)
        result["heatmap"] = await self._repository.heatmap(org_id, kb_ids, start, end)
        result.update(days=days, bucket=unit, totals=totals, series=series)
        return result


def _dates(today: date, days: int, unit: str) -> list[date]:
    """The first day of every bucket from the start of the period until today."""
    if unit == "day":
        return [today - timedelta(days=back) for back in range(days - 1, -1, -1)]
    if unit == "week":
        monday = today - timedelta(days=today.weekday())
        return [monday - timedelta(weeks=back) for back in range(days // 7, -1, -1)]
    months = today.year * 12 + today.month - 1
    return [date((months - back) // 12, (months - back) % 12 + 1, 1) for back in range(11, -1, -1)]
