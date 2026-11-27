from cleantext_studio.ai_dialogs import ProviderDialog


def test_provider_url_and_model_linkage(qtbot) -> None:
    dialog = ProviderDialog()
    qtbot.addWidget(dialog)
    dialog.provider.setCurrentText("DeepSeek")
    assert dialog.base_url.text() == "https://api.deepseek.com"
    assert dialog.model.count() > 0
    dialog.provider.setCurrentText("Anthropic Claude")
    assert dialog.base_url.text() == "https://api.anthropic.com"
    dialog.provider.setCurrentText("本地 OpenAI 兼容模型")
    assert dialog.base_url.text() == "http://localhost:11434/v1"


def test_custom_url_and_restore_default(qtbot) -> None:
    dialog = ProviderDialog()
    qtbot.addWidget(dialog)
    dialog.base_url.setText("https://custom.example/v1")
    dialog._custom_url = True
    dialog.provider.setCurrentText("DeepSeek")
    assert dialog.base_url.text() == "https://custom.example/v1"
    dialog.restore_default()
    assert dialog.base_url.text() == "https://api.deepseek.com"


def test_dialog_buttons_follow_language_without_losing_configuration(qtbot) -> None:
    dialog = ProviderDialog()
    qtbot.addWidget(dialog)
    dialog.i18n.set_language("zh_CN")
    dialog.base_url.setText("https://custom.example/v1")
    dialog.model.setEditText("custom-model")
    dialog.api_key.setText("not-a-real-key")
    chinese = [button.text() for button in dialog.findChildren(type(dialog.test_button))]
    assert "取消" in chinese and "保存配置" in chinese and "测试连接" in chinese

    dialog.i18n.set_language("en_US")
    english = [button.text() for button in dialog.findChildren(type(dialog.test_button))]
    assert "Cancel" in english
    assert "Save configuration" in english
    assert "Test connection" in english
    assert dialog.base_url.text() == "https://custom.example/v1"
    assert dialog.model.currentText() == "custom-model"
    assert dialog.api_key.text() == "not-a-real-key"
