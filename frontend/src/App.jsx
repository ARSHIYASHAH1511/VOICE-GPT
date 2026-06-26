import ConfigurationDashboard from "./components/dashboard/ConfigurationDashboard";
import LiveCall from "./components/LiveCall";

function App() {
  return (
    <div className="min-h-screen bg-black text-white font-sans selection:bg-indigo-500/30">
      
      {/* Header */}
      <header className="border-b border-zinc-800 bg-zinc-950 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 h-20 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-indigo-500 flex items-center justify-center text-xl shadow-lg shadow-indigo-500/20">
              ⚡
            </div>
            <h1 className="text-2xl font-bold tracking-tight">AI Voice Platform</h1>
          </div>
          <div className="flex items-center gap-2 text-sm font-medium text-zinc-400 bg-zinc-900 px-4 py-2 rounded-full border border-zinc-800">
            <span className="w-2 h-2 rounded-full bg-green-500 shadow-[0_0_8px_rgba(34,197,94,0.8)]" />
            System Online
          </div>
        </div>
      </header>

      {/* Main Content Layout */}
      <main className="max-w-7xl mx-auto px-6 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 h-[calc(100vh-10rem)] min-h-[600px]">
          
          {/* Left Column: Config Dashboard (Takes up 5 columns on large screens) */}
          <div className="lg:col-span-5 h-full">
            <ConfigurationDashboard />
          </div>

          {/* Right Column: Live Call UI (Takes up 7 columns on large screens) */}
          <div className="lg:col-span-7 h-full">
            <LiveCall />
          </div>

        </div>
      </main>

    </div>
  );
}

export default App;