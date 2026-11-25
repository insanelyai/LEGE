
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS embedding_cache (
    text_sha256 text NOT NULL, 
    model text NOT NULL, 
    embedding vector(1024) NOT NULL, 
    PRIMARY KEY (text_sha256, model)
);