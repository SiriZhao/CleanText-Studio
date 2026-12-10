from cleantext_studio import app
from cleantext_studio.app import MainWindow


def test_stop_background_workers_joins_a_running_clean_worker(
    isolated_main_window_environment, qtbot
) -> None:
    window = MainWindow()
    qtbot.addWidget(window)
    window.input.setPlainText("## 标题\n" + "正文段落\n" * 4000)
    window.start_clean()
    window.stop_background_workers()
    assert window.worker is None or not window.worker.isRunning()


def test_live_main_windows_exposes_open_windows_for_teardown(
    isolated_main_window_environment, qtbot
) -> None:
    window = MainWindow()
    qtbot.addWidget(window)
    assert window in app.live_main_windows()
