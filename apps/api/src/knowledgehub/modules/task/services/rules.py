"""Who may move a task where. `is_boss`: gave the task or administers the organisation."""

from knowledgehub.modules.task.models.task import TASK_STATES

STATE_LABELS = {"todo": "Cần làm", "doing": "Đang làm", "review": "Chờ duyệt", "done": "Hoàn thành"}
_OPEN = ("todo", "doing")


def allowed_moves(state: str, is_boss: bool, is_assignee: bool) -> list[str]:
    targets = set()
    if is_boss:
        targets.update(TASK_STATES)
    if is_assignee and state != "done":
        # the person doing the work reports it, someone else accepts it
        targets.update(("todo", "doing", "review"))
    if state in _OPEN and not is_boss:
        targets.discard("done")
    targets.discard(state)
    return [item for item in TASK_STATES if item in targets]


def needs_note(state: str, target: str, is_assignee: bool) -> str:
    """The question to answer before this move, or an empty string."""
    if target == "review":
        return "Nội dung báo cáo"
    if state == "review" and target in _OPEN and not is_assignee:
        return "Lý do trả lại"
    return ""
