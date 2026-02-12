import { useState } from 'react';
import Markdown from 'react-markdown';
import ResultChart from './ResultChart';
import ResultTable from './ResultTable';

export default function MessageBubble({ message }) {
  const [showSql, setShowSql] = useState(false);
  const isUser = message.role === 'user';

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div
        className={`max-w-[85%] rounded-lg px-4 py-3 ${
          isUser
            ? 'bg-indigo-600 text-white'
            : message.isError
            ? 'bg-red-900/50 text-red-200 border border-red-700'
            : 'bg-gray-800 text-gray-100'
        }`}
      >
        {/* Text content */}
        <div className="prose prose-invert prose-sm max-w-none">
          <Markdown>{message.content}</Markdown>
        </div>

        {/* Chart */}
        {message.chart && message.queryResult && message.chart.chart_type !== 'table' && (
          <div className="mt-3">
            <ResultChart chart={message.chart} rows={message.queryResult.rows} />
          </div>
        )}

        {/* Data table */}
        {message.queryResult && message.queryResult.rows?.length > 0 && (
          <div className="mt-3">
            <ResultTable
              columns={message.queryResult.columns}
              rows={message.queryResult.rows}
            />
          </div>
        )}

        {/* Show SQL toggle */}
        {message.queryResult?.sql && (
          <div className="mt-2 border-t border-gray-700 pt-2">
            <button
              onClick={() => setShowSql(!showSql)}
              className="text-xs text-gray-400 hover:text-gray-200 transition-colors"
            >
              {showSql ? 'Hide SQL' : 'Show SQL'}
            </button>
            {showSql && (
              <pre className="mt-1 text-xs bg-gray-900 p-2 rounded overflow-x-auto text-green-300">
                {message.queryResult.sql}
              </pre>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
