"use client";

import { useState } from "react";
import { Save, Key, Server, Bot } from "lucide-react";

export default function SettingsPage() {
  const [settings, setSettings] = useState({
    openai_key: "",
    recall_key: "",
    api_url: "http://localhost:8000",
    bot_name: "AI Scribe",
  });
  const [saved, setSaved] = useState(false);

  const handleSave = () => {
    // Store in localStorage for now
    localStorage.setItem("ai_dashboard_settings", JSON.stringify(settings));
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  };

  return (
    <div className="max-w-2xl mx-auto">
      <h1 className="text-2xl font-bold text-gray-900 mb-6">Settings</h1>

      <div className="card space-y-6">
        <div>
          <label className="label">
            <Key className="inline h-4 w-4 mr-1" />
            OpenAI API Key
          </label>
          <input
            type="password"
            className="input"
            placeholder="sk-..."
            value={settings.openai_key}
            onChange={(e) =>
              setSettings({ ...settings, openai_key: e.target.value })
            }
          />
          <p className="text-xs text-gray-400 mt-1">
            Required for GPT-4o agent processing. Get it at platform.openai.com
          </p>
        </div>

        <div>
          <label className="label">
            <Key className="inline h-4 w-4 mr-1" />
            Recall.ai API Key
          </label>
          <input
            type="password"
            className="input"
            placeholder="Your Recall.ai API key"
            value={settings.recall_key}
            onChange={(e) =>
              setSettings({ ...settings, recall_key: e.target.value })
            }
          />
          <p className="text-xs text-gray-400 mt-1">
            Required for Zoom bot meeting join. Get it at recall.ai
          </p>
        </div>

        <div>
          <label className="label">
            <Server className="inline h-4 w-4 mr-1" />
            Backend API URL
          </label>
          <input
            type="url"
            className="input"
            placeholder="http://localhost:8000"
            value={settings.api_url}
            onChange={(e) =>
              setSettings({ ...settings, api_url: e.target.value })
            }
          />
        </div>

        <div>
          <label className="label">
            <Bot className="inline h-4 w-4 mr-1" />
            Default Bot Name
          </label>
          <input
            type="text"
            className="input"
            placeholder="AI Scribe"
            value={settings.bot_name}
            onChange={(e) =>
              setSettings({ ...settings, bot_name: e.target.value })
            }
          />
        </div>

        <button onClick={handleSave} className="btn-primary gap-2">
          <Save className="h-4 w-4" />
          {saved ? "Saved!" : "Save Settings"}
        </button>
      </div>
    </div>
  );
}
