-- 1. Ensure the user exists (skip if already exists)
DO
$do$
BEGIN
   IF NOT EXISTS (
      SELECT FROM pg_catalog.pg_roles
      WHERE rolname = 'hitrac') THEN
      CREATE USER hitrac WITH PASSWORD '@pass1234';
   END IF;
END
$do$;

-- 2. Grant all privileges on the database
GRANT ALL PRIVILEGES ON DATABASE jrec TO hitrac;

-- 3. Connect to the jrec database
\c jrec;

-- 4. Grant privileges on the public schema
GRANT ALL PRIVILEGES ON SCHEMA public TO hitrac;

-- 5. Allow user to create tables, sequences, and functions if needed
ALTER USER hitrac CREATEDB;
ALTER USER hitrac CREATEROLE;

-- 6. Optional: confirm roles and privileges
\du
\l
