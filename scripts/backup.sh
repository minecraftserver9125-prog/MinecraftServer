#!/bin/bash

# Minecraft Server Backup Script
# Usage: ./scripts/backup.sh or add to crontab for automated backups

set -e  # Exit on error

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SERVER_DIR="$(dirname "$SCRIPT_DIR")"
BACKUP_DIR="$SERVER_DIR/backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/backup_$TIMESTAMP.tar.gz"

# Worlds to backup
WORLDS=("world" "world_nether" "world_the_end")

# Create backup directory
mkdir -p "$BACKUP_DIR"

echo "================================"
echo "Starting Minecraft World Backup"
echo "Timestamp: $TIMESTAMP"
echo "================================"

# Save the server (if running)
if [ -f "$SERVER_DIR/server.properties" ]; then
    echo "Backing up worlds: ${WORLDS[@]}"
    
    # Compress worlds into tar.gz
    cd "$SERVER_DIR"
    tar -czf "$BACKUP_FILE" "${WORLDS[@]}" 2>/dev/null
    
    if [ -f "$BACKUP_FILE" ]; then
        SIZE=$(du -h "$BACKUP_FILE" | cut -f1)
        echo "✓ Backup created: $BACKUP_FILE ($SIZE)"
        
        # Keep only last 10 backups
        echo "Cleaning old backups..."
        ls -t "$BACKUP_DIR"/backup_*.tar.gz | tail -n +11 | xargs -r rm
        echo "✓ Retained last 10 backups"
    else
        echo "✗ Backup failed!"
        exit 1
    fi
else
    echo "✗ Server directory not found: $SERVER_DIR"
    exit 1
fi

echo "================================"
echo "Backup complete!"
echo "================================"
