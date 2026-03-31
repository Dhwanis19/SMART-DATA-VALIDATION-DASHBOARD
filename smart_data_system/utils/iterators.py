class DatasetIterator:
    """Custom iterator that iterates over dataset rows one at a time."""

    def __init__(self, data):
        self._data = data
        self._index = 0

    def __iter__(self):
        return self

    def __next__(self):
        if self._index >= len(self._data):
            raise StopIteration
        row = self._data[self._index]
        self._index += 1
        return row

    def reset(self):
        self._index = 0
