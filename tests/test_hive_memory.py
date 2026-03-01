import os

from hive_memory import HiveMemory


def test_hive_memory_transaction():
    db_path = "test_hive_memory.db"
    if os.path.exists(db_path):
        os.remove(db_path)

    memory = HiveMemory(db_path)

    # Test Write
    memory.execute_write(
        "INSERT INTO agents (agent_id, eu_balance) VALUES (?, ?)", ("agent-1", 100.0)
    )

    # Test Read
    results = memory.execute_read("SELECT * FROM agents WHERE agent_id = ?", ("agent-1",))
    assert len(results) == 1
    assert results[0]["eu_balance"] == 100.0

    # Test Rollback
    try:
        with memory.transaction() as cursor:
            cursor.execute("UPDATE agents SET eu_balance = 50.0 WHERE agent_id = 'agent-1'")
            raise ValueError("Simulated failure")
    except ValueError:
        pass

    # Verify rollback
    results = memory.execute_read("SELECT * FROM agents WHERE agent_id = ?", ("agent-1",))
    assert results[0]["eu_balance"] == 100.0  # Should not be 50.0

    if os.path.exists(db_path):
        os.remove(db_path)
