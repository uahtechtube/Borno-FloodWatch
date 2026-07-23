import pytest
from app import create_app

@pytest.fixture
def client():
    app = create_app()
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_overview_endpoint(client):
    response = client.get('/api/overview')
    assert response.status_code == 200
    json_data = response.get_json()
    assert json_data['status'] == 'success'
    assert 'risk_assessment' in json_data
    assert 'current_weather' in json_data

def test_forecast_endpoint(client):
    response = client.get('/api/forecast')
    assert response.status_code == 200
    json_data = response.get_json()
    assert json_data['status'] == 'success'
    assert len(json_data['days']) == 7

def test_trends_endpoint(client):
    response = client.get('/api/rainfall-trends?range=30d')
    assert response.status_code == 200
    json_data = response.get_json()
    assert json_data['status'] == 'success'
    assert len(json_data['daily_rainfall_mm']) == 30

def test_history_endpoint(client):
    response = client.get('/api/history?search=Maiduguri')
    assert response.status_code == 200
    json_data = response.get_json()
    assert json_data['status'] == 'success'
    assert 'incidents' in json_data
