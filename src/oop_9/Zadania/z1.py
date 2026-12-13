import threading
import queue
import math


class SinSeriesProducer(threading.Thread):
    def __init__(self, x, epsilon, data_queue, stop_event):
        super().__init__()
        self.x = x
        self.epsilon = epsilon
        self.queue = data_queue
        self.stop_event = stop_event
        self.name = "Producer"

    def _calculate_term(self, n):
        return ((-1) ** n) * (self.x ** (2 * n + 1)) / math.factorial(2 * n + 1)

    def run(self):
        n = 0
        while not self.stop_event.is_set():
            term = self._calculate_term(n)

            if abs(term) < self.epsilon:
                self.stop_event.set()
                break

            self.queue.put(term)
            n += 1

        self.queue.put(None)


class SumConsumer(threading.Thread):
    def __init__(self, data_queue, stop_event):
        super().__init__()
        self.queue = data_queue
        self.stop_event = stop_event
        self.total_sum = 0.0
        self.name = "Consumer"

    def run(self):
        while True:
            item = self.queue.get()

            if item is None:
                self.queue.task_done()
                break

            self.total_sum += item
            self.queue.task_done()


def main():
    x = 1.4
    epsilon = 1e-7

    q = queue.Queue()
    stop_event = threading.Event()

    producer = SinSeriesProducer(x, epsilon, q, stop_event)
    consumer = SumConsumer(q, stop_event)

    producer.start()
    consumer.start()

    producer.join()
    consumer.join()

    print(f"Вычисленное значение S: {consumer.total_sum:.10f}")
    print(f"Эталонное значение sin(x): {math.sin(x):.10f}")
    print(f"Разница: {abs(consumer.total_sum - math.sin(x)):.10e}")


if __name__ == "__main__":
    main()