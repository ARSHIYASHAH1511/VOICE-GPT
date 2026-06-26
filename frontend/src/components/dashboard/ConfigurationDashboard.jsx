import { useState, useEffect } from "react";
import StatusToast from "./StatusToast";
import MetricsCard from "./MetricsCard";
import TemplateSelector from "./TemplateSelector";
import PromptPreview from "./PromptPreview";
import ConfigForm from "./ConfigForm";

export default function ConfigurationDashboard() {
  const [currentConfig, setCurrentConfig] = useState(null);
  const [toast, setToast] = useState({ message: "", type: "" });
  const [isSaving, setIsSaving] = useState(false);
  const [refreshTrigger, setRefreshTrigger] = useState(0); // Used to reload Prompt Preview

  const API_URL = "http://localhost:3002/api/v1/context";
  const API_KEY = "development_api_key_123";

  // Auto-load current context on mount
  useEffect(() => {
    const fetchCurrentConfig = async () => {
      try {
        const response = await fetch(API_URL, {
          headers: { "X-API-Key": API_KEY }
        });
        if (response.ok) {
          const data = await response.json();
          setCurrentConfig(data.data);
        }
      } catch (err) {
        showToast("Failed to load current configuration.", "error");
      }
    };
    fetchCurrentConfig();
  }, []);

  const showToast = (message, type) => {
    setToast({ message, type });
    setTimeout(() => setToast({ message: "", type: "" }), 4000);
  };

  const handleSaveConfig = async (formData) => {
    setIsSaving(true);
    try {
      const response = await fetch(API_URL, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-API-Key": API_KEY
        },
        body: JSON.stringify({
          user_id: "user_hackathon",
          ...formData
        })
      });

      if (!response.ok) {
        throw new Error("Server rejected the configuration");
      }

      showToast("Configuration Saved Successfully", "success");
      setRefreshTrigger(prev => prev + 1); // Trigger PromptPreview refresh
    } catch (err) {
      showToast(err.message || "Network error. Server unavailable.", "error");
    } finally {
      setIsSaving(false);
    }
  };

  const handleTemplateSelect = async (name, templateData) => {
    setIsSaving(true);
    try {
      const response = await fetch(`${API_URL}/load-template/${name}`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-API-Key": API_KEY
        }
      });
      if (!response.ok) throw new Error("Failed to load template");
      
      const data = await response.json();
      setCurrentConfig(data.data); // Update form
      showToast(`Template "${name}" loaded`, "success");
      setRefreshTrigger(prev => prev + 1);
    } catch (err) {
      showToast("Failed to load template.", "error");
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <div className="bg-zinc-900 border border-zinc-800 rounded-3xl p-8 flex flex-col h-full shadow-2xl overflow-y-auto custom-scrollbar relative">
      <div className="mb-6">
        <h2 className="text-2xl font-bold text-white mb-2">Configuration Cockpit</h2>
        <p className="text-zinc-400 text-sm">Design and fine-tune the AI Voice Agent persona in real-time.</p>
      </div>

      <MetricsCard />
      
      <TemplateSelector onSelectTemplate={handleTemplateSelect} />

      <div className="flex-1">
        <ConfigForm 
          initialData={currentConfig} 
          onSubmit={handleSaveConfig} 
          isSaving={isSaving} 
        />
      </div>

      <PromptPreview refreshTrigger={refreshTrigger} />

      <StatusToast 
        message={toast.message} 
        type={toast.type} 
        onClose={() => setToast({ message: "", type: "" })} 
      />
    </div>
  );
}
