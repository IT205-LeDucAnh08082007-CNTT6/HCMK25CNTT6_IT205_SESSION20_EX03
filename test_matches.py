from bai03 import determine_winner

def test_team_a_wins():
    """Test trường hợp Đội A chiến thắng"""
    match = {
        "match_id": "M01",
        "team_a": "T1",
        "team_b": "GenG",
        "score_a": 2,
        "score_b": 0,
        "status": "Completed"
    }
    assert determine_winner(match) == "T1"

def test_match_draw():
    """Test trường hợp hai đội hòa nhau"""
    match = {
        "match_id": "M02",
        "team_a": "T1",
        "team_b": "GenG",
        "score_a": 1,
        "score_b": 1,
        "status": "Completed"
    }
    assert determine_winner(match) == "Draw"

def test_match_pending():
    """Test trường hợp trận đấu chưa diễn ra"""
    match = {
        "match_id": "M03",
        "team_a": "T1",
        "team_b": "GenG",
        "score_a": 0,
        "score_b": 0,
        "status": "Pending"
    }
    assert determine_winner(match) == "Not Started"