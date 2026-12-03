import numpy as np
import server

client = server.app.test_client()


class FakeTokenizer:
    word_index = {"to": 1, "be": 2, "or": 3, "not": 4, "the": 5}

    def texts_to_sequences(self, texts):
        return [[self.word_index[w] for w in texts[0].split() if w in self.word_index]]


class FakeModel:
    def predict(self, seq, verbose=0):
        assert seq.shape == (1, 4)
        return np.array([[0, .1, .2, .3, .25, .15]])


def test_pad():
    assert server.pad([1], 3).tolist() == [[0, 0, 1]]
    assert server.pad([1, 2, 3, 4], 3).tolist() == [[2, 3, 4]]


def test_bad_requests():
    server.model = None
    assert client.get("/status").get_json() == {"ready": False}
    assert client.post("/predict", data="x").status_code == 400
    assert client.post("/predict", json={"text": 5}).status_code == 400
    assert client.post("/predict", json={"text": "a" * 201}).status_code == 400
    assert client.post("/predict", json={"text": "to be"}).status_code == 503


def test_prediction():
    server.model, server.tokenizer, server.max_len = FakeModel(), FakeTokenizer(), 5
    body = client.post("/predict", json={"text": "to be"}).get_json()
    assert body["predictions"][0] == {"word": "or", "prob": 30.0}
    server.model = None
