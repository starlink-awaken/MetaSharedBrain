export default function Home() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-between p-24">
      <div className="z-10 w-full max-w-5xl flex-col items-center justify-between font-mono text-sm lg:flex">
        <h1 className="text-4xl font-bold mb-8">SharedBrain End-User UI</h1>
        <div className="flex gap-4">
          <a href="/chat" className="px-6 py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-semibold transition-colors">
            Chat Interface
          </a>
          <a href="/knowledge" className="px-6 py-3 bg-purple-600 hover:bg-purple-700 text-white rounded-lg font-semibold transition-colors">
            Knowledge Base
          </a>
        </div>
      </div>
    </main>
  );
}
