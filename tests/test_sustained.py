from smart_grid.detectors import SustainedShiftDetector


def test_shift_requires_consecutive_same_direction_readings():
    detector = SustainedShiftDetector(116, 124, 3)
    sequence = [125, 125, None, 125, 115, 115, 115, 115, 120]
    assert [detector.update(i, v) is not None for i, v in enumerate(sequence)] == [
        False, False, False, False, False, False, True, True, False]
