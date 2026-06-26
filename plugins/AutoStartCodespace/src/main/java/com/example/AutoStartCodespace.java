package com.example;

import org.bukkit.event.EventHandler;
import org.bukkit.event.Listener;
import org.bukkit.event.player.AsyncPlayerPreLoginEvent;
import org.bukkit.plugin.java.JavaPlugin;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;

public class AutoStartCodespace extends JavaPlugin implements Listener {
    
    private String githubToken;
    private String codespaceName;
    private boolean enabled;
    
    @Override
    public void onEnable() {
        saveDefaultConfig();
        githubToken = getConfig().getString("github-token", "");
        codespaceName = getConfig().getString("codespace-name", "");
        enabled = getConfig().getBoolean("enabled", false);
        
        if (!enabled || githubToken.isEmpty() || codespaceName.isEmpty()) {
            getLogger().warning("AutoStartCodespace is disabled. Please configure config.yml");
            return;
        }
        
        getServer().getPluginManager().registerEvents(this, this);
        getLogger().info("✓ AutoStartCodespace enabled!");
    }
    
    @EventHandler
    public void onPlayerPreLogin(AsyncPlayerPreLoginEvent event) {
        if (!enabled || githubToken.isEmpty()) return;
        
        getLogger().info("Player " + event.getName() + " attempting to join. Starting Codespace...");
        startCodespace();
    }
    
    private void startCodespace() {
        new Thread(() -> {
            try {
                String url = "https://api.github.com/user/codespaces/" + codespaceName + "/start";
                HttpURLConnection conn = (HttpURLConnection) new URL(url).openConnection();
                conn.setRequestMethod("POST");
                conn.setRequestProperty("Authorization", "Bearer " + githubToken);
                conn.setRequestProperty("Accept", "application/vnd.github.v3+json");
                conn.setRequestProperty("Content-Length", "0");
                
                int responseCode = conn.getResponseCode();
                if (responseCode == 200 || responseCode == 201) {
                    getLogger().info("✓ Codespace start request sent!");
                } else if (responseCode == 409) {
                    getLogger().info("Codespace already running");
                } else {
                    getLogger().warning("Failed to start Codespace: HTTP " + responseCode);
                }
            } catch (Exception e) {
                getLogger().severe("Error starting Codespace: " + e.getMessage());
                e.printStackTrace();
            }
        }).start();
    }
}
