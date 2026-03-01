from bot.risk.manager import RiskManager, RiskState


def test_halt_on_max_daily_loss() -> None:
    rm = RiskManager(0.2, 0.03, 0.06, 0.05)
    state = RiskState(daily_start_equity=1000)
    assert rm.should_halt(949, state) is True


def test_stop_loss_trigger() -> None:
    rm = RiskManager(0.2, 0.03, 0.06, 0.05)
    assert rm.stop_or_take_trigger(100, 96) == "STOP_LOSS"
