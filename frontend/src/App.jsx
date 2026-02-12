import { useState } from 'react';
import ChatPanel from './components/ChatPanel';
import SchemaDrawer from './components/SchemaDrawer';
import ExportButton from './components/ExportButton';
import { useChat } from './hooks/useChat';
import { useSchema } from './hooks/useSchema';

export default function App() {
  const [drawerOpen, setDrawerOpen] = useState(false);
  const { messages, loading, sendMessage, clearMessages } = useChat();
  const { schema } = useSchema();

  const hasResults = messages.some(m => m.queryResult?.rows?.length > 0);

  return (
    <div className="h-screen bg-gray-950 text-white flex flex-col">
      {/* Header */}
      <header className="border-b border-gray-800 px-4 py-3 flex items-center justify-between shrink-0">
        <div className="flex items-center gap-3">
          <h1 className="text-lg font-semibold text-indigo-400">DataScope</h1>
          <span className="text-xs text-gray-500">Natural Language Data Explorer</span>
        </div>
        <div className="flex items-center gap-4">
          <ExportButton disabled={!hasResults} />
          <button
            onClick={clearMessages}
            className="text-xs text-gray-400 hover:text-gray-200 transition-colors"
          >
            Clear Chat
          </button>
        </div>
      </header>

      {/* Main content */}
      <main className="flex-1 overflow-hidden">
        <ChatPanel
          messages={messages}
          loading={loading}
          onSendMessage={sendMessage}
        />
      </main>

      {/* Schema drawer */}
      <SchemaDrawer
        schema={schema}
        isOpen={drawerOpen}
        onToggle={() => setDrawerOpen(!drawerOpen)}
      />
    </div>
  );
}
