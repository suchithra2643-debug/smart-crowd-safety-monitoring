from src.risk_engine import assess_risk

def test_low_risk():
    result = assess_risk(10, capacity=100)
    assert result["density"] == "Low"
    assert result["risk_level"] == "Low"

def test_medium_density():
    result = assess_risk(50, capacity=100)
    assert result["density"] == "Medium"
    assert result["risk_level"] == "Medium"

def test_high_density():
    result = assess_risk(80, capacity=100)
    assert result["density"] == "High"
    assert result["risk_level"] == "High"

def test_capacity_reached():
    result = assess_risk(100, capacity=100)
    assert result["density"] == "Critical"
    assert result["risk_level"] == "Critical"

def test_growth_increases_score():
    calm = assess_risk(50, previous_count=50, capacity=100)
    rising = assess_risk(60, previous_count=50, capacity=100)
    assert rising["risk_score"] > calm["risk_score"]
