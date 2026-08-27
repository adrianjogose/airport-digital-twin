
import pytest
from hypothesis import given
from hypothesis import strategies as st

from src.airport_digital_twin.domain.operations.value_objects import DelayMinutes, FlightId


def test_flight_id_valid():
    assert FlightId("FL123").value == "FL123"

def test_flight_id_invalid():
    with pytest.raises(ValueError): FlightId("FL-123")

@given(st.floats(min_value=0.0, max_value=1000.0))
def test_delay_minutes_property(val):
    assert DelayMinutes(val).value == val
