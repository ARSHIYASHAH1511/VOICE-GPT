import { useState, useEffect } from "react";

export default function PromptPreview({ refreshTrigger }) {
  const [prompt, setPrompt] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    const fetchPrompt = async () => {
      setIsLoading(true);
      try {
        const response = await fetch("http://localhost:3002/api/v1/context/prompt", {
          headers: { "X-API-Key": "development_api_key_123" }
        });
        if (response.ok) {
          const data = await response.json();
          setPrompt(data.prompt);
        }
      } catch (err) {
        console.error("Failed to fetch prompt preview", err);
        setPrompt("Error loading preview...");
      } finally {
        setIsLoading(false);
      }
    };
    fetchPrompt();
  }, [refreshTrigger]);

  return (
    <div className="mt-6 border border-zinc-700/50 rounded-2xl overflow-hidden bg-black/40">
      <div className="bg-zinc-800/80 px-4 py-3 border-b border-zinc-700/50 flex justify-between items-center">
        <h3 className="text-sm font-semibold text-zinc-300">Live Prompt Preview</h3>
        <span className="text-xs text-indigo-400 bg-indigo-500/10 px-2 py-1 rounded-full">Sent to Gemini</span>
      </div>
      <div className="p-4 relative min-h-[150px]">
        {isLoading && (
          <div className="absolute inset-0 bg-black/50 flex items-center justify-center">
            <div className="animate-pulse text-indigo-400 text-sm">Regenerating Preview...</div>
          </div>
        )}
        <pre className="text-xs text-zinc-400 font-mono whitespace-pre-wrap leading-relaxed custom-scrollbar max-h-[300px] overflow-y-auto">
          {prompt}
        </pre>
      </div>
    </div>
  );
}
