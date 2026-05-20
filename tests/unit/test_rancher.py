import pytest

import crane
import crane.exc
from crane import rancher


@pytest.fixture(autouse=True)
def rancher_settings(monkeypatch):
    monkeypatch.setitem(crane.settings, "url", "https://rancher.example.com")
    monkeypatch.setitem(crane.settings, "env", "1a1")


def test_stack_from_name_reports_missing_stack(requests_mock, mocker):
    requests_mock.get(
        "https://rancher.example.com/v1/projects/1a1/environments",
        json={"data": []},
    )
    mock_secho = mocker.patch.object(rancher.click, "secho")

    with pytest.raises(crane.exc.UpgradeFailed):
        rancher.Stack.from_name("missing-stack")

    mock_secho.assert_called_once()
    assert "missing-stack" in mock_secho.call_args[0][0]


def test_service_from_name_reports_missing_service(requests_mock, mocker):
    stack = rancher.Stack("1st1", "web")
    requests_mock.get(
        "https://rancher.example.com/v1/projects/1a1/services",
        json={"data": []},
    )
    mock_secho = mocker.patch.object(rancher.click, "secho")

    with pytest.raises(crane.exc.UpgradeFailed):
        stack.service_from_name("worker")

    mock_secho.assert_called_once()
    message = mock_secho.call_args[0][0]
    assert "worker" in message
    assert "web" in message
