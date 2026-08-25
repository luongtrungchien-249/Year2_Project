import pytest
from httpx import AsyncClient, ASGITransport
from app.infra.web.app import app

@pytest.mark.asyncio
async def test_health_endpoint():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/healthz")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "calculate" in data["tools_loaded"]

@pytest.mark.asyncio
async def test_config_endpoints():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # GET config
        get_res = await client.get("/api/v1/config")
        assert get_res.status_code == 200
        config_data = get_res.json()
        assert "model" in config_data

        # POST config
        post_res = await client.post(
            "/api/v1/config",
            json={
                "model": "mock",
                "api_key": "mock-key",
                "temperature": 0.5,
                "max_tokens": 1000
            }
        )
        assert post_res.status_code == 200
        saved_config = post_res.json()
        assert saved_config["model"] == "mock"
        assert saved_config["temperature"] == 0.5

@pytest.mark.asyncio
async def test_agent_streaming_endpoint():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Ensure config is set to mock
        await client.post("/api/v1/config", json={"model": "mock", "api_key": "mock"})

        response = await client.post(
            "/api/v1/agent/run",
            json={
                "message": "Tính biểu thức: 10 + 20",
                "history": []
            }
        )
        assert response.status_code == 200
        assert "text/event-stream" in response.headers.get("content-type", "")
        text = response.text
        assert "data:" in text
        assert "calculate" in text or "30" in text
