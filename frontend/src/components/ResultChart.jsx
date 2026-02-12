import {
  BarChart, Bar, LineChart, Line, ScatterChart, Scatter,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer
} from 'recharts';
import { COLORS } from '../utils/chartConfig';

export default function ResultChart({ chart, rows }) {
  if (!chart || !rows?.length) return null;

  const commonProps = {
    width: '100%',
    height: 300,
  };

  // Stat card — single big number
  if (chart.chart_type === 'stat') {
    const value = rows[0]?.[chart.y_column];
    return (
      <div className="bg-gray-900 rounded-lg p-6 text-center">
        <div className="text-3xl font-bold text-indigo-400">
          {typeof value === 'number' ? value.toLocaleString() : value}
        </div>
        <div className="text-sm text-gray-400 mt-1">{chart.title}</div>
      </div>
    );
  }

  // Bar chart
  if (chart.chart_type === 'bar') {
    return (
      <div className="bg-gray-900 rounded-lg p-3">
        <div className="text-xs text-gray-400 mb-2">{chart.title}</div>
        <ResponsiveContainer {...commonProps}>
          <BarChart data={rows}>
            <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
            <XAxis dataKey={chart.x_column} tick={{ fill: '#9ca3af', fontSize: 12 }} />
            <YAxis tick={{ fill: '#9ca3af', fontSize: 12 }} />
            <Tooltip
              contentStyle={{ backgroundColor: '#1f2937', border: 'none', borderRadius: '8px' }}
              labelStyle={{ color: '#e5e7eb' }}
            />
            <Bar dataKey={chart.y_column} fill={COLORS[0]} radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    );
  }

  // Grouped bar chart
  if (chart.chart_type === 'grouped_bar') {
    return (
      <div className="bg-gray-900 rounded-lg p-3">
        <div className="text-xs text-gray-400 mb-2">{chart.title}</div>
        <ResponsiveContainer {...commonProps}>
          <BarChart data={rows}>
            <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
            <XAxis dataKey={chart.x_column} tick={{ fill: '#9ca3af', fontSize: 12 }} />
            <YAxis tick={{ fill: '#9ca3af', fontSize: 12 }} />
            <Tooltip
              contentStyle={{ backgroundColor: '#1f2937', border: 'none', borderRadius: '8px' }}
              labelStyle={{ color: '#e5e7eb' }}
            />
            <Legend />
            <Bar dataKey={chart.y_column} fill={COLORS[0]} radius={[4, 4, 0, 0]} />
            <Bar dataKey={chart.y2_column} fill={COLORS[1]} radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    );
  }

  // Line chart
  if (chart.chart_type === 'line') {
    return (
      <div className="bg-gray-900 rounded-lg p-3">
        <div className="text-xs text-gray-400 mb-2">{chart.title}</div>
        <ResponsiveContainer {...commonProps}>
          <LineChart data={rows}>
            <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
            <XAxis dataKey={chart.x_column} tick={{ fill: '#9ca3af', fontSize: 12 }} />
            <YAxis tick={{ fill: '#9ca3af', fontSize: 12 }} />
            <Tooltip
              contentStyle={{ backgroundColor: '#1f2937', border: 'none', borderRadius: '8px' }}
              labelStyle={{ color: '#e5e7eb' }}
            />
            <Line
              type="monotone"
              dataKey={chart.y_column}
              stroke={COLORS[0]}
              strokeWidth={2}
              dot={{ r: 3, fill: COLORS[0] }}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    );
  }

  // Scatter plot
  if (chart.chart_type === 'scatter') {
    return (
      <div className="bg-gray-900 rounded-lg p-3">
        <div className="text-xs text-gray-400 mb-2">{chart.title}</div>
        <ResponsiveContainer {...commonProps}>
          <ScatterChart>
            <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
            <XAxis dataKey={chart.x_column} tick={{ fill: '#9ca3af', fontSize: 12 }} name={chart.x_column} />
            <YAxis dataKey={chart.y_column} tick={{ fill: '#9ca3af', fontSize: 12 }} name={chart.y_column} />
            <Tooltip
              contentStyle={{ backgroundColor: '#1f2937', border: 'none', borderRadius: '8px' }}
              cursor={{ strokeDasharray: '3 3' }}
            />
            <Scatter data={rows} fill={COLORS[0]} />
          </ScatterChart>
        </ResponsiveContainer>
      </div>
    );
  }

  return null;
}
