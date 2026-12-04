
from functools import lru_cache

from sentence_transformers import SentenceTransformer
from sentence_transformers import util


@lru_cache(maxsize=1)
def load_embedding_model():
    return SentenceTransformer(
        "all-MiniLM-L6-v2"
    )


def find_related_claims(claims, threshold=0.45):
    if len(claims) < 2:
        return []

    model = load_embedding_model()

    texts = [
        claim["claim"]
        for claim in claims
    ]

    embeddings = model.encode(
        texts,
        convert_to_tensor=True,
        normalize_embeddings=True
    )

    similarities = util.cos_sim(
        embeddings,
        embeddings
    )

    related_pairs = []

    for i in range(len(claims)):
        for j in range(i + 1, len(claims)):

            if claims[i]["source"] == claims[j]["source"]:
                continue

            score = float(similarities[i][j])

            if score >= threshold:
                related_pairs.append({
                    "claim_a": claims[i],
                    "claim_b": claims[j],
                    "similarity": round(score, 4)
                })

    return sorted(
        related_pairs,
        key=lambda pair: pair["similarity"],
        reverse=True
    )

