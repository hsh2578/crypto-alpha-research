"""윈도우 이식: multiprocessing.Pool(fork) 대신 같은 순서로 차례 실행. 시드가 고정돼 결과는 같고 시간만 길어진다."""


class Pool:
    def __init__(self, *a, **k):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def map(self, f, it, chunksize=None):
        return [f(x) for x in it]

    imap = imap_unordered = map

    def starmap(self, f, it, chunksize=None):
        return [f(*x) for x in it]
