from typing import Any

from PySide6.QtCore import QThread, Signal
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDoubleSpinBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from cleantext_studio.i18n import I18nService
from cleantext_studio.llm.base import LLMProvider, RequestEstimate
from cleantext_studio.llm.models import OptimizationMode, ProviderConfig
from cleantext_studio.llm.presets import ProviderPreset, all_presets


class ConnectionWorker(QThread):
    succeeded = Signal()
    failed = Signal(str)

    def __init__(self, provider: LLMProvider) -> None:
        super().__init__()
        self.provider = provider

    def run(self) -> None:
        try:
            self.provider.test_connection()
            self.succeeded.emit()
        except Exception as exc:
            self.failed.emit(str(exc))


class ModelWorker(QThread):
    succeeded = Signal(list)
    failed = Signal(str)

    def __init__(self, provider: LLMProvider) -> None:
        super().__init__()
        self.provider = provider

    def run(self) -> None:
        try:
            self.succeeded.emit(self.provider.list_models())
        except Exception as exc:
            self.failed.emit(str(exc))


class ProviderDialog(QDialog):
    def __init__(
        self, parent: QWidget | None = None, existing: ProviderConfig | None = None
    ) -> None:
        super().__init__(parent)
        inherited_i18n = getattr(parent, "i18n", None)
        self.i18n = (
            inherited_i18n
            if isinstance(inherited_i18n, I18nService)
            else I18nService()
        )
        self.setWindowTitle(self._tr("dialog.ai.title"))
        self.resize(590, 610)
        self.presets = all_presets()
        self._last_preset = self.presets[0]
        self._custom_url = False
        self._worker: ConnectionWorker | None = None
        self._model_worker: ModelWorker | None = None
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 20)
        root.setSpacing(14)
        self.heading = QLabel()
        self.heading.setStyleSheet("font-size:18px;font-weight:600")
        root.addWidget(self.heading)
        form = QFormLayout()
        form.setSpacing(12)
        self.form_labels: dict[str, QLabel] = {}
        self.name = QLineEdit()
        self.provider = QComboBox()
        self.provider.addItems([p.display_name for p in self.presets])
        self.model = QComboBox()
        self.model.setEditable(True)
        self.fetch_models = QPushButton()
        model_row = QHBoxLayout()
        model_row.addWidget(self.model)
        model_row.addWidget(self.fetch_models)
        self.base_url = QLineEdit()
        self.url_status = QLabel()
        self.restore_button = QPushButton()
        url_row = QHBoxLayout()
        url_row.addWidget(self.base_url)
        url_row.addWidget(self.restore_button)
        self.api_key = QLineEdit()
        self.api_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.show_key = QCheckBox()
        key_row = QHBoxLayout()
        key_row.addWidget(self.api_key)
        key_row.addWidget(self.show_key)
        self.remember = QComboBox()
        self.timeout = QSpinBox()
        self.timeout.setRange(5, 600)
        self.timeout.setValue(60)
        self.tokens = QSpinBox()
        self.tokens.setRange(128, 100000)
        self.tokens.setValue(4096)
        self.temperature = QDoubleSpinBox()
        self.temperature.setRange(0, 2)
        self.temperature.setSingleStep(0.1)
        self.temperature.setValue(0.1)
        self.advanced = QCheckBox()
        self.advanced_box = QWidget()
        advanced_form = QFormLayout(self.advanced_box)
        self.advanced_labels = {
            "dialog.ai.timeout": QLabel(),
            "dialog.ai.max_tokens": QLabel(),
            "dialog.ai.temperature": QLabel(),
        }
        advanced_form.addRow(self.advanced_labels["dialog.ai.timeout"], self.timeout)
        advanced_form.addRow(self.advanced_labels["dialog.ai.max_tokens"], self.tokens)
        advanced_form.addRow(self.advanced_labels["dialog.ai.temperature"], self.temperature)
        self.advanced_box.hide()
        self._add_form_row(form, "dialog.ai.config_name", self.name)
        self._add_form_row(form, "dialog.ai.provider", self.provider)
        self._add_form_row(form, "dialog.ai.model", model_row)
        self._add_form_row(form, "dialog.ai.base_url", url_row)
        form.addRow("", self.url_status)
        self._add_form_row(form, "dialog.ai.api_key", key_row)
        self._add_form_row(form, "dialog.ai.credential_storage", self.remember)
        root.addLayout(form)
        root.addWidget(self.advanced)
        root.addWidget(self.advanced_box)
        self.help = QLabel()
        self.help.setWordWrap(True)
        root.addWidget(self.help)
        self.test_button = QPushButton()
        root.addWidget(self.test_button)
        buttons = QHBoxLayout()
        buttons.addStretch()
        self.cancel_button = QPushButton()
        self.save_button = QPushButton()
        self.save_button.setObjectName("primary")
        buttons.addWidget(self.cancel_button)
        buttons.addWidget(self.save_button)
        root.addLayout(buttons)
        self.provider.currentIndexChanged.connect(self._provider_changed)
        self.base_url.textEdited.connect(self._mark_custom_url)
        self.restore_button.clicked.connect(self.restore_default)
        self.show_key.toggled.connect(
            lambda checked: self.api_key.setEchoMode(
                QLineEdit.EchoMode.Normal if checked else QLineEdit.EchoMode.Password
            )
        )
        self.advanced.toggled.connect(self.advanced_box.setVisible)
        self.cancel_button.clicked.connect(self.reject)
        self.save_button.clicked.connect(self.accept)
        if isinstance(self.i18n, I18nService):
            self.i18n.language_changed.connect(self._retranslate)
        self._retranslate()
        if existing:
            self._load(existing)
        else:
            self._apply_preset(self.presets[0], True)

    def _add_form_row(
        self, form: QFormLayout, key: str, field: QWidget | QHBoxLayout
    ) -> None:
        label = QLabel()
        self.form_labels[key] = label
        form.addRow(label, field)

    def _tr(self, key: str, **values: Any) -> str:
        if isinstance(self.i18n, I18nService):
            return self.i18n.tr(key, **values)
        return key

    def _retranslate(self, _locale: str = "") -> None:
        self.setWindowTitle(self._tr("dialog.ai.title"))
        self.heading.setText(self._tr("dialog.ai.heading"))
        for key, label in self.form_labels.items():
            label.setText(self._tr(key))
        for key, label in self.advanced_labels.items():
            label.setText(self._tr(key))
        self.fetch_models.setText(self._tr("dialog.ai.fetch_models"))
        self.restore_button.setText(self._tr("dialog.ai.restore_default"))
        self.show_key.setText(self._tr("dialog.ai.show_key"))
        self.advanced.setText(self._tr("dialog.ai.advanced"))
        self.test_button.setText(self._tr("dialog.ai.test_connection"))
        self.cancel_button.setText(self._tr("dialog.cancel"))
        self.save_button.setText(self._tr("dialog.ai.save_configuration"))
        remember = self.remember.currentIndex()
        self.remember.clear()
        self.remember.addItem(self._tr("dialog.ai.store_windows"), "windows")
        self.remember.addItem(self._tr("dialog.ai.store_session"), "session")
        self.remember.setCurrentIndex(max(remember, 0))
        if hasattr(self, "_last_preset"):
            self._apply_preset(self.preset(), False)

    def start_connection_test(self, provider: LLMProvider) -> None:
        self.test_button.setText(self._tr("dialog.ai.testing"))
        self.test_button.setEnabled(False)
        self._worker = ConnectionWorker(provider)
        self._worker.succeeded.connect(
            lambda: self._connection_finished(self._tr("dialog.ai.connection_success"))
        )
        self._worker.failed.connect(
            lambda message: self._connection_finished(
                self._tr("dialog.ai.connection_failure", message=message)
            )
        )
        self._worker.start()

    def _connection_finished(self, text: str) -> None:
        self.test_button.setText(text)
        self.test_button.setEnabled(True)

    def start_model_fetch(self, provider: LLMProvider) -> None:
        self.fetch_models.setText(self._tr("dialog.ai.refreshing"))
        self.fetch_models.setEnabled(False)
        self._model_worker = ModelWorker(provider)
        self._model_worker.succeeded.connect(self._models_loaded)
        self._model_worker.failed.connect(lambda _: self._models_loaded([]))
        self._model_worker.start()

    def _models_loaded(self, models: list[str]) -> None:
        current = self.model.currentText()
        if models:
            self.model.clear()
            self.model.addItems(models)
            self.model.setEditText(current or models[0])
        self.fetch_models.setText(self._tr("dialog.ai.fetch_models"))
        self.fetch_models.setEnabled(True)

    def preset(self) -> ProviderPreset:
        return self.presets[self.provider.currentIndex()]

    def _apply_preset(self, preset: ProviderPreset, update_url: bool) -> None:
        if update_url:
            self.base_url.setText(preset.default_base_url)
            self._custom_url = False
            self.url_status.setText(
                self._tr("dialog.ai.default_endpoint", provider=preset.display_name)
            )
        current = self.model.currentText()
        self.model.clear()
        self.model.addItems(preset.default_models)
        self.model.setEditText(
            current
            if current and not update_url
            else (preset.default_models[0] if preset.default_models else "")
        )
        self.api_key.setPlaceholderText(
            self._tr("dialog.ai.required")
            if preset.api_key_required
            else self._tr("dialog.ai.optional")
        )
        help_target = preset.help_url or self._tr("dialog.ai.manual_model")
        self.help.setText(
            self._tr("dialog.ai.api_style", style=preset.api_style, help=help_target)
        )
        previous_default = self._tr(
            "dialog.ai.default_config_name", provider=self._last_preset.display_name
        )
        if not self.name.text() or self.name.text() == previous_default:
            self.name.setText(
                self._tr("dialog.ai.default_config_name", provider=preset.display_name)
            )
        self._last_preset = preset

    def _mark_custom_url(self) -> None:
        self._custom_url = True
        self.url_status.setText(self._tr("dialog.ai.custom_url"))

    def _provider_changed(self, _: int) -> None:
        self._apply_preset(self.preset(), not self._custom_url)

    def restore_default(self) -> None:
        self._apply_preset(self.preset(), True)

    def _load(self, config: ProviderConfig) -> None:
        index = next(
            (i for i, p in enumerate(self.presets) if p.provider_type == config.provider_type), 0
        )
        self.provider.setCurrentIndex(index)
        self._apply_preset(self.presets[index], True)
        self.name.setText(config.name)
        self.base_url.setText(config.base_url)
        self._custom_url = config.base_url != self.presets[index].default_base_url
        self.url_status.setText(
            self._tr("dialog.ai.custom_url")
            if self._custom_url
            else self._tr(
                "dialog.ai.default_endpoint",
                provider=self.presets[index].display_name,
            )
        )
        self.model.setEditText(config.model)
        self.timeout.setValue(int(config.timeout))
        self.tokens.setValue(config.max_output_tokens)
        self.temperature.setValue(config.temperature)

    def config(self) -> ProviderConfig:
        preset = self.preset()
        if preset.api_key_required and not self.api_key.text():
            raise ValueError(self._tr("dialog.ai.provider_requires_key"))
        return ProviderConfig(
            name=self.name.text()
            or self._tr("dialog.ai.default_config_name", provider=preset.display_name),
            provider_type=preset.provider_type,
            base_url=self.base_url.text(),
            model=self.model.currentText(),
            timeout=self.timeout.value(),
            max_output_tokens=self.tokens.value(),
            temperature=self.temperature.value(),
        )


class SendConfirmationDialog(QDialog):
    def __init__(
        self,
        config: ProviderConfig,
        estimate: RequestEstimate,
        sensitive: dict[str, int],
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.i18n = getattr(parent, "i18n", None)
        self.setWindowTitle(self._tr("dialog.ai.title"))
        layout = QVBoxLayout(self)
        self.mode = QComboBox()
        self.mode.addItems(["结构识别", "换行优化", "轻度整理", "列表自然化", "学术和报告结构"])
        layout.addWidget(
            QLabel(
                f"提供商：{config.provider_type.value}\nBase URL：{config.base_url}\n模型：{config.model}\n发送字符数：{estimate.characters:,}\n预计分块：{estimate.estimated_chunks}\n最大请求数：{estimate.maximum_requests}\n敏感信息：{sensitive or '未检测到'}"
            )
        )
        layout.addWidget(self.mode)
        warning = QLabel("启用后，选定文本将发送至你配置的第三方 API。实际费用以提供商账单为准。")
        warning.setWordWrap(True)
        layout.addWidget(warning)
        row = QHBoxLayout()
        cancel = QPushButton("取消")
        confirm = QPushButton("确认发送")
        row.addStretch()
        row.addWidget(cancel)
        row.addWidget(confirm)
        layout.addLayout(row)
        cancel.clicked.connect(self.reject)
        confirm.clicked.connect(self.accept)

    def _tr(self, key: str) -> str:
        if isinstance(self.i18n, I18nService):
            return self.i18n.tr(key)
        return key

    def selected_mode(self) -> OptimizationMode:
        return list(OptimizationMode)[:5][self.mode.currentIndex()]


class AIDiffDialog(QDialog):
    def __init__(
        self, local: str, suggested: str, risky: bool, parent: QWidget | None = None
    ) -> None:
        super().__init__(parent)
        self.i18n = getattr(parent, "i18n", None)
        self.setWindowTitle(self._tr("dialog.ai.title"))
        self.resize(1100, 700)
        layout = QVBoxLayout(self)
        if risky:
            layout.addWidget(QLabel("警告：模型报告事实、信息或参考文献变化，请逐段核对。"))
        row = QHBoxLayout()
        left = QPlainTextEdit(local)
        right = QPlainTextEdit(suggested)
        left.setReadOnly(True)
        right.setReadOnly(True)
        row.addWidget(left)
        row.addWidget(right)
        layout.addLayout(row)
        buttons = QHBoxLayout()
        reject = QPushButton("放弃全部")
        accept = QPushButton("接受全部")
        accept.setEnabled(not risky)
        buttons.addStretch()
        buttons.addWidget(reject)
        buttons.addWidget(accept)
        layout.addLayout(buttons)
        accept.clicked.connect(self.accept)
        reject.clicked.connect(self.reject)

    def _tr(self, key: str) -> str:
        if isinstance(self.i18n, I18nService):
            return self.i18n.tr(key)
        return key
