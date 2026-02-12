export default function ExportButton({ sessionId = 'default', disabled }) {
  const handleExport = () => {
    window.open(`/api/export?session_id=${encodeURIComponent(sessionId)}`, '_blank');
  };

  return (
    <button
      onClick={handleExport}
      disabled={disabled}
      className="text-xs text-gray-400 hover:text-gray-200 disabled:opacity-30 disabled:cursor-not-allowed transition-colors"
      title="Export last result as CSV"
    >
      Export CSV
    </button>
  );
}
