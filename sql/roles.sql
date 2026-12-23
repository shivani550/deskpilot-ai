\getenv reader_password DB_PASSWORD
\getenv auth_password AUTH_DB_PASSWORD

CREATE ROLE deskpilot_reader
    LOGIN
    NOSUPERUSER
    NOCREATEDB
    NOCREATEROLE
    PASSWORD :'reader_password';

CREATE ROLE deskpilot_auth
    LOGIN
    NOSUPERUSER
    NOCREATEDB
    NOCREATEROLE
    PASSWORD :'auth_password';

REVOKE ALL ON DATABASE deskpilot FROM PUBLIC;

GRANT CONNECT ON DATABASE deskpilot
TO deskpilot_reader, deskpilot_auth;

REVOKE ALL ON SCHEMA public FROM PUBLIC;

GRANT USAGE ON SCHEMA public
TO deskpilot_reader, deskpilot_auth;

GRANT SELECT ON
    employees,
    leave_balances,
    it_assets
TO deskpilot_reader;

GRANT SELECT ON employee_accounts
TO deskpilot_auth;