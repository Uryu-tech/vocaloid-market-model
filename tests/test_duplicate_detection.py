from voca_market.validation.hashing import duplicate_groups, sha256_file


def test_sha256_is_chunked_and_duplicates_require_different_paths(tmp_path):
    first = tmp_path / "one.wav"
    second = tmp_path / "two.wav"
    first.write_bytes(b"same content")
    second.write_bytes(b"same content")
    digest = sha256_file(first, chunk_size=2)
    groups = duplicate_groups([("1", first, digest), ("2", second, sha256_file(second))])
    assert groups == [[("1", first), ("2", second)]]
    assert duplicate_groups([("1", first, digest), ("2", first, digest)]) == []
