import { useState, useEffect } from "react";

export default function ConfigForm({ initialData, onSubmit, isSaving }) {
  const [formData, setFormData] = useState({
    persona_name: "",
    system_instruction: "",
    user_context: ""
  });

  useEffect(() => {
    if (initialData) {
      setFormData({
        persona_name: initialData.persona_name || "",
        system_instruction: initialData.system_instruction || "",
        user_context: initialData.user_context || ""
      });
    }
  }, [initialData]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    onSubmit(formData);
  };

  const inputClasses = "w-full bg-zinc-950/50 border border-zinc-700 rounded-xl px-4 py-3 text-white focus:outline-none focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 transition-all";

  return (
    <form onSubmit={handleSubmit} className="space-y-5">
      <div>
        <label className="block text-sm font-medium text-zinc-400 mb-2">Persona Name</label>
        <input
          type="text"
          name="persona_name"
          value={formData.persona_name}
          onChange={handleChange}
          placeholder="e.g., Cyber Security Expert"
          className={inputClasses}
          required
        />
      </div>

      <div>
        <label className="block text-sm font-medium text-zinc-400 mb-2">System Instruction</label>
        <textarea
          name="system_instruction"
          value={formData.system_instruction}
          onChange={handleChange}
          placeholder="Detailed instructions for the AI behavior..."
          className={`${inputClasses} min-h-[120px] custom-scrollbar`}
          required
        />
      </div>

      <div>
        <label className="block text-sm font-medium text-zinc-400 mb-2">User Context (Optional)</label>
        <textarea
          name="user_context"
          value={formData.user_context}
          onChange={handleChange}
          placeholder="Additional background context for the current session..."
          className={`${inputClasses} min-h-[80px] custom-scrollbar`}
        />
      </div>

      <button
        type="submit"
        disabled={isSaving}
        className={`w-full py-3.5 rounded-xl font-bold text-sm tracking-wide transition-all shadow-lg ${
          isSaving
            ? "bg-indigo-600/50 text-indigo-300 cursor-not-allowed"
            : "bg-indigo-600 text-white hover:bg-indigo-500 hover:shadow-indigo-500/25"
        }`}
      >
        {isSaving ? "Saving Configuration..." : "Save & Update Live Agent"}
      </button>
    </form>
  );
}
