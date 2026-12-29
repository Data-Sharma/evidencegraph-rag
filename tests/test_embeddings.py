import math

import pytest

import evidencegraph.embeddings.sentence_transformers as sentence_module
from evidencegraph.embeddings import (
    EmbeddingConfig,
    EmbeddingEncoder,
    FakeEmbeddingEncoder,
    SentenceTransformersEncoder,
    cosine_similarity,
    normalize_vector,
    validate_vector,
)


def test_config_defaults_and_validation():
    config = EmbeddingConfig()
    assert config.model_name == "sentence-transformers/all-MiniLM-L6-v2"
    assert config.revision == "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
    assert config.device == "cpu"
    assert config.batch_size == 32
    assert config.expected_dimension == 384
    with pytest.raises(ValueError, match="batch_size"):
        EmbeddingConfig(batch_size=0)
    with pytest.raises(ValueError, match="model_name"):
        EmbeddingConfig(model_name=" ")
    with pytest.raises(ValueError, match="revision"):
        EmbeddingConfig(model_name="test-model", revision=" ")


def test_vector_validation_and_normalization():
    assert validate_vector([1, 2], 2) == (1.0, 2.0)
    normalized = normalize_vector([3, 4], 2)
    assert normalized == pytest.approx((0.6, 0.8))
    assert math.sqrt(sum(value * value for value in normalized)) == pytest.approx(1.0)


def test_cosine_similarity_identical_orthogonal_and_zero():
    assert cosine_similarity([1, 0], [1, 0]) == pytest.approx(1.0)
    assert cosine_similarity([1, 0], [0, 1]) == pytest.approx(0.0)
    assert cosine_similarity([0, 0], [1, 0]) == 0.0
    with pytest.raises(ValueError, match="zero vector"):
        normalize_vector([0, 0])


def test_invalid_dimensions_and_non_finite_values():
    with pytest.raises(ValueError, match="dimension"):
        validate_vector([1, 2], 3)
    with pytest.raises(ValueError, match="non-finite"):
        validate_vector([1, float("nan")])
    with pytest.raises(ValueError, match="non-finite"):
        validate_vector([1, float("inf")])
    with pytest.raises(ValueError, match="dimension"):
        cosine_similarity([1, 0], [1, 0, 0])


def test_empty_inputs_are_supported_and_explicit():
    assert validate_vector([]) == ()
    with pytest.raises(ValueError, match="zero vector"):
        normalize_vector([])
    encoder = FakeEmbeddingEncoder(EmbeddingConfig(model_name="fake", expected_dimension=4))
    assert encoder.encode_documents([]).vectors == ()


def test_fake_encoder_is_deterministic_and_supports_predictable_vectors():
    config = EmbeddingConfig(model_name="fake", expected_dimension=3)
    encoder = FakeEmbeddingEncoder(
        config,
        document_vectors={"known": (1, 0, 0)},
        query_vectors={"query": (1, 0, 0)},
    )
    batch = encoder.encode_documents(["known", "other"])
    assert batch.metadata.dimension == 3
    assert batch.vectors[0] == (1.0, 0.0, 0.0)
    assert batch.vectors[1] == FakeEmbeddingEncoder(config).encode_documents(["other"]).vectors[0]
    assert encoder.encode_query("query") == (1.0, 0.0, 0.0)


class MockSentenceTransformer:
    def __init__(self, dimension: int = 3):
        self.dimension = dimension
        self.calls: list[dict] = []

    def get_sentence_embedding_dimension(self) -> int:
        return self.dimension

    def encode(self, texts, **kwargs):
        self.calls.append({"texts": texts, **kwargs})
        return [[1.0, 2.0, 2.0] for _ in texts]


def test_sentence_transformers_adapter_is_lazy_and_protocol_compatible():
    model = MockSentenceTransformer()
    created: list[tuple] = []

    def factory(model_name, **kwargs):
        created.append((model_name, kwargs))
        return model

    config = EmbeddingConfig(
        model_name="test-model",
        revision="test-revision",
        expected_dimension=3,
        batch_size=2,
    )
    encoder: EmbeddingEncoder = SentenceTransformersEncoder(config, factory)
    assert created == []
    assert encoder.metadata.model_name == "test-model"
    assert created == [("test-model", {"device": "cpu", "revision": "test-revision"})]


def test_non_default_model_requires_an_explicit_revision():
    with pytest.raises(ValueError, match="explicit revision"):
        SentenceTransformersEncoder(
            EmbeddingConfig(model_name="custom/model", expected_dimension=3),
            lambda *args, **kwargs: MockSentenceTransformer(),
        )


def test_sentence_transformers_adapter_prefers_current_dimension_api():
    class CurrentApiModel(MockSentenceTransformer):
        def get_embedding_dimension(self) -> int:
            return self.dimension

        def get_sentence_embedding_dimension(self) -> int:
            raise AssertionError("deprecated dimension API should not be used")

    encoder = SentenceTransformersEncoder(
        EmbeddingConfig(model_name="test-model", revision="test-revision", expected_dimension=3),
        lambda model_name, **kwargs: CurrentApiModel(),
    )

    assert encoder.metadata.dimension == 3


def test_sentence_transformers_adapter_forwards_batches_and_normalizes():
    model = MockSentenceTransformer()
    encoder = SentenceTransformersEncoder(
        EmbeddingConfig(
            model_name="test-model",
            revision="test-revision",
            expected_dimension=3,
            batch_size=2,
        ),
        lambda model_name, **kwargs: model,
    )
    batch = encoder.encode_documents(["one", "two"])
    assert len(batch.vectors) == 2
    assert batch.vectors[0] == pytest.approx((1 / 3, 2 / 3, 2 / 3))
    assert model.calls[0]["batch_size"] == 2
    query = encoder.encode_query("query")
    assert query == pytest.approx((1 / 3, 2 / 3, 2 / 3))
    assert model.calls[1]["batch_size"] == 1


def test_sentence_transformers_adapter_empty_documents_do_not_load_model():
    created = []
    encoder = SentenceTransformersEncoder(
        EmbeddingConfig(model_name="test-model", revision="test-revision", expected_dimension=3),
        lambda *args, **kwargs: created.append(True),
    )
    result = encoder.encode_documents([])
    assert result.vectors == ()
    assert result.metadata.dimension == 3
    assert created == []


def test_sentence_transformers_adapter_validates_dimension_and_values():
    with pytest.raises(ValueError, match="dimension"):
        SentenceTransformersEncoder(
            EmbeddingConfig(
                model_name="test-model", revision="test-revision", expected_dimension=4
            ),
            lambda *args, **kwargs: MockSentenceTransformer(3),
        ).encode_query("query")

    class InvalidModel(MockSentenceTransformer):
        def encode(self, texts, **kwargs):
            return [[float("nan"), 0.0, 1.0] for _ in texts]

    with pytest.raises(ValueError, match="non-finite"):
        SentenceTransformersEncoder(
            EmbeddingConfig(
                model_name="test-model", revision="test-revision", expected_dimension=3
            ),
            lambda *args, **kwargs: InvalidModel(),
        ).encode_query("query")


def test_sentence_transformers_adapter_handles_array_like_single_query_output():
    class ArrayLikeModel(MockSentenceTransformer):
        def encode(self, texts, **kwargs):
            return ((1.0, 2.0, 2.0),)

    encoder = SentenceTransformersEncoder(
        EmbeddingConfig(model_name="test-model", revision="test-revision", expected_dimension=3),
        lambda *args, **kwargs: ArrayLikeModel(),
    )
    assert encoder.encode_query("query") == pytest.approx((1 / 3, 2 / 3, 2 / 3))


def test_failed_model_validation_does_not_leave_partial_initialization():
    models = [MockSentenceTransformer(2), MockSentenceTransformer(3)]
    encoder = SentenceTransformersEncoder(
        EmbeddingConfig(model_name="test-model", revision="test-revision", expected_dimension=3),
        lambda *args, **kwargs: models.pop(0),
    )
    with pytest.raises(ValueError, match="does not match expected"):
        encoder.encode_query("query")
    assert encoder.encode_query("query") == pytest.approx((1 / 3, 2 / 3, 2 / 3))


def test_sentence_transformers_adapter_reports_missing_dependency(monkeypatch):
    def missing_module(name):
        raise ModuleNotFoundError(name)

    monkeypatch.setattr(sentence_module.importlib, "import_module", missing_module)
    with pytest.raises(RuntimeError, match="optional 'semantic' dependency"):
        SentenceTransformersEncoder(
            EmbeddingConfig(model_name="test-model", revision="test-revision", expected_dimension=3)
        ).encode_query("query")
