"""Cosine-similarity retrieval over the plan descriptions.

The notebook uses a FAISS IndexFlatIP on L2-normalised vectors, which is an exact cosine search. With 125 plans
the same exact search in NumPy is just as fast and needs no FAISS install, so this module does that."""
import numpy as np


def normalize(x: np.ndarray) -> np.ndarray:
    x = np.asarray(x, dtype="float32")
    return x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-12)


class PlanIndex:
    def __init__(self, embed, descriptions):
        """embed: a function from a list of texts to an [n, d] array (e.g. SentenceTransformer.encode)."""
        self.embed = embed
        self.descriptions = list(descriptions)
        self.vectors = normalize(embed(self.descriptions))

    def search(self, query: str, k: int = 5, allowed=None):
        """[(plan index, cosine score)] for the k most similar plans, best first. `allowed` limits the search to
        those plan indices; fewer than k results come back when fewer plans are allowed."""
        scores = self.vectors @ normalize(self.embed([query]))[0]
        order = [int(i) for i in np.argsort(-scores)]
        if allowed is not None:
            allowed = set(allowed)
            order = [i for i in order if i in allowed]
        return [(i, float(scores[i])) for i in order[:k]]
