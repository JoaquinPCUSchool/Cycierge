# Database

The system uses one MySQL/MariaDB database (name set in `/etc/cycierge/config.php`) with these tables, as used by the PHP and Python code:

`TBLUSER` (tenants, per-room state), `TBLLOGS` (activity log), `TBLSTAYS` and `TBLRECORD` (stay history), `TBLDAILY` (daily report data), `LOGIN_ATTEMPTS` (login throttle).

<!-- TODO: add schema.sql. Export it from the working Pi with no data in it:

     mysqldump --no-data --skip-comments -u <user> -p <database> > database/schema.sql

     Check the file has no user data or passwords before committing. -->
