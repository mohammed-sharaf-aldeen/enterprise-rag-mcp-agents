import json

from enterprise_assistant import mcp_server


def test_leave_balance_found(monkeypatch, tmp_path):
    monkeypatch.setattr(mcp_server, "DATA_DIR", tmp_path)
    (tmp_path / "employees.json").write_text(
        json.dumps([{"employee_id": "E102", "leave_balance_days": 18}]),
        encoding="utf-8",
    )
    result = mcp_server.get_leave_balance("E102")
    assert result["leave_balance_days"] == 18


def test_leave_balance_not_found(monkeypatch, tmp_path):
    monkeypatch.setattr(mcp_server, "DATA_DIR", tmp_path)
    (tmp_path / "employees.json").write_text(
        json.dumps([{"employee_id": "E102", "leave_balance_days": 18}]),
        encoding="utf-8",
    )
    result = mcp_server.get_leave_balance("E999")
    assert "error" in result


def test_create_it_ticket_writes_temp_file(tmp_path):
    tickets_path = tmp_path / "tickets.json"
    result = mcp_server.create_it_ticket(
        "E102",
        "Laptop",
        "Laptop will not boot",
        tickets_path=tickets_path,
    )
    assert result["ticket"]["ticket_id"] == "IT-0001"
    saved = json.loads(tickets_path.read_text(encoding="utf-8"))
    assert saved[0]["employee_id"] == "E102"
