import { useState, useEffect } from "react";

export default function TemplateSelector({ onSelectTemplate }) {
  const [templates, setTemplates] = useState({});

  useEffect(() => {
    const fetchTemplates = async () => {
      try {
        const response = await fetch("http://localhost:3002/api/v1/context/templates", {
          headers: { "X-API-Key": "development_api_key_123" }
        });
        if (response.ok) {
          const data = await response.json();
          setTemplates(data.templates || {});
        }
      } catch (err) {
        console.error("Failed to fetch templates", err);
      }
    };
    fetchTemplates();
  }, []);

  const templateNames = Object.keys(templates);
  if (templateNames.length === 0) return null;

  return (
    <div className="mb-6">
      <h3 className="text-sm font-semibold text-zinc-400 mb-3 uppercase tracking-wider">Quick Templates</h3>
      <div className="flex flex-wrap gap-2">
        {templateNames.map(name => (
          <button
            key={name}
            onClick={() => onSelectTemplate(name, templates[name])}
            className="px-4 py-2 rounded-lg bg-zinc-800 hover:bg-indigo-500/20 hover:text-indigo-300 hover:border-indigo-500/50 border border-zinc-700 text-sm transition-all"
          >
            {templates[name].persona_name || name}
          </button>
        ))}
      </div>
    </div>
  );
}
