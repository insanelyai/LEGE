CREATE TABLE IF NOT EXISTS sources (
  id text PRIMARY KEY,
  kind text NOT NULL,
  title text NOT NULL,
  date date,
  url text,
  summary text,
  in_search boolean NOT NULL,
  in_ai boolean NOT NULL,
  sha256 text NOT NULL
);

CREATE TABLE IF NOT EXISTS source_chunks (
  id text PRIMARY KEY,
  source_id text NOT NULL REFERENCES sources ON DELETE CASCADE,
  seq int NOT NULL,
  heading text,
  body text NOT NULL,
  pages jsonb,
  refs text[] NOT NULL DEFAULT '{}',  -- sections this chunk is about: {"BNSS 35","CrPC 41A"}
  embedding vector(1024) NOT NULL,
  tsv tsvector GENERATED ALWAYS AS (
    setweight(to_tsvector('english', coalesce(heading, '')), 'A') ||
    setweight(to_tsvector('english', body), 'B')
  ) STORED
);

-- refs was added after the first load: CREATE TABLE IF NOT EXISTS doesn't change an existing table, this does.
ALTER TABLE source_chunks ADD COLUMN IF NOT EXISTS refs text[] NOT NULL DEFAULT '{}';

CREATE INDEX IF NOT EXISTS source_chunks_source ON source_chunks (source_id);
CREATE INDEX IF NOT EXISTS source_chunks_tsv ON source_chunks USING gin (tsv);
CREATE INDEX IF NOT EXISTS source_chunks_refs ON source_chunks USING gin (refs);

CREATE TABLE IF NOT EXISTS law_mapping (
  source_id   text NOT NULL REFERENCES sources ON DELETE CASCADE,
  new_act     text NOT NULL,          -- BNS | BNSS | BSA
  new_sec     text,                   -- NULL when the old section was omitted
  new_heading text,
  old_act     text NOT NULL,          -- IPC | CrPC | IEA
  old_sec     text,                   -- NULL when the new section was added
  old_heading text,
  kind        text NOT NULL,          -- mapped | added | omitted
  text_page   text,                   -- page of the book's comparative text
  sources     jsonb NOT NULL          -- which chart pages it came from
);
CREATE INDEX IF NOT EXISTS law_mapping_old ON law_mapping (old_act, upper(old_sec));
CREATE INDEX IF NOT EXISTS law_mapping_new ON law_mapping (new_act, upper(new_sec));