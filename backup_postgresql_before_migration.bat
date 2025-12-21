@echo off
REM PostgreSQL Backup Script - Before SaaS Migration
REM Created: 2025-12-22

echo ========================================
echo PostgreSQL EDINET Database Backup
echo ========================================

REM Set date for filename
set TODAY=%date:~-4%-%date:~4,2%-%date:~7,2%

REM Create backup directory if not exists
if not exist "postgresql_backups" mkdir postgresql_backups

echo.
echo Backing up complete database...
docker exec -t edinet-postgres pg_dump -U postgres edinet > "postgresql_backups\edinet_complete_%TODAY%.sql"

echo Backing up edinet_master table...
docker exec -t edinet-postgres pg_dump -U postgres -t public.edinet_master edinet > "postgresql_backups\edinet_master_%TODAY%.sql"

echo Backing up financial_data table...
docker exec -t edinet-postgres pg_dump -U postgres -t edinet.financial_data edinet > "postgresql_backups\financial_data_%TODAY%.sql"

echo Backing up import_log table...
docker exec -t edinet-postgres pg_dump -U postgres -t edinet.import_log edinet > "postgresql_backups\import_log_%TODAY%.sql"

echo.
echo ========================================
echo Backup Complete!
echo Files saved in: postgresql_backups\
echo ========================================
echo.
echo To restore later, use:
echo docker exec -i edinet-postgres psql -U postgres edinet ^< postgresql_backups\edinet_complete_%TODAY%.sql
echo.
pause