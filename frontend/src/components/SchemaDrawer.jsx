import { useState } from 'react';

export default function SchemaDrawer({ schema, isOpen, onToggle }) {
  const [expandedTable, setExpandedTable] = useState(null);

  if (!schema) return null;

  return (
    <>
      {/* Toggle button */}
      <button
        onClick={onToggle}
        className="fixed right-0 top-4 z-10 bg-gray-800 text-gray-400 px-3 py-2 rounded-l-lg border border-r-0 border-gray-700 hover:text-white transition-colors"
        title={isOpen ? 'Close schema browser' : 'Open schema browser'}
      >
        {isOpen ? '>' : '<'} Schema
      </button>

      {/* Drawer */}
      <div
        className={`fixed right-0 top-0 h-full bg-gray-900 border-l border-gray-700 transition-transform duration-200 z-20 ${
          isOpen ? 'translate-x-0' : 'translate-x-full'
        }`}
        style={{ width: '320px' }}
      >
        <div className="p-4 h-full overflow-y-auto">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-sm font-semibold text-gray-200 uppercase tracking-wider">
              Database Schema
            </h3>
            <button
              onClick={onToggle}
              className="text-gray-500 hover:text-gray-300 text-lg"
            >
              x
            </button>
          </div>

          <div className="space-y-1">
            {schema.tables.map(table => (
              <div key={table.name} className="border border-gray-700 rounded-lg overflow-hidden">
                <button
                  onClick={() => setExpandedTable(expandedTable === table.name ? null : table.name)}
                  className="w-full flex items-center justify-between px-3 py-2 text-sm hover:bg-gray-800 transition-colors"
                >
                  <span className="text-indigo-400 font-mono">{table.name}</span>
                  <span className="text-xs text-gray-500">
                    {table.row_count.toLocaleString()} rows
                  </span>
                </button>

                {expandedTable === table.name && (
                  <div className="border-t border-gray-700 bg-gray-800/50 px-3 py-2 space-y-1">
                    {table.columns.map(col => (
                      <div key={col.name} className="flex justify-between text-xs">
                        <span className="text-gray-300 font-mono">{col.name}</span>
                        <span className="text-gray-500">{col.type}</span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>

          {schema.relationships?.length > 0 && (
            <div className="mt-6">
              <h4 className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-2">
                Relationships
              </h4>
              <div className="space-y-1 text-xs text-gray-400">
                {schema.relationships.map((rel, i) => (
                  <div key={i} className="font-mono">
                    {rel.from_table}.{rel.from_column} -&gt; {rel.to_table}.{rel.to_column}
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </>
  );
}
