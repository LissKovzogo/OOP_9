import pytest
import math
import queue
import threading
from oop_9.Zadania.z1 import SinSeriesProducer, SumConsumer


@pytest.fixture
def valid_params():
    return {"x": 1.4, "epsilon": 1e-7}


def test_calculate_term():
    x = 1.4
    producer = SinSeriesProducer(x, 1e-7, queue.Queue(), threading.Event())

    term_0 = producer._calculate_term(0)
    assert math.isclose(term_0, x, rel_tol=1e-9)

    term_1 = producer._calculate_term(1)
    expected_1 = -(x ** 3) / 6
    assert math.isclose(term_1, expected_1, rel_tol=1e-9)


def test_producer_stops_on_epsilon():
    x = 1.4
    eps = 1e-3
    q = queue.Queue()
    stop_event = threading.Event()

    producer = SinSeriesProducer(x, eps, q, stop_event)
    producer.run()

    assert stop_event.is_set() is True

    items = list(q.queue)
    assert items[-1] is None
    for val in items[:-1]:
        assert abs(val) >= eps


def test_consumer_sums_correctly():
    q = queue.Queue()
    stop_event = threading.Event()
    consumer = SumConsumer(q, stop_event)

    test_data = [1.0, 0.5, -0.2, 0.1]
    for val in test_data:
        q.put(val)
    q.put(None)

    consumer.run()

    expected_sum = sum(test_data)
    assert math.isclose(consumer.total_sum, expected_sum, rel_tol=1e-9)


def test_full_integration(valid_params):
    x = valid_params["x"]
    eps = valid_params["epsilon"]

    q = queue.Queue()
    stop_event = threading.Event()

    producer = SinSeriesProducer(x, eps, q, stop_event)
    consumer = SumConsumer(q, stop_event)

    producer.start()
    consumer.start()

    producer.join(timeout=5)
    consumer.join(timeout=5)

    assert not producer.is_alive()
    assert not consumer.is_alive()

    expected_sin = math.sin(x)
    assert abs(consumer.total_sum - expected_sin) < 1e-6