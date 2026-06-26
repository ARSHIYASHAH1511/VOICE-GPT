import { useVoiceAgent } from "../hooks/useVoiceAgent";

export default function LiveCall() {
  const { status, startCall, endCall } = useVoiceAgent("ws://localhost:3001/call");

  return (
    <div className="bg-zinc-900 border border-zinc-800 p-10 rounded-3xl text-white shadow-2xl flex flex-col items-center justify-center h-full relative overflow-hidden">
      
      {/* Dynamic Background Glow */}
      <div className={`absolute inset-0 opacity-20 transition-colors duration-700 ${
        status === "Live" 
          ? "bg-gradient-to-tr from-green-500 to-transparent" 
          : status === "Connecting"
          ? "bg-gradient-to-tr from-yellow-500 to-transparent"
          : "bg-gradient-to-tr from-zinc-500 to-transparent"
      }`} />

      <div className="relative z-10 w-full max-w-sm flex flex-col items-center">
        {/* Avatar/Mic Icon */}
        <div className="relative mb-10">
          <div
            className={`w-40 h-40 rounded-full mx-auto flex items-center justify-center text-6xl shadow-2xl transition-all duration-500 z-10 relative ${
              status === "Live"
                ? "bg-zinc-800 text-green-400 border-4 border-green-500 shadow-green-500/50"
                : status === "Connecting"
                ? "bg-zinc-800 text-yellow-400 border-4 border-yellow-500 animate-pulse"
                : "bg-zinc-800 text-zinc-500 border-4 border-zinc-700"
            }`}
          >
            {status === "Idle" ? "🎙️" : "🔊"}
          </div>
          
          {/* Ripple Effect for Live */}
          {status === "Live" && (
            <>
              <div className="absolute inset-0 rounded-full border-4 border-green-500 animate-[ping_1.5s_cubic-bezier(0,0,0.2,1)_infinite] opacity-75" />
              <div className="absolute inset-0 rounded-full border-4 border-green-400 animate-[ping_2s_cubic-bezier(0,0,0.2,1)_infinite] opacity-50 animation-delay-500" />
            </>
          )}
        </div>

        {/* Status Text */}
        <div className="text-center mb-12">
          <h2 className="text-4xl font-bold tracking-tight mb-2">
            {status === "Live" ? "Connected" : status === "Connecting" ? "Connecting..." : "Agent Ready"}
          </h2>
          <p className="text-zinc-400 font-medium">
            {status === "Live" ? "Speak into your microphone" : "Press the button to initiate a voice call"}
          </p>
        </div>

        {/* Action Button */}
        <button
          onClick={status === "Idle" ? startCall : endCall}
          disabled={status === "Connecting"}
          className={`w-full py-4 px-8 rounded-2xl font-bold text-lg tracking-wide transition-all shadow-xl hover:-translate-y-1 ${
            status === "Idle"
              ? "bg-white text-black hover:bg-zinc-200 hover:shadow-white/20"
              : status === "Connecting"
              ? "bg-zinc-700 text-zinc-400 cursor-not-allowed"
              : "bg-red-500 text-white hover:bg-red-600 hover:shadow-red-500/30"
          }`}
        >
          {status === "Idle" ? "Start Voice Agent" : status === "Connecting" ? "Establishing connection..." : "End Call"}
        </button>
      </div>
    </div>
  );
}