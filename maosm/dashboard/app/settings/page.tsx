"use client";

import { useState, useEffect } from "react";
import { api } from "@/lib/api";

interface LLMSettings {
    provider: string;
    planner_model: string;
    executor_model: string;
    embedding_model: string;
    lm_studio_url?: string;
    ollama_url?: string;
    mistral_api_base_url?: string;
}

interface APIKeys {
    anthropic_api_key?: string;
    google_api_key?: string;
    mistral_api_key?: string;
    openai_api_key?: string;
}

interface CLIToolsSettings {
    enable_codex_cli: boolean;
    enable_claude_code: boolean;
    enable_gemini_cli: boolean;
}

interface AdvancedSettings {
    llm_timeout: number;
    cli_tool_timeout: number;
    default_working_directory?: string;
}

interface Settings {
    llm: LLMSettings;
    api_keys: APIKeys;
    cli_tools: CLIToolsSettings;
    advanced: AdvancedSettings;
}

export default function SettingsPage() {
    const [settings, setSettings] = useState<Settings | null>(null);
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [testingConnection, setTestingConnection] = useState<string | null>(null);
    const [message, setMessage] = useState<{ type: "success" | "error"; text: string } | null>(null);

    useEffect(() => {
        loadSettings();
    }, []);

    const loadSettings = async () => {
        try {
            const data = await api.get("/settings");
            setSettings(data);
        } catch (error) {
            setMessage({ type: "error", text: "Failed to load settings" });
        } finally {
            setLoading(false);
        }
    };

    const handleSave = async () => {
        if (!settings) return;

        setSaving(true);
        setMessage(null);

        try {
            await api.put("/settings", settings);
            setMessage({
                type: "success",
                text: "Settings saved successfully! Please restart the server for changes to take effect."
            });
        } catch (error: any) {
            setMessage({ type: "error", text: error.message || "Failed to save settings" });
        } finally {
            setSaving(false);
        }
    };

    const handleTestConnection = async () => {
        if (!settings) return;

        setTestingConnection(settings.llm.provider);

        try {
            const result = await api.post("/settings/test-connection", null, {
                params: { provider: settings.llm.provider }
            });

            if (result.status === "success") {
                setMessage({ type: "success", text: result.message });
            } else {
                setMessage({ type: "error", text: result.message });
            }
        } catch (error: any) {
            setMessage({ type: "error", text: "Connection test failed" });
        } finally {
            setTestingConnection(null);
        }
    };

    const updateLLMSetting = (key: keyof LLMSettings, value: any) => {
        if (!settings) return;
        setSettings({
            ...settings,
            llm: { ...settings.llm, [key]: value }
        });
    };

    const updateAPIKey = (key: keyof APIKeys, value: string) => {
        if (!settings) return;
        setSettings({
            ...settings,
            api_keys: { ...settings.api_keys, [key]: value }
        });
    };

    const updateCLITool = (key: keyof CLIToolsSettings, value: boolean) => {
        if (!settings) return;
        setSettings({
            ...settings,
            cli_tools: { ...settings.cli_tools, [key]: value }
        });
    };

    const updateAdvancedSetting = (key: keyof AdvancedSettings, value: any) => {
        if (!settings) return;
        setSettings({
            ...settings,
            advanced: { ...settings.advanced, [key]: value }
        });
    };

    if (loading) {
        return (
            <div className="container mx-auto p-6">
                <div className="animate-pulse">
                    <div className="h-8 bg-gray-200 dark:bg-gray-700 rounded w-1/4 mb-6"></div>
                    <div className="space-y-4">
                        <div className="h-32 bg-gray-200 dark:bg-gray-700 rounded"></div>
                        <div className="h-32 bg-gray-200 dark:bg-gray-700 rounded"></div>
                    </div>
                </div>
            </div>
        );
    }

    if (!settings) {
        return (
            <div className="container mx-auto p-6">
                <div className="bg-red-100 dark:bg-red-900 border border-red-400 text-red-700 dark:text-red-200 px-4 py-3 rounded">
                    Failed to load settings
                </div>
            </div>
        );
    }

    return (
        <div className="container mx-auto p-6 max-w-4xl">
            <div className="mb-6">
                <h1 className="text-3xl font-bold mb-2">Settings</h1>
                <p className="text-gray-600 dark:text-gray-400">
                    Configure your LLM provider, API keys, and advanced options
                </p>
            </div>

            {message && (
                <div className={`mb-6 px-4 py-3 rounded ${message.type === "success"
                        ? "bg-green-100 dark:bg-green-900 border border-green-400 text-green-700 dark:text-green-200"
                        : "bg-red-100 dark:bg-red-900 border border-red-400 text-red-700 dark:text-red-200"
                    }`}>
                    {message.text}
                </div>
            )}

            <div className="space-y-6">
                {/* LLM Configuration */}
                <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6">
                    <h2 className="text-xl font-semibold mb-4">LLM Configuration</h2>

                    <div className="space-y-4">
                        <div>
                            <label className="block text-sm font-medium mb-2">Provider</label>
                            <select
                                value={settings.llm.provider}
                                onChange={(e) => updateLLMSetting("provider", e.target.value)}
                                className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700"
                            >
                                <option value="lm_studio">LM Studio</option>
                                <option value="ollama">Ollama</option>
                                <option value="mistral">Mistral</option>
                                <option value="anthropic">Anthropic</option>
                                <option value="google">Google</option>
                            </select>
                        </div>

                        {settings.llm.provider === "lm_studio" && (
                            <div>
                                <label className="block text-sm font-medium mb-2">LM Studio URL</label>
                                <input
                                    type="text"
                                    value={settings.llm.lm_studio_url || ""}
                                    onChange={(e) => updateLLMSetting("lm_studio_url", e.target.value)}
                                    className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700"
                                    placeholder="http://localhost:1234/v1"
                                />
                            </div>
                        )}

                        {settings.llm.provider === "ollama" && (
                            <div>
                                <label className="block text-sm font-medium mb-2">Ollama URL</label>
                                <input
                                    type="text"
                                    value={settings.llm.ollama_url || ""}
                                    onChange={(e) => updateLLMSetting("ollama_url", e.target.value)}
                                    className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700"
                                    placeholder="http://localhost:11434/v1"
                                />
                            </div>
                        )}

                        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                            <div>
                                <label className="block text-sm font-medium mb-2">Planner Model</label>
                                <input
                                    type="text"
                                    value={settings.llm.planner_model}
                                    onChange={(e) => updateLLMSetting("planner_model", e.target.value)}
                                    className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700"
                                />
                            </div>

                            <div>
                                <label className="block text-sm font-medium mb-2">Executor Model</label>
                                <input
                                    type="text"
                                    value={settings.llm.executor_model}
                                    onChange={(e) => updateLLMSetting("executor_model", e.target.value)}
                                    className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700"
                                />
                            </div>

                            <div>
                                <label className="block text-sm font-medium mb-2">Embedding Model</label>
                                <input
                                    type="text"
                                    value={settings.llm.embedding_model}
                                    onChange={(e) => updateLLMSetting("embedding_model", e.target.value)}
                                    className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700"
                                />
                            </div>
                        </div>

                        <button
                            onClick={handleTestConnection}
                            disabled={testingConnection !== null}
                            className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50"
                        >
                            {testingConnection ? "Testing..." : "Test Connection"}
                        </button>
                    </div>
                </div>

                {/* API Keys */}
                <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6">
                    <h2 className="text-xl font-semibold mb-4">API Keys</h2>
                    <p className="text-sm text-gray-600 dark:text-gray-400 mb-4">
                        Only required for external providers (Anthropic, Google, Mistral, OpenAI)
                    </p>

                    <div className="space-y-4">
                        <div>
                            <label className="block text-sm font-medium mb-2">Anthropic API Key</label>
                            <input
                                type="password"
                                value={settings.api_keys.anthropic_api_key || ""}
                                onChange={(e) => updateAPIKey("anthropic_api_key", e.target.value)}
                                className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700"
                                placeholder="sk-ant-..."
                            />
                        </div>

                        <div>
                            <label className="block text-sm font-medium mb-2">Google API Key</label>
                            <input
                                type="password"
                                value={settings.api_keys.google_api_key || ""}
                                onChange={(e) => updateAPIKey("google_api_key", e.target.value)}
                                className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700"
                                placeholder="AIza..."
                            />
                        </div>

                        <div>
                            <label className="block text-sm font-medium mb-2">Mistral API Key</label>
                            <input
                                type="password"
                                value={settings.api_keys.mistral_api_key || ""}
                                onChange={(e) => updateAPIKey("mistral_api_key", e.target.value)}
                                className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700"
                                placeholder="..."
                            />
                        </div>

                        <div>
                            <label className="block text-sm font-medium mb-2">OpenAI API Key (for Codex CLI)</label>
                            <input
                                type="password"
                                value={settings.api_keys.openai_api_key || ""}
                                onChange={(e) => updateAPIKey("openai_api_key", e.target.value)}
                                className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700"
                                placeholder="sk-..."
                            />
                        </div>
                    </div>
                </div>

                {/* CLI Tools */}
                <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6">
                    <h2 className="text-xl font-semibold mb-4">CLI Coding Assistants</h2>
                    <p className="text-sm text-gray-600 dark:text-gray-400 mb-4">
                        Enable external CLI tools for executor agents
                    </p>

                    <div className="space-y-3">
                        <label className="flex items-center space-x-3">
                            <input
                                type="checkbox"
                                checked={settings.cli_tools.enable_codex_cli}
                                onChange={(e) => updateCLITool("enable_codex_cli", e.target.checked)}
                                className="w-5 h-5 rounded border-gray-300"
                            />
                            <span>Enable Codex CLI (OpenAI)</span>
                        </label>

                        <label className="flex items-center space-x-3">
                            <input
                                type="checkbox"
                                checked={settings.cli_tools.enable_claude_code}
                                onChange={(e) => updateCLITool("enable_claude_code", e.target.checked)}
                                className="w-5 h-5 rounded border-gray-300"
                            />
                            <span>Enable Claude Code (Anthropic)</span>
                        </label>

                        <label className="flex items-center space-x-3">
                            <input
                                type="checkbox"
                                checked={settings.cli_tools.enable_gemini_cli}
                                onChange={(e) => updateCLITool("enable_gemini_cli", e.target.checked)}
                                className="w-5 h-5 rounded border-gray-300"
                            />
                            <span>Enable Gemini CLI (Google)</span>
                        </label>
                    </div>
                </div>

                {/* Advanced Settings */}
                <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6">
                    <h2 className="text-xl font-semibold mb-4">Advanced Settings</h2>

                    <div className="space-y-4">
                        <div>
                            <label className="block text-sm font-medium mb-2">LLM Timeout (seconds)</label>
                            <input
                                type="number"
                                value={settings.advanced.llm_timeout}
                                onChange={(e) => updateAdvancedSetting("llm_timeout", parseFloat(e.target.value))}
                                className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700"
                            />
                        </div>

                        <div>
                            <label className="block text-sm font-medium mb-2">CLI Tool Timeout (seconds)</label>
                            <input
                                type="number"
                                value={settings.advanced.cli_tool_timeout}
                                onChange={(e) => updateAdvancedSetting("cli_tool_timeout", parseInt(e.target.value))}
                                className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700"
                            />
                        </div>

                        <div>
                            <label className="block text-sm font-medium mb-2">Default Working Directory (optional)</label>
                            <input
                                type="text"
                                value={settings.advanced.default_working_directory || ""}
                                onChange={(e) => updateAdvancedSetting("default_working_directory", e.target.value)}
                                className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700"
                                placeholder="./projects"
                            />
                        </div>
                    </div>
                </div>

                {/* Save Button */}
                <div className="flex justify-end space-x-4">
                    <button
                        onClick={() => window.location.href = "/"}
                        className="px-6 py-2 border border-gray-300 dark:border-gray-600 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700"
                    >
                        Cancel
                    </button>
                    <button
                        onClick={handleSave}
                        disabled={saving}
                        className="px-6 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50"
                    >
                        {saving ? "Saving..." : "Save Settings"}
                    </button>
                </div>
            </div>
        </div>
    );
}
