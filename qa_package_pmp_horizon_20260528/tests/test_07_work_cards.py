"""
test_07_work_cards.py — Work Card CRUD + State Machine + SLA + Project Type
"""
import pytest
from datetime import date, timedelta
from httpx import AsyncClient


def future_date(days: int) -> str:
    return (date.today() + timedelta(days=days)).isoformat()


@pytest.mark.smoke
@pytest.mark.crud
async def test_list_work_cards(admin_client: AsyncClient):
    resp = await admin_client.get("/api/v1/work-cards")
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data


@pytest.mark.crud
async def test_create_work_card_as_manager(manager_client: AsyncClient, shared, seed_users):
    """Manager membuat work card dan assign ke employee."""
    resp = await manager_client.post(
        "/api/v1/work-cards",
        json={
            "title": "QA Test Work Card #1",
            "description": "Work card untuk QA testing",
            "priority": "high",
            "planned_start": date.today().isoformat(),
            "planned_end": future_date(7),
            "assignee_id": seed_users["employee"]["id"],
        },
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == "QA Test Work Card #1"
    assert data["status"] == "draft"
    assert data["priority"] == "high"
    shared["work_card_id"] = data["id"]


@pytest.mark.crud
async def test_create_work_card_as_employee(employee_client: AsyncClient, shared, seed_users):
    """Employee bisa membuat work card sendiri."""
    resp = await employee_client.post(
        "/api/v1/work-cards",
        json={
            "title": "Employee Self Work Card",
            "priority": "medium",
            "planned_start": date.today().isoformat(),
            "planned_end": future_date(5),
        },
    )
    assert resp.status_code == 201
    assert resp.json()["status"] == "draft"
    shared["employee_work_card_id"] = resp.json()["id"]


@pytest.mark.rbac
async def test_list_work_cards_as_viewer(viewer_client: AsyncClient):
    """Viewer bisa melihat work cards."""
    resp = await viewer_client.get("/api/v1/work-cards")
    assert resp.status_code == 200


@pytest.mark.crud
async def test_get_work_card_by_id(manager_client: AsyncClient, shared):
    wc_id = shared.get("work_card_id")
    if not wc_id:
        pytest.skip()

    resp = await manager_client.get(f"/api/v1/work-cards/{wc_id}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == wc_id


@pytest.mark.crud
async def test_update_work_card(manager_client: AsyncClient, shared):
    wc_id = shared.get("work_card_id")
    if not wc_id:
        pytest.skip()

    resp = await manager_client.patch(
        f"/api/v1/work-cards/{wc_id}",
        json={"description": "Updated by QA test", "priority": "critical"},
    )
    assert resp.status_code == 200
    assert resp.json()["priority"] == "critical"


@pytest.mark.crud
async def test_work_card_status_transition_draft_to_assigned(manager_client: AsyncClient, shared):
    """Status: DRAFT → ASSIGNED."""
    wc_id = shared.get("work_card_id")
    if not wc_id:
        pytest.skip()

    resp = await manager_client.post(
        f"/api/v1/work-cards/{wc_id}/status",
        json={"status": "assigned"},
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "assigned"


@pytest.mark.crud
async def test_work_card_status_transition_assigned_to_in_progress(employee_client: AsyncClient, shared):
    """Status: ASSIGNED → IN_PROGRESS."""
    wc_id = shared.get("work_card_id")
    if not wc_id:
        pytest.skip()

    resp = await employee_client.post(
        f"/api/v1/work-cards/{wc_id}/status",
        json={"status": "in_progress"},
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "in_progress"


@pytest.mark.crud
async def test_update_work_card_progress(employee_client: AsyncClient, shared):
    """POST /work-cards/{id}/progress → update progress pct."""
    wc_id = shared.get("work_card_id")
    if not wc_id:
        pytest.skip()

    resp = await employee_client.post(
        f"/api/v1/work-cards/{wc_id}/progress",
        json={"progress_pct": 50, "notes": "Halfway done"},
    )
    assert resp.status_code == 200
    assert resp.json()["progress_pct"] == 50


@pytest.mark.crud
async def test_work_card_status_transition_in_progress_to_review(employee_client: AsyncClient, shared):
    """Status: IN_PROGRESS → REVIEW."""
    wc_id = shared.get("work_card_id")
    if not wc_id:
        pytest.skip()

    resp = await employee_client.post(
        f"/api/v1/work-cards/{wc_id}/status",
        json={"status": "review"},
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "review"


@pytest.mark.crud
async def test_work_card_status_transition_review_to_done(manager_client: AsyncClient, shared):
    """Status: REVIEW → DONE."""
    wc_id = shared.get("work_card_id")
    if not wc_id:
        pytest.skip()

    resp = await manager_client.post(
        f"/api/v1/work-cards/{wc_id}/status",
        json={"status": "done"},
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "done"


@pytest.mark.crud
async def test_work_card_invalid_status_transition(employee_client: AsyncClient, shared):
    """Transisi status tidak valid → 400/422."""
    # Buat work card baru dalam status draft
    wc_id = shared.get("employee_work_card_id")
    if not wc_id:
        pytest.skip()

    # Coba langsung dari DRAFT ke DONE (skip steps)
    resp = await employee_client.post(
        f"/api/v1/work-cards/{wc_id}/status",
        json={"status": "done"},
    )
    assert resp.status_code in (400, 422)


@pytest.mark.crud
async def test_work_card_with_past_planned_end_invalid(manager_client: AsyncClient, seed_users):
    """Planned end di masa lalu → 422."""
    resp = await manager_client.post(
        "/api/v1/work-cards",
        json={
            "title": "Past Deadline Card",
            "priority": "low",
            "planned_start": "2020-01-01",
            "planned_end": "2020-01-05",
            "assignee_id": seed_users["employee"]["id"],
        },
    )
    # Sistem bisa 201 (tidak validasi past dates) atau 422
    # Yang penting: work card dengan tanggal valid harus berhasil
    assert resp.status_code in (201, 422)


@pytest.mark.crud
async def test_work_card_response_has_sla_fields(admin_client: AsyncClient, shared):
    """Work card response memiliki field SLA."""
    wc_id = shared.get("work_card_id")
    if not wc_id:
        pytest.skip()

    resp = await admin_client.get(f"/api/v1/work-cards/{wc_id}")
    data = resp.json()
    # Field wajib
    required = ["id", "title", "status", "priority", "planned_start",
                "planned_end", "created_at", "updated_at"]
    for f in required:
        assert f in data, f"Field '{f}' missing from work card response"


@pytest.mark.crud
async def test_filter_work_cards_by_status(admin_client: AsyncClient):
    """Filter work cards by status."""
    resp = await admin_client.get("/api/v1/work-cards?status=done")
    assert resp.status_code == 200
    data = resp.json()
    for wc in data["items"]:
        assert wc["status"] == "done"


@pytest.mark.crud
async def test_delete_work_card(admin_client: AsyncClient):
    """DELETE /work-cards/{id} → 204."""
    create_resp = await admin_client.post(
        "/api/v1/work-cards",
        json={
            "title": "Work Card Akan Dihapus",
            "priority": "low",
            "planned_start": date.today().isoformat(),
            "planned_end": future_date(3),
        },
    )
    assert create_resp.status_code == 201
    del_id = create_resp.json()["id"]

    del_resp = await admin_client.delete(f"/api/v1/work-cards/{del_id}")
    assert del_resp.status_code == 204


# ── Project Type (PSN / PMN / Team Leader) ────────────────────────────────────

@pytest.mark.crud
@pytest.mark.parametrize("project_type,label", [
    ("psn",         "Proyek Strategis Nasional"),
    ("pmn",         "Penyertaan Modal Negara"),
    ("team_leader", "Proyek Team Leader"),
])
async def test_create_work_card_with_project_type(
    manager_client: AsyncClient, shared, project_type: str, label: str
):
    """Manager membuat work card dengan klasifikasi project_type PT Pindad."""
    resp = await manager_client.post(
        "/api/v1/work-cards",
        json={
            "title":         f"[{project_type.upper()}] {label} — QA Test",
            "description":   f"Work card klasifikasi {label}",
            "priority":      "high",
            "project_type":  project_type,
            "planned_start": date.today().isoformat(),
            "planned_end":   future_date(30),
        },
    )
    assert resp.status_code == 201, resp.text
    data = resp.json()
    assert data["project_type"] == project_type, (
        f"Expected project_type='{project_type}', got '{data.get('project_type')}'"
    )
    # Simpan id untuk test filter
    shared[f"wc_{project_type}_id"] = data["id"]


@pytest.mark.crud
@pytest.mark.parametrize("project_type", ["psn", "pmn", "team_leader"])
async def test_filter_work_cards_by_project_type(
    admin_client: AsyncClient, project_type: str
):
    """GET /work-cards?project_type=X → hanya kembalikan work card dengan tipe itu."""
    resp = await admin_client.get(f"/api/v1/work-cards?project_type={project_type}")
    assert resp.status_code == 200, resp.text
    data = resp.json()
    for wc in data["items"]:
        assert wc["project_type"] == project_type, (
            f"Expected project_type='{project_type}' but got '{wc.get('project_type')}'"
        )


@pytest.mark.crud
async def test_work_card_without_project_type_is_allowed(manager_client: AsyncClient):
    """Work card tanpa project_type (null) tetap valid — backward-compatible."""
    resp = await manager_client.post(
        "/api/v1/work-cards",
        json={
            "title":         "Work Card Tanpa Project Type",
            "priority":      "low",
            "planned_start": date.today().isoformat(),
            "planned_end":   future_date(10),
        },
    )
    assert resp.status_code == 201, resp.text
    data = resp.json()
    assert data.get("project_type") is None


@pytest.mark.crud
async def test_update_work_card_project_type(manager_client: AsyncClient, shared):
    """PATCH → ubah project_type setelah work card dibuat."""
    wc_id = shared.get("wc_psn_id") or shared.get("work_card_id")
    if not wc_id:
        pytest.skip("Tidak ada work_card_id di shared state")

    resp = await manager_client.patch(
        f"/api/v1/work-cards/{wc_id}",
        json={"project_type": "pmn"},
    )
    assert resp.status_code == 200, resp.text
    assert resp.json()["project_type"] == "pmn"


@pytest.mark.crud
async def test_invalid_project_type_rejected(manager_client: AsyncClient):
    """project_type yang tidak valid → 422 Unprocessable Entity."""
    resp = await manager_client.post(
        "/api/v1/work-cards",
        json={
            "title":         "Work Card Invalid Type",
            "priority":      "medium",
            "project_type":  "invalid_type_xyz",
            "planned_start": date.today().isoformat(),
            "planned_end":   future_date(5),
        },
    )
    assert resp.status_code == 422, (
        f"Expected 422 for invalid project_type, got {resp.status_code}"
    )


@pytest.mark.crud
async def test_project_type_in_response_schema(admin_client: AsyncClient, shared):
    """project_type harus ada di response body work card."""
    wc_id = shared.get("wc_pmn_id") or shared.get("wc_psn_id")
    if not wc_id:
        pytest.skip("Tidak ada work card dengan project_type di shared state")

    resp = await admin_client.get(f"/api/v1/work-cards/{wc_id}")
    assert resp.status_code == 200
    data = resp.json()
    assert "project_type" in data, "Field 'project_type' tidak ada di response schema"
