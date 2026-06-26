export default function StatusToast({ message, type, onClose }) {
  if (!message) return null;

  const isSuccess = type === "success";
  
  return (
    <div className={`fixed bottom-8 right-8 px-6 py-4 rounded-xl shadow-2xl flex items-center gap-3 transition-all animate-[slideIn_0.3s_ease-out] z-50 border ${
      isSuccess ? "bg-green-500/10 border-green-500/50 text-green-400" : "bg-red-500/10 border-red-500/50 text-red-400"
    }`}>
      <span className="text-xl">{isSuccess ? "✓" : "⚠️"}</span>
      <div className="flex flex-col">
        <span className="font-semibold">{isSuccess ? "Success" : "Error"}</span>
        <span className="text-sm opacity-90">{message}</span>
      </div>
      <button onClick={onClose} className="ml-4 opacity-50 hover:opacity-100 transition-opacity">
        ✕
      </button>
    </div>
  );
}
