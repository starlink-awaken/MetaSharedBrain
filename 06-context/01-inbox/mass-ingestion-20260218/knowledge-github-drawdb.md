---
owner: '@Worker-Antigravity'
status: DRAFT
created: 2026-02-18
Status: DRAFT
Version: 1.0
Owner: TBD
Created: 2026-02-20
Layer: L3
Type: Documentation
Authority: 06-context/INDEX.md
---


# DrawDB: Reverse Modeling Analysis

## L1: Core Capabilities

### 1.1 Schema Visualization
- **Visual Entity-Relationship (ER) Editor**: Browser-based DBER (database entity relationship) design
- **Drag-and-Drop Interface**: Create tables, relationships, constraints via UI
- **Real-time SQL Generation**: Export SQL scripts for any database dialect
- **No Account Required**: Local-first, no user registration needed
- **Schema Import/Export**: Support for various database formats

### 1.2 Database Support
- **Multi-Dialect**: PostgreSQL, MySQL, MariaDB, Oracle, SQL Server, Snowflake, BigQuery
- **Standard SQL Generation**: CREATE TABLE, ALTER TABLE, constraints, indexes
- **Relationship Types**: One-to-Many, Many-to-Many, One-to-One
- **Constraint Support**: Primary keys, foreign keys, unique, not null, default values
- **Index Definition**: B-tree, Hash, GIST, GIN indexes (depending on dialect)

### 1.3 User Experience
- **Share Function**: Optional - share diagrams via server (requires server setup)
- **Customizable Editor**: Theme, grid, snap-to-grid options
- **Keyboard Shortcuts**: Fast navigation and creation
- **Zoom & Pan**: Large diagrams remain manageable
- **Undo/Redo**: Full history for editing

### 1.4 Development Architecture
- **Client-Side**: Runs entirely in browser (no data sent to server unless sharing)
- **React-Based**: Modern UI framework for responsiveness
- **Modular Design**: Components for tables, relationships, SQL export
- **Docker Support**: Simple containerized deployment option

---

## L2: Design Patterns & Architecture

### 2.1 Visual Design Pattern

```
User Input (Drag-Drop)
    ↓
Canvas State (in-memory)
    ↓
Diagram Rendering (React components)
    ↓
SQL Generation (SQL templates)
    ↓
Export/Share
```

### 2.2 Core Entity Model

#### Table Representation
```json
{
  "id": "table_1",
  "name": "users",
  "fields": [
    {
      "id": "field_1",
      "name": "id",
      "type": "BIGINT",
      "pk": true,
      "autoincrement": true
    },
    {
      "id": "field_2",
      "name": "email",
      "type": "VARCHAR(255)",
      "unique": true,
      "nullable": false
    },
    {
      "id": "field_3",
      "name": "created_at",
      "type": "TIMESTAMP",
      "default": "CURRENT_TIMESTAMP"
    }
  ],
  "indices": [
    {
      "name": "idx_email",
      "fields": ["email"],
      "type": "BTREE"
    }
  ]
}
```

#### Relationship Representation
```json
{
  "id": "rel_1",
  "start_table_id": "users",
  "end_table_id": "posts",
  "start_field_id": "id",
  "end_field_id": "user_id",
  "type": "one_to_many",
  "on_delete": "CASCADE",
  "on_update": "CASCADE"
}
```

### 2.3 SQL Generation Pattern

**Template-Based SQL Generation**:

```
Input: Table + Fields + Relationships
    ↓
Choose Dialect (PostgreSQL, MySQL, etc.)
    ↓
Generate CREATE TABLE statements
    ↓
Generate ALTER TABLE (foreign keys, constraints)
    ↓
Generate CREATE INDEX statements
    ↓
Output: SQL script
```

Example for PostgreSQL:
```sql
CREATE TABLE users (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  email VARCHAR(255) NOT NULL UNIQUE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE posts (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  user_id BIGINT NOT NULL,
  title VARCHAR(255) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE INDEX idx_user_posts ON posts(user_id);
```

### 2.4 UI State Management Pattern

```
Canvas State
├── Tables: { id → Table }
├── Relationships: { id → Relationship }
├── Selection: { selected_id, selection_type }
├── History: [ State[], undo_index ]
├── Editor Settings:
│   ├── Theme
│   ├── Grid: { size, snap }
│   └── Display: { show_indices, show_defaults }
└── Viewport: { zoom, pan_x, pan_y }
```

### 2.5 Data Persistence Pattern

**For Phase 4 Integration**:

DrawDB stores state as JSON, allowing:
1. **Local Storage**: Browser localStorage for quick access
2. **Export to File**: `diagram.json` or `diagram.sql`
3. **Server Sync** (optional): POST to DrawDB server for sharing
4. **Version Control**: JSON diagrams can be committed to git

### 2.6 Component Architecture

```
App
├── Canvas
│   ├── TableComponent
│   │   ├── FieldRenderer
│   │   ├── ConstraintRenderer
│   │   └── IndexRenderer
│   ├── RelationshipComponent
│   │   └── LineRenderer
│   └── SelectionOverlay
├── ToolPanel
│   ├── AddTableButton
│   ├── AddFieldForm
│   └── RelationshipCreator
├── PropertyPanel
│   └── TablePropertyEditor
└── ExportPanel
    ├── SQLPreview
    └── ExportButtons
```

---

## L3: Integration Hooks & Extension Points

### 3.1 API/Configuration Contracts

#### Diagram JSON Format
```json
{
  "version": "1.0",
  "tables": [
    {
      "id": "t1",
      "name": "users",
      "fields": [...]
    }
  ],
  "relationships": [
    {
      "id": "r1",
      "start": "t1",
      "end": "t2",
      "type": "one_to_many"
    }
  ],
  "config": {
    "theme": "light",
    "sql_dialect": "postgresql"
  }
}
```

#### SQL Export API
```javascript
// Programmatic SQL generation
const diagram = new DrawDB.Diagram(json_config);
const sql = diagram.exportSQL('postgresql');
const mysql_sql = diagram.exportSQL('mysql');

// Field constraints
const field = diagram.getField('users', 'email');
field.setConstraint('unique', true);
field.setDefault("''");
```

### 3.2 Extensibility Points

#### Custom SQL Dialects
Add support for new database types:
```javascript
DrawDB.registerDialect('cassandra', {
  field_types: ['text', 'int', 'uuid', ...],
  create_table_template: (table) => `CREATE TABLE ...`,
  create_index_template: (index) => `CREATE INDEX ...`,
  constraint_templates: {...}
});
```

#### Custom Visualization
Add domain-specific diagram elements:
```javascript
DrawDB.registerComponent('PartitionKey', {
  icon: '🔑',
  properties: ['partition_key', 'sort_key'],
  render: (field) => { /* render logic */ }
});
```

### 3.3 Integration with Other Tools

#### With ORM Frameworks
```python
# Import DrawDB schema → Generate ORM models
schema_json = load_drawdb_diagram('schema.json')
models = orm.generate_models(schema_json)  # SQLAlchemy, Pydantic models
```

#### With Migration Tools
```bash
# Export DrawDB → Alembic migration
drawdb export schema.json --to alembic > migration.py
alembic upgrade head
```

#### With Data Pipelines
```javascript
// Use DrawDB schema for data validation
const schema = DrawDB.loadDiagram('pipeline_schema.json');
const validator = new DrawDB.Validator(schema);
if (validator.validate(incoming_data)) {
  // Process
}
```

### 3.4 Configuration Options

```json
{
  "canvas": {
    "grid_size": 20,
    "snap_to_grid": true,
    "show_grid": true
  },
  "export": {
    "dialect": "postgresql",
    "include_indices": true,
    "include_comments": true,
    "generate_migrations": false
  },
  "ui": {
    "theme": "light|dark",
    "font_size": 12,
    "connection_line_style": "curved|straight"
  },
  "sharing": {
    "server_url": "https://drawdb.app/api",
    "auto_save": true
  }
}
```

### 3.5 Observable Hooks

**Metrics/Events**:
- Diagram complexity (table count, relationship density)
- Export format distribution (SQL dialects used)
- User interactions (table creation rate, relationship additions)
- Export size (SQL script size, JSON diagram size)
- Performance (render time, export time for large diagrams)

---

## L4: Phase 4 Retrieval Integration Insights

### **CRITICAL FOR PHASE 4**: Schema-Driven Retrieval

DrawDB's patterns enable **schema-aware document retrieval**.

### 4.1 Schema as Retrieval Context

**Problem**: How to structure data for Phase 4 retrieval?

**Solution**: Use DrawDB patterns to define Phase 4 data schema

```
Phase 4 Entities
├── Document
│   ├── id (PK)
│   ├── source_url
│   ├── text_content
│   ├── embedding_vector
│   └── metadata_json
├── Entity (extracted from documents)
│   ├── id (PK)
│   ├── type (person, org, concept)
│   ├── name
│   ├── embedding_vector
│   └── document_id (FK)
├── Relationship
│   ├── source_entity_id (FK)
│   ├── target_entity_id (FK)
│   └── relationship_type
└── Query
    ├── id (PK)
    ├── user_query
    ├── retrieved_document_ids
    └── result_quality_score
```

**Generate with DrawDB**: Visual design → SQL → PostgreSQL

### 4.2 SQL-Driven Retrieval Queries

**Using DrawDB Schema**:

```sql
-- Find documents related to query topic
SELECT d.* 
FROM Document d
JOIN Entity e ON d.id = e.document_id
WHERE e.type = 'concept' 
  AND e.embedding_vector <-> query_embedding < 0.3
LIMIT 10;

-- Find documents that mention specific people
SELECT DISTINCT d.*
FROM Document d
JOIN Entity e ON d.id = e.document_id
WHERE e.type = 'person' 
  AND e.name IN ('Alice', 'Bob')
ORDER BY d.created_at DESC;

-- Relationship-based retrieval (like Rowboat)
SELECT target_d.*
FROM Document source_d
JOIN Entity source_e ON source_d.id = source_e.document_id
JOIN Relationship r ON source_e.id = r.source_entity_id
JOIN Entity target_e ON r.target_entity_id = target_e.id
JOIN Document target_d ON target_e.document_id = target_d.id
WHERE source_d.id = 123  -- Find related documents
LIMIT 20;
```

### 4.3 Indexing Strategy

**DrawDB helps visualize indices**:

```
Key indices for Phase 4:
├── Embedding Index
│   └── CREATE INDEX idx_embedding ON Entity 
         USING ivfflat (embedding_vector vector_cosine_ops);
├── Text Search Index
│   └── CREATE INDEX idx_fulltext ON Document 
         USING GIN (to_tsvector('english', text_content));
├── Foreign Key Index
│   └── (auto-created by DrawDB)
└── Composite Indices
    └── CREATE INDEX idx_entity_type_doc 
        ON Entity(type, document_id);
```

### 4.4 Schema Evolution

**DrawDB pattern for Phase 4 development**:

1. **Initial Schema**: Document + Entity + Relationship
2. **First Iteration**: Add embedding_vector to Entity
3. **Second Iteration**: Add full_text_index to Document
4. **Third Iteration**: Add Query table to track retrieval effectiveness
5. **Fourth Iteration**: Add metadata_json for flexible attributes

**Each iteration**: Update DrawDB diagram → Export new SQL → Run migration

### 4.5 Data Validation Schema

**DrawDB constraints for data quality**:

```json
{
  "tables": {
    "Document": {
      "fields": {
        "source_url": {
          "type": "VARCHAR(2048)",
          "nullable": false,
          "unique": true,
          "comment": "Must be valid URL"
        },
        "embedding_vector": {
          "type": "vector(1536)",
          "nullable": true,
          "comment": "OpenAI embedding dimension"
        }
      }
    },
    "Entity": {
      "fields": {
        "type": {
          "type": "ENUM('person', 'org', 'concept')",
          "nullable": false
        },
        "embedding_vector": {
          "type": "vector(384)",
          "comment": "Domain-specific embedding"
        }
      }
    }
  }
}
```

### 4.6 Monitoring Metrics via Schema

**Track Phase 4 health via DrawDB schema queries**:

```sql
-- Document coverage
SELECT COUNT(*) as total_docs, 
       COUNT(embedding_vector) as embedded_docs
FROM Document;

-- Entity extraction quality
SELECT type, COUNT(*) as count, 
       AVG(embedding_vector <-> avg_embedding) as avg_distance
FROM Entity
GROUP BY type;

-- Query retrieval effectiveness
SELECT COUNT(*) as total_queries,
       AVG(result_quality_score) as avg_quality,
       PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY result_quality_score) as p95
FROM Query;
```

---

## Key Takeaways

1. **Schema-first design**: Visual schema → SQL generation → implementation
2. **Multi-dialect support**: Phase 4 can run on PostgreSQL, Snowflake, BigQuery
3. **Constraints matter**: Enforce data quality via database constraints
4. **Indexing strategy**: DrawDB helps visualize what to index
5. **Relationship modeling**: ER diagrams clarify entity relationships
6. **Version control**: JSON schemas can be committed to git

---

## Implementation Notes for SharedBrain Phase 4

- **Design Phase 4 Schema**: Use DrawDB to visualize Document-Entity-Relationship model
- **Export to SQL**: Generate migration scripts from DrawDB diagrams
- **Index Planning**: Use DrawDB to identify indexing strategy (embedding, fulltext, FK)
- **Constraint Definition**: DrawDB defines data quality rules (NOT NULL, UNIQUE, etc.)
- **Monitoring Queries**: Write SQL queries using DrawDB schema for health metrics
- **Evolution Path**: Use DrawDB to track schema changes across Phase 4 iterations
