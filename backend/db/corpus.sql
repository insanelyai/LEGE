
DROP TABLE IF EXISTS corpus, chunks, amendments, provisions, documents CASCADE;

CREATE TABLE corpus (
    id int PRIMARY KEY CHECK (id = 1),
    version text NOT NULL,
    embed_model text NOT NULL, 
    loaded_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE documents (
    doc text PRIMARY KEY,
    title text NOT NULL, 
    as_of date,
    source_sha256 text NOT NULL, 
    run text NOT NULL
);

CREATE TABLE provisions (
    id text PRIMARY KEY,
    doc text NOT NULL REFERENCES documents,
    kind text NOT NULL, 
    parent text,
    seq int NOT NULL, 
    number text,
    heading text,
    citation text,
    citation_key text, 
    section_id text,
    path jsonb NOT NULL, 
    text text NOT NULL, 
    text_marked text NOT NULL, 
    status text NOT NULL, 
    markers jsonb NOT NULL,
    footnotes text[] NOT NULL,
    pending_notes jsonb NOT NULL,
    pages jsonb NOT NULL,
    as_of date,
    in_force_from date
);

CREATE INDEX provisions_citation_key ON provisions (citation_key);
CREATE INDEX provisions_parent ON provisions (parent);
CREATE INDEX provisions_section ON provisions (section_id);
CREATE UNIQUE INDEX provisions_order ON provisions (doc, seq);

CREATE TABLE amendments (
    id text PRIMARY KEY, 
    doc text NOT NULL REFERENCES documents,
    provisions text[] NOT NULL, 
    data jsonb NOT NULL
);
CREATE INDEX amendements_provisions ON amendments USING gin (provisions);

CREATE TABLE chunks(
    id text PRIMARY KEY, 
    doc text NOT NULL REFERENCES documents,
    citation text NOT NULL, 
    provisions text[] NOT NULL, 
    section_id text NOT NULL, 
    breadcrumb text NOT NULL,
    body text NOT NULL, 
    text text NOT NULL,
    pages jsonb NOT NULL,
    as_of date,
    in_force_from date,
    in_ai boolean NOT NULL,
    embedding vector(1024) NOT NULL,
    tsv tsvector GENERATED ALWAYS AS (
        setweight(to_tsvector('english', breadcrumb), 'A') || setweight(to_tsvector('english', body), 'B')
    ) STORED
);

CREATE INDEX chunks_tsv ON chunks USING gin(tsv);
CREATE INDEX chunks_section ON chunks (section_id);