
class GeneRegistry:
    """
    GENE Fragment Registry (RFC-012).
    Manages logical snippets for dynamic prompt assembly.
    """

    def __init__(self, memory):
        self.memory = memory

    def register_gene(self, gene_id: str, name: str, gene_type: str, description: str, version: str, author: str):
        """Registers a high-level gene entity."""
        self.memory.execute_write(
            "INSERT OR REPLACE INTO genes (gene_id, name, type, description, version, author) VALUES (?, ?, ?, ?, ?, ?)",
            (gene_id, name, gene_type, description, version, author)
        )

    def add_fragment(self, gene_id: str, key: str, content: str, priority: int = 0):
        """Adds or updates a logical fragment within a gene."""
        self.memory.execute_write(
            "INSERT INTO gene_fragments (gene_id, fragment_key, content, priority) VALUES (?, ?, ?, ?)",
            (gene_id, key, content, priority)
        )

    def get_gene_content(self, gene_id: str) -> dict[str, str]:
        """Retrieves all fragments for a gene, ordered by priority."""
        res = self.memory.execute_read(
            "SELECT fragment_key, content FROM gene_fragments WHERE gene_id = ? ORDER BY priority ASC",
            (gene_id,)
        )
        return {r['fragment_key']: r['content'] for r in res}

    def get_fragment(self, gene_id: str, key: str) -> str | None:
        """Retrieves a specific fragment."""
        res = self.memory.execute_read(
            "SELECT content FROM gene_fragments WHERE gene_id = ? AND fragment_key = ?",
            (gene_id, key)
        )
        return res[0]['content'] if res else None

if __name__ == "__main__":
    print("Gene Registry Module Initialized.")
