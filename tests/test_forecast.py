from src.forecast import evaluate_series

def test_short_series_skipped():
    assert evaluate_series([1,2,3]) is None

def test_valid_series():
    result=evaluate_series(list(range(1,25)))
    assert result['test_months']>=2
    assert result['mae_model']>=0
    assert result['mae_last_month_baseline']>=0
