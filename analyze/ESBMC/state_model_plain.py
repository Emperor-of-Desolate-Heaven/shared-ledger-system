"""ESBMC 状态机验证模型。

由 model/ledger_record.py 的 ALLOWED_TRANSITIONS 转换而来：
ESBMC 的 Python 前端不支持 Enum/dataclass/集合成员判断，
因此用整数常量和 if/elif 等价表达状态转换规则。
"""

PENDING = 0
ACTIVE = 1
REJECTED = 2
DELETED = 3


def can_transition_to(current: int, target: int) -> bool:
    """判断当前状态能否转换到目标状态（对应 REQ-007）。"""
    if current == PENDING:
        return target == ACTIVE or target == REJECTED
    if current == REJECTED:
        return target == PENDING
    if current == ACTIVE:
        return target == REJECTED or target == PENDING or target == DELETED
    if current == DELETED:
        return False
    return False


# 允许的转换
assert can_transition_to(PENDING, ACTIVE)
assert can_transition_to(ACTIVE, DELETED)

# 禁止的转换
assert not can_transition_to(DELETED, PENDING)
assert not can_transition_to(REJECTED, ACTIVE)
