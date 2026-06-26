# Server Improvements Setup

## ✓ Implemented Features

### 1. Auto-Start Codespace Plugin
**Location:** `plugins/AutoStartCodespace/`

Automatically starts your GitHub Codespace when players attempt to join the server.

**Setup:**
1. Get your GitHub Personal Access Token:
   - Go to https://github.com/settings/tokens/new
   - Select scopes: `codespace`, `repo`
   - Copy the token

2. Get your Codespace name:
   ```bash
   gh codespace list
   ```

3. Create config file:
   ```bash
   cp plugins/AutoStartCodespace/src/main/resources/config.yml plugins/AutoStartCodespace/src/main/resources/config.yml.example
   ```

4. Edit `plugins/AutoStartCodespace/src/main/resources/config.yml` with your credentials

5. Compile the plugin:
   ```bash
   cd plugins/AutoStartCodespace
   mvn clean package
   ```

6. Restart the server

### 2. Optimized Java Startup
**File:** `start`

Enhanced with:
- G1GC garbage collector (better performance)
- Equal heap allocation (Xms3200M == Xmx3200M)
- Optimized memory regions and collection percentages
- Parallel reference processing
- Always pre-touch memory

**Performance Impact:**
- Lower latency/TPS drops during GC
- Better world generation performance
- Reduced server pause times

### 3. Automated Backup System
**Location:** `scripts/backup.sh`

Creates compressed backups of all worlds.

**Usage:**
```bash
# Manual backup
./scripts/backup.sh

# Automated daily backup (Linux/Mac cron)
crontab -e
# Add this line:
0 3 * * * /path/to/MinecraftServer/scripts/backup.sh
```

**Features:**
- Compresses all 3 worlds into single `.tar.gz` file
- Timestamps each backup
- Keeps last 10 backups automatically
- Stores in `backups/` directory

**Restore a backup:**
```bash
cd /path/to/MinecraftServer
tar -xzf backups/backup_YYYYMMDD_HHMMSS.tar.gz
```

## 📋 Next Steps

1. **Compile the plugin** (requires Maven):
   ```bash
   cd plugins/AutoStartCodespace
   mvn clean package
   ```

2. **Configure GitHub credentials** in `plugins/AutoStartCodespace/src/main/resources/config.yml`

3. **Test the backup system**:
   ```bash
   ./scripts/backup.sh
   ```

4. **Set up cron jobs** for automated backups and monitoring

## ⚠️ Security Notes

- Never commit GitHub tokens to Git (already in .gitignore)
- Store credentials securely
- Keep backups in separate location if critical
- Review Codespace API rate limits (GitHub API: 5000 requests/hour)

## 🔧 Troubleshooting

**Plugin not loading:**
- Check logs: `tail -f logs/server.log`
- Ensure plugin config is enabled: `enabled: true`

**Backup script fails:**
- Check disk space: `df -h`
- Verify permissions: `ls -la scripts/backup.sh`
- Run with debug: `bash -x scripts/backup.sh`

**Server slow with new GC:**
- Monitor with Spark: `/spark profiler --timeout 60`
- Check world size: might need more than 3200M heap
