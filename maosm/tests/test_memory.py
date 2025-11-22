
def test_qdrant_memory_initialization(qdrant_memory_instance):
    """
    Tests that the QdrantMemory client initializes and creates collections using a session-scoped fixture.
    """
    memory = qdrant_memory_instance
    memory.initialize_collections()

    client = memory.get_client()
    collections_response = client.get_collections()

    existing_collections = {col.name for col in collections_response.collections}

    assert memory.collections["plans"] in existing_collections
    assert memory.collections["tasks"] in existing_collections
    assert memory.collections["episodic"] in existing_collections
    assert memory.collections["semantic"] in existing_collections
    assert memory.collections["tools"] in existing_collections
