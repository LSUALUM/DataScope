export default function ResultTable({ columns, rows }) {
  if (!rows?.length) return null;

  // Show at most 20 rows in the inline table
  const displayRows = rows.slice(0, 20);
  const colNames = columns.map(c => c.name);

  return (
    <div className="overflow-x-auto rounded-lg border border-gray-700">
      <table className="w-full text-xs text-left">
        <thead className="bg-gray-900 text-gray-400 uppercase tracking-wider">
          <tr>
            {colNames.map(col => (
              <th key={col} className="px-3 py-2 font-medium whitespace-nowrap">
                {col}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-700">
          {displayRows.map((row, i) => (
            <tr key={i} className="hover:bg-gray-800/50">
              {colNames.map(col => (
                <td key={col} className="px-3 py-1.5 whitespace-nowrap text-gray-300">
                  {formatCell(row[col])}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      {rows.length > 20 && (
        <div className="text-xs text-gray-500 px-3 py-2 bg-gray-900 border-t border-gray-700">
          Showing 20 of {rows.length} rows
        </div>
      )}
    </div>
  );
}

function formatCell(value) {
  if (value === null || value === undefined) return '-';
  if (typeof value === 'number') {
    return Number.isInteger(value) ? value.toLocaleString() : value.toLocaleString(undefined, { maximumFractionDigits: 2 });
  }
  return String(value);
}
