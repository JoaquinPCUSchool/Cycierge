# Database

The system uses one MySQL/MariaDB database (name set in `/etc/cycierge/config.php`) with these tables, as used by the PHP and Python code:

`TBLUSER` (tenants, per-room state), `TBLLOGS` (activity log), `TBLSTAYS` and `TBLRECORD` (stay history), `TBLDAILY` (daily report data), `LOGIN_ATTEMPTS` (login throttle).

The full schema (no data) is in [`schema.sql`](schema.sql). Import it with: `mysql -u <user> -p <database> < schema.sql`
